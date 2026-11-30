importScripts("markdown.js", "obsidian.js", "storage.js", "extractor.js");

const { buildWebClipMarkdown, buildXPostMarkdown, sanitizeFileName } = globalThis.ObsMarkdown;
const { buildObsidianNewUri, saveViaRestApi } = globalThis.ObsClient;
const { getBrowserApi, loadSettings } = globalThis.ObsStorage;

const api = getBrowserApi();
const MENU_CLIP_PAGE = "obs-clip-page";

function registerContextMenus() {
  if (!api?.contextMenus) return;
  api.contextMenus.removeAll(() => {
    api.contextMenus.create({
      id: MENU_CLIP_PAGE,
      title: "Clip to Obsidian",
      contexts: ["page", "selection"],
    });
  });
}

api.runtime.onInstalled.addListener(() => {
  registerContextMenus();
});

if (api.runtime.onStartup) {
  api.runtime.onStartup.addListener(() => {
    registerContextMenus();
  });
}

async function deliverToObsidian({ fileName, folder, content, modeOverride }) {
  const settings = await loadSettings();
  const mode = modeOverride || settings.deliveryMode || "uri";

  if (mode === "rest") {
    return saveViaRestApi({
      baseUrl: settings.restApiUrl,
      apiKey: settings.restApiKey,
      folder,
      fileName,
      content,
    });
  }

  const { uri, exceedsSafeLength } = buildObsidianNewUri({
    vaultName: settings.vaultName,
    folder,
    fileName,
    content,
    behavior: settings.uriBehavior,
  });

  await api.tabs.create({ url: uri, active: false });
  return { ok: true, uri, exceedsSafeLength };
}

if (api?.contextMenus?.onClicked) {
  api.contextMenus.onClicked.addListener(async (info, tab) => {
    if (info.menuItemId !== MENU_CLIP_PAGE || !tab?.id) return;
    try {
      const settings = await loadSettings();
      const results = await api.scripting.executeScript({
        target: { tabId: tab.id },
        func: extractActivePage,
      });
      const extracted = results?.[0]?.result;
      if (!extracted) return;

      const isX = extracted.kind === "x-post";
      const folder = isX ? settings.xFolder : settings.webFolder;
      const content = isX
        ? buildXPostMarkdown({ ...extracted, tags: settings.defaultTags })
        : buildWebClipMarkdown({ ...extracted, tags: settings.defaultTags });
      const fileName = sanitizeFileName(extracted.title);

      await deliverToObsidian({ fileName, folder, content });
    } catch (err) {
      console.error("Failed to clip page to Obsidian:", err);
    }
  });
}

api.runtime.onMessage.addListener((message, _sender, sendResponse) => {
  if (!message || !message.type) return false;

  (async () => {
    try {
      if (message.type === "SAVE_TO_OBSIDIAN") {
        const result = await deliverToObsidian(message.payload);
        sendResponse(result);
      } else {
        sendResponse({ ok: false, error: `Unknown message type: ${message.type}` });
      }
    } catch (err) {
      sendResponse({ ok: false, error: err?.message || String(err) });
    }
  })();

  return true;
});
