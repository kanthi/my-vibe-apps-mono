(function (root) {
  const DEFAULT_SETTINGS = {
    eagleApiUrl: root.XEagleApi ? root.XEagleApi.DEFAULT_EAGLE_API_URL : "http://localhost:41595",
    defaultFolderId: "",
    defaultTags: "x",
    autoTagHandle: true,
    showInlineButton: true,
  };

  function getBrowserApi() {
    return globalThis.browser ?? globalThis.chrome;
  }

  async function loadSettings() {
    const api = getBrowserApi();
    if (!api?.storage?.local) return { ...DEFAULT_SETTINGS };
    const stored = await api.storage.local.get(DEFAULT_SETTINGS);
    return { ...DEFAULT_SETTINGS, ...stored };
  }

  async function saveSettings(partial) {
    const api = getBrowserApi();
    if (!api?.storage?.local) return;
    await api.storage.local.set(partial);
  }

  const exportsObj = {
    DEFAULT_SETTINGS,
    getBrowserApi,
    loadSettings,
    saveSettings,
  };

  root.XEagleStorage = exportsObj;
  if (typeof module !== "undefined" && module.exports) {
    module.exports = exportsObj;
  }
})(globalThis);
