/**
 * Obsidian delivery helpers: obsidian://new URI builder + Local REST API client.
 */
(function (root) {
  const DEFAULT_REST_API_URL = "http://localhost:27123";
  const MAX_SAFE_URI_LENGTH = 16000;

  function buildNotePath(folder, fileName) {
    const cleanFolder = String(folder || "")
      .trim()
      .replace(/^\/+|\/+$/g, "");
    const cleanFile = String(fileName || "Clipped Note")
      .trim()
      .replace(/\.md$/i, "");
    return cleanFolder ? `${cleanFolder}/${cleanFile}` : cleanFile;
  }

  function buildObsidianNewUri({
    vaultName,
    folder,
    fileName,
    content,
    behavior = "new",
  }) {
    const params = new URLSearchParams();
    if (vaultName && vaultName.trim()) {
      params.set("vault", vaultName.trim());
    }
    params.set("file", buildNotePath(folder, fileName));
    params.set("content", content || "");
    if (behavior === "append") params.set("append", "true");
    if (behavior === "overwrite") params.set("overwrite", "true");

    const uri = `obsidian://new?${params.toString()}`;
    return {
      uri,
      length: uri.length,
      exceedsSafeLength: uri.length > MAX_SAFE_URI_LENGTH,
    };
  }

  function validateRestApiUrl(rawUrl) {
    const value = (rawUrl || DEFAULT_REST_API_URL).trim().replace(/\/+$/, "");
    let parsed;
    try {
      parsed = new URL(value);
    } catch {
      throw new Error("Invalid Obsidian Local REST API URL");
    }
    const isLocal =
      parsed.hostname === "localhost" || parsed.hostname === "[::1]";
    if (parsed.protocol !== "https:" && !(parsed.protocol === "http:" && isLocal)) {
      throw new Error("REST API URL must use localhost or https");
    }
    return parsed.origin;
  }

  async function saveViaRestApi({
    baseUrl,
    apiKey,
    folder,
    fileName,
    content,
    fetchImpl = fetch,
  }) {
    const origin = validateRestApiUrl(baseUrl);
    const notePath = `${buildNotePath(folder, fileName)}.md`;
    const encodedPath = notePath
      .split("/")
      .map((seg) => encodeURIComponent(seg))
      .join("/");

    const headers = {
      "Content-Type": "text/markdown; charset=utf-8",
    };
    if (apiKey && apiKey.trim()) {
      headers.Authorization = `Bearer ${apiKey.trim()}`;
    }

    let res;
    try {
      res = await fetchImpl(`${origin}/vault/${encodedPath}`, {
        method: "PUT",
        headers,
        body: content,
      });
    } catch {
      throw new Error(
        `Could not reach Obsidian Local REST API at ${origin}. Make sure Obsidian and the plugin are running.`
      );
    }

    if (!res.ok) {
      throw new Error(`Obsidian Local REST API returned HTTP ${res.status}`);
    }
    return { ok: true, path: notePath };
  }

  const exportsObj = {
    DEFAULT_REST_API_URL,
    MAX_SAFE_URI_LENGTH,
    buildNotePath,
    buildObsidianNewUri,
    validateRestApiUrl,
    saveViaRestApi,
  };

  root.ObsClient = exportsObj;
  if (typeof module !== "undefined" && module.exports) {
    module.exports = exportsObj;
  }
})(globalThis);
