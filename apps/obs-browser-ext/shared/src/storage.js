(function (root) {
  const DEFAULT_SETTINGS = {
    vaultName: "",
    webFolder: "Clippings/Web",
    xFolder: "Clippings/X",
    defaultTags: "clipping",
    deliveryMode: "uri", // "uri" | "rest"
    uriBehavior: "new", // "new" | "append" | "overwrite"
    restApiUrl: root.ObsClient ? root.ObsClient.DEFAULT_REST_API_URL : "http://localhost:27123",
    restApiKey: "",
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

  root.ObsStorage = exportsObj;
  if (typeof module !== "undefined" && module.exports) {
    module.exports = exportsObj;
  }
})(globalThis);
