const { buildWebClipMarkdown, buildXPostMarkdown, sanitizeFileName } = globalThis.ObsMarkdown;
const { getBrowserApi, loadSettings } = globalThis.ObsStorage;

const api = getBrowserApi();
const kindEl = document.getElementById("kind");
const titleEl = document.getElementById("title");
const folderEl = document.getElementById("folder");
const tagsEl = document.getElementById("tags");
const previewEl = document.getElementById("preview");
const saveBtn = document.getElementById("save-btn");
const copyBtn = document.getElementById("copy-btn");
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

function rebuildMarkdown() {
  if (!extracted) return;
  const title = titleEl.value.trim() || extracted.title;
  const tags = tagsEl.value;
  previewEl.value =
    extracted.kind === "x-post"
      ? buildXPostMarkdown({ ...extracted, title, tags })
      : buildWebClipMarkdown({ ...extracted, title, tags });
}

titleEl.addEventListener("input", rebuildMarkdown);
tagsEl.addEventListener("input", rebuildMarkdown);

async function init() {
  const settings = await loadSettings();
  tagsEl.value = settings.defaultTags || "";

  const [tab] = await api.tabs.query({ active: true, currentWindow: true });
  if (!tab?.id) {
    kindEl.textContent = "No active tab";
    return;
  }

  try {
    const results = await api.scripting.executeScript({
      target: { tabId: tab.id },
      func: extractActivePage,
    });
    extracted = results?.[0]?.result;
    if (!extracted) {
      kindEl.textContent = "Unable to read page";
      return;
    }

    const isX = extracted.kind === "x-post";
    kindEl.textContent = isX ? "X Post" : "Web Page";
    titleEl.value = extracted.title || "";
    folderEl.value = isX ? settings.xFolder : settings.webFolder;
    rebuildMarkdown();
    saveBtn.disabled = false;
    copyBtn.disabled = false;
  } catch (err) {
    kindEl.textContent = "Restricted page";
    setStatus(err?.message || "Cannot extract content from this page.", "err");
  }
}

saveBtn.addEventListener("click", async () => {
  if (!previewEl.value) return;
  saveBtn.disabled = true;
  setStatus("Sending to Obsidian…");
  try {
    const res = await api.runtime.sendMessage({
      type: "SAVE_TO_OBSIDIAN",
      payload: {
        fileName: sanitizeFileName(titleEl.value || extracted?.title),
        folder: folderEl.value.trim(),
        content: previewEl.value,
      },
    });
    if (res?.ok) {
      if (res.exceedsSafeLength) {
        setStatus(
          "Sent via URI, but note is long — use Copy MD or Local REST API if truncated.",
          "ok"
        );
      } else {
        setStatus("Saved to Obsidian.", "ok");
      }
    } else {
      setStatus(res?.error || "Failed to save to Obsidian.", "err");
    }
  } catch (err) {
    setStatus(err?.message || String(err), "err");
  } finally {
    saveBtn.disabled = false;
  }
});

copyBtn.addEventListener("click", async () => {
  try {
    await navigator.clipboard.writeText(previewEl.value);
    setStatus("Markdown copied to clipboard.", "ok");
  } catch {
    setStatus("Clipboard copy failed.", "err");
  }
});

init();
