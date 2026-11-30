importScripts("media.js", "eagle.js", "storage.js");

const { addFromURL, addFromURLs, getAppInfo, listFolders } = globalThis.XEagleApi;
const { buildEagleBatchPayload, buildEagleSinglePayload, parseTags } = globalThis.XEagleMedia;
const { getBrowserApi, loadSettings } = globalThis.XEagleStorage;

const api = getBrowserApi();
const MENU_SAVE_IMAGE = "x-to-eagle-save-image";

function registerContextMenus() {
  if (!api?.contextMenus) return;
  api.contextMenus.removeAll(() => {
    api.contextMenus.create({
      id: MENU_SAVE_IMAGE,
      title: "Save image to Eagle",
      contexts: ["image"],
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

async function flashBadge(tabId, text, color) {
  if (!api?.action?.setBadgeText) return;
  try {
    await api.action.setBadgeBackgroundColor({ color, tabId });
    await api.action.setBadgeText({ text, tabId });
    setTimeout(() => {
      api.action.setBadgeText({ text: "", tabId }).catch(() => {});
    }, 2200);
  } catch {
    // Ignore badge errors on restricted tabs
  }
}

async function saveImagesToEagle({
  urls,
  authorHandle,
  pageTitle,
  website,
  annotation,
  tags,
  folderId,
  referer,
}) {
  const settings = await loadSettings();
  const baseUrl = settings.eagleApiUrl;
  const mergedTags = [
    ...parseTags(tags !== undefined ? tags : settings.defaultTags),
    ...(settings.autoTagHandle && authorHandle
      ? [authorHandle.replace(/^@/, "")]
      : []),
  ];
  const targetFolderId = folderId !== undefined ? folderId : settings.defaultFolderId;

  if (urls.length === 1) {
    const payload = buildEagleSinglePayload({
      url: urls[0],
      name: authorHandle
        ? authorHandle.replace(/^@/, "")
        : pageTitle || "Image",
      website,
      annotation,
      tags: mergedTags,
      folderId: targetFolderId,
      referer,
    });
    await addFromURL(baseUrl, payload);
    return { count: 1 };
  }

  const payload = buildEagleBatchPayload({
    urls,
    authorHandle,
    pageTitle,
    website,
    annotation,
    tags: mergedTags,
    folderId: targetFolderId,
    referer,
  });
  await addFromURLs(baseUrl, payload);
  return { count: payload.items.length };
}

if (api?.contextMenus?.onClicked) {
  api.contextMenus.onClicked.addListener(async (info, tab) => {
    if (info.menuItemId !== MENU_SAVE_IMAGE || !info.srcUrl) return;
    try {
      await saveImagesToEagle({
        urls: [info.srcUrl],
        pageTitle: tab?.title || "Image",
        website: info.pageUrl || tab?.url || "",
        referer: info.pageUrl || tab?.url || "",
      });
      await flashBadge(tab?.id, "OK", "#16a34a");
    } catch (err) {
      console.error("Failed to save image to Eagle:", err);
      await flashBadge(tab?.id, "ERR", "#dc2626");
    }
  });
}

api.runtime.onMessage.addListener((message, sender, sendResponse) => {
  if (!message || !message.type) return false;

  (async () => {
    try {
      if (message.type === "SAVE_IMAGES") {
        const result = await saveImagesToEagle(message.payload);
        if (sender?.tab?.id) {
          await flashBadge(sender.tab.id, `${result.count}`, "#16a34a");
        }
        sendResponse({ ok: true, ...result });
      } else if (message.type === "LIST_FOLDERS") {
        const settings = await loadSettings();
        const folders = await listFolders(message.baseUrl || settings.eagleApiUrl);
        sendResponse({ ok: true, folders });
      } else if (message.type === "TEST_EAGLE") {
        const settings = await loadSettings();
        const info = await getAppInfo(message.baseUrl || settings.eagleApiUrl);
        sendResponse({ ok: true, info: info?.data || info });
      } else {
        sendResponse({ ok: false, error: `Unknown message type: ${message.type}` });
      }
    } catch (err) {
      sendResponse({ ok: false, error: err?.message || String(err) });
    }
  })();

  return true;
});
