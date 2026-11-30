const { validateEagleApiUrl } = globalThis.XEagleApi;
const { getBrowserApi, loadSettings, saveSettings } = globalThis.XEagleStorage;

const api = getBrowserApi();
const eagleApiUrlEl = document.getElementById("eagleApiUrl");
const defaultFolderIdEl = document.getElementById("defaultFolderId");
const defaultTagsEl = document.getElementById("defaultTags");
const autoTagHandleEl = document.getElementById("autoTagHandle");
const showInlineButtonEl = document.getElementById("showInlineButton");
const statusEl = document.getElementById("status");

async function init() {
  const s = await loadSettings();
  eagleApiUrlEl.value = s.eagleApiUrl;
  defaultFolderIdEl.value = s.defaultFolderId;
  defaultTagsEl.value = s.defaultTags;
  autoTagHandleEl.checked = s.autoTagHandle;
  showInlineButtonEl.checked = s.showInlineButton;
}

document.getElementById("save").addEventListener("click", async () => {
  try {
    const eagleApiUrl = validateEagleApiUrl(eagleApiUrlEl.value);
    await saveSettings({
      eagleApiUrl,
      defaultFolderId: defaultFolderIdEl.value.trim(),
      defaultTags: defaultTagsEl.value.trim(),
      autoTagHandle: autoTagHandleEl.checked,
      showInlineButton: showInlineButtonEl.checked,
    });
    eagleApiUrlEl.value = eagleApiUrl;
    statusEl.textContent = "Settings saved.";
  } catch (err) {
    statusEl.textContent = err?.message || String(err);
  }
});

document.getElementById("test").addEventListener("click", async () => {
  statusEl.textContent = "Testing connection to Eagle…";
  try {
    const baseUrl = validateEagleApiUrl(eagleApiUrlEl.value);
    const res = await api.runtime.sendMessage({ type: "TEST_EAGLE", baseUrl });
    if (res?.ok) {
      const ver = res.info?.version || "connected";
      statusEl.textContent = `Connected to Eagle (${ver}).`;
    } else {
      statusEl.textContent = res?.error || "Could not reach Eagle.";
    }
  } catch (err) {
    statusEl.textContent = err?.message || String(err);
  }
});

init();
