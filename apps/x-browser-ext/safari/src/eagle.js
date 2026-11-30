/**
 * Local HTTP API client for the Eagle desktop app (default http://localhost:41595).
 */
(function (root) {
  const DEFAULT_EAGLE_API_URL = "http://localhost:41595";

  function validateEagleApiUrl(rawUrl) {
    const value = (rawUrl || DEFAULT_EAGLE_API_URL).trim().replace(/\/+$/, "");
    let parsed;
    try {
      parsed = new URL(value);
    } catch {
      throw new Error("Invalid Eagle API URL");
    }
    const isLocal =
      parsed.hostname === "localhost" || parsed.hostname === "[::1]";
    if (parsed.protocol !== "https:" && !(parsed.protocol === "http:" && isLocal)) {
      throw new Error("Eagle API URL must use localhost or https");
    }
    return parsed.origin;
  }

  async function eagleRequest(baseUrl, path, { method = "GET", body, fetchImpl = fetch } = {}) {
    const origin = validateEagleApiUrl(baseUrl);
    const options = {
      method,
      headers: {},
    };
    if (body !== undefined) {
      options.headers["Content-Type"] = "application/json";
      options.body = JSON.stringify(body);
    }
    let res;
    try {
      res = await fetchImpl(`${origin}${path}`, options);
    } catch {
      throw new Error(
        `Could not reach Eagle at ${origin}. Make sure the Eagle app is running.`
      );
    }
    if (!res.ok) {
      throw new Error(`Eagle API returned HTTP ${res.status}`);
    }
    const data = await res.json();
    if (data && data.status === "error") {
      throw new Error(data.message || "Eagle API returned an error");
    }
    return data;
  }

  function flattenFolders(folders, prefix = "") {
    const flat = [];
    for (const folder of folders || []) {
      const label = prefix ? `${prefix} / ${folder.name}` : folder.name;
      flat.push({ id: folder.id, name: label });
      if (Array.isArray(folder.children) && folder.children.length > 0) {
        flat.push(...flattenFolders(folder.children, label));
      }
    }
    return flat;
  }

  async function getAppInfo(baseUrl, opts) {
    return eagleRequest(baseUrl, "/api/application/info", opts);
  }

  async function listFolders(baseUrl, opts) {
    const res = await eagleRequest(baseUrl, "/api/folder/list", opts);
    return flattenFolders(res?.data || []);
  }

  async function addFromURL(baseUrl, payload, opts) {
    return eagleRequest(baseUrl, "/api/item/addFromURL", {
      ...opts,
      method: "POST",
      body: payload,
    });
  }

  async function addFromURLs(baseUrl, payload, opts) {
    return eagleRequest(baseUrl, "/api/item/addFromURLs", {
      ...opts,
      method: "POST",
      body: payload,
    });
  }

  const exportsObj = {
    DEFAULT_EAGLE_API_URL,
    validateEagleApiUrl,
    flattenFolders,
    getAppInfo,
    listFolders,
    addFromURL,
    addFromURLs,
  };

  root.XEagleApi = exportsObj;
  if (typeof module !== "undefined" && module.exports) {
    module.exports = exportsObj;
  }
})(globalThis);
