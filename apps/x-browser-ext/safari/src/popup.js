const { getBrowserApi, loadSettings } = globalThis.XEagleStorage;

const api = getBrowserApi();
const summaryEl = document.getElementById("summary");
const thumbsEl = document.getElementById("thumbs");
const folderEl = document.getElementById("folder");
const tagsEl = document.getElementById("tags");
const saveBtn = document.getElementById("save-btn");
const statusEl = document.getElementById("status");
const openOptionsBtn = document.getElementById("open-options");

let extracted = null;

function setStatus(text, kind = "") {
  statusEl.textContent = text;
  statusEl.className = `status ${kind}`.trim();
}

openOptionsBtn.addEventListener("click", () => {
  if (api.runtime.openOptionsPage) api.runtime.openOptionsPage();
});

async function extractImagesFromActiveTab(tab) {
  // Try content script first (X / Twitter)
  try {
    const res = await api.tabs.sendMessage(tab.id, { type: "EXTRACT_MEDIA" });
    if (res?.ok && res.data?.urls?.length > 0) {
      return res.data;
    }
  } catch {
    // Content script not present on non-X pages; fall back to scripting.executeScript
  }

  if (api.scripting?.executeScript) {
    const results = await api.scripting.executeScript({
      target: { tabId: tab.id },
      func: () => {
        const imgs = Array.from(document.images || [])
          .filter((img) => img.naturalWidth >= 150 && img.naturalHeight >= 150)
          .map((img) => img.currentSrc || img.src)
          .filter((src) => /^https?:\/\//i.test(src));
        return {
          urls: [...new Set(imgs)].slice(0, 20),
          authorHandle: "",
          pageTitle: document.title,
          website: location.href,
          annotation: "",
          referer: location.href,
        };
      },
    });
    if (results?.[0]?.result) return results[0].result;
  }

  return {
    urls: [],
    authorHandle: "",
    pageTitle: tab.title || "",
    website: tab.url || "",
    annotation: "",
    referer: tab.url || "",
  };
}

function renderThumbs(urls) {
  thumbsEl.innerHTML = "";
  urls.forEach((url, idx) => {
    const label = document.createElement("label");
    label.className = "thumb-item";

    const checkbox = document.createElement("input");
    checkbox.type = "checkbox";
    checkbox.checked = true;
    checkbox.dataset.url = url;
    checkbox.addEventListener("change", updateSaveButton);

    const img = document.createElement("img");
    img.src = url;
    img.alt = `Image ${idx + 1}`;

    label.append(checkbox, img);
    thumbsEl.appendChild(label);
  });
  updateSaveButton();
}

function getSelectedUrls() {
  return Array.from(thumbsEl.querySelectorAll('input[type="checkbox"]:checked')).map(
    (el) => el.dataset.url
  );
}

function updateSaveButton() {
  const count = getSelectedUrls().length;
  saveBtn.disabled = count === 0;
  saveBtn.textContent =
    count > 1 ? `Save ${count} images to Eagle` : "Save to Eagle";
}

async function init() {
  const settings = await loadSettings();
  tagsEl.value = settings.defaultTags || "";

  // Load folders from running Eagle app
  try {
    const folderRes = await api.runtime.sendMessage({ type: "LIST_FOLDERS" });
    if (folderRes?.ok && Array.isArray(folderRes.folders)) {
      for (const f of folderRes.folders) {
        const opt = document.createElement("option");
        opt.value = f.id;
        opt.textContent = f.name;
        if (f.id === settings.defaultFolderId) opt.selected = true;
        folderEl.appendChild(opt);
      }
    }
  } catch {
    setStatus("Eagle not reachable — open Eagle app on your Mac.", "err");
  }

  const [tab] = await api.tabs.query({ active: true, currentWindow: true });
  if (!tab?.id) {
    summaryEl.textContent = "No active tab.";
    return;
  }

  try {
    extracted = await extractImagesFromActiveTab(tab);
    if (extracted.urls.length === 0) {
      summaryEl.textContent = "No images detected on this page.";
      return;
    }
    summaryEl.textContent = extracted.authorHandle
      ? `${extracted.urls.length} image(s) from ${extracted.authorHandle}`
      : `${extracted.urls.length} image(s) found on page`;
    renderThumbs(extracted.urls);
  } catch (err) {
    summaryEl.textContent = "Could not inspect this page.";
    setStatus(err?.message || String(err), "err");
  }
}

saveBtn.addEventListener("click", async () => {
  const urls = getSelectedUrls();
  if (urls.length === 0 || !extracted) return;

  saveBtn.disabled = true;
  setStatus("Sending to Eagle…");
  try {
    const res = await api.runtime.sendMessage({
      type: "SAVE_IMAGES",
      payload: {
        ...extracted,
        urls,
        tags: tagsEl.value,
        folderId: folderEl.value,
      },
    });
    if (res?.ok) {
      setStatus(`Saved ${res.count} image(s) to Eagle.`, "ok");
    } else {
      setStatus(res?.error || "Failed to save to Eagle.", "err");
    }
  } catch (err) {
    setStatus(err?.message || String(err), "err");
  } finally {
    updateSaveButton();
  }
});

init();
