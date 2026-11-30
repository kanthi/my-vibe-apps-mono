/**
 * Pure helpers for normalizing X/web image URLs and building Eagle API payloads.
 */
(function (root) {
  const ALLOWED_IMAGE_PROTOCOLS = new Set(["http:", "https:"]);

  function isXMediaUrl(parsedUrl) {
    return (
      parsedUrl.hostname.endsWith("twimg.com") &&
      parsedUrl.pathname.startsWith("/media/")
    );
  }

  function toOriginalXImageUrl(rawUrl) {
    if (!rawUrl || typeof rawUrl !== "string") return null;
    let parsed;
    try {
      parsed = new URL(rawUrl.trim());
    } catch {
      return null;
    }
    if (!ALLOWED_IMAGE_PROTOCOLS.has(parsed.protocol)) return null;

    if (isXMediaUrl(parsed)) {
      const colonIdx = parsed.pathname.indexOf(":");
      if (colonIdx !== -1) {
        parsed.pathname = parsed.pathname.slice(0, colonIdx);
      }
      const extMatch = parsed.pathname.match(/\.([a-zA-Z0-9]+)$/);
      if (!parsed.searchParams.has("format") && !extMatch) {
        parsed.searchParams.set("format", "jpg");
      }
      parsed.searchParams.set("name", "orig");
      return parsed.toString();
    }

    return parsed.toString();
  }

  function deduplicateImageUrls(urls) {
    const seen = new Set();
    const result = [];
    for (const raw of urls || []) {
      const normalized = toOriginalXImageUrl(raw);
      if (!normalized) continue;
      let key = normalized;
      try {
        const u = new URL(normalized);
        if (isXMediaUrl(u)) {
          key = `${u.origin}${u.pathname.replace(/\.[a-zA-Z0-9]+$/, "")}`;
        }
      } catch {
        // keep full string
      }
      if (!seen.has(key)) {
        seen.add(key);
        result.push(normalized);
      }
    }
    return result;
  }

  function parseTags(tagInput) {
    if (Array.isArray(tagInput)) {
      return [...new Set(tagInput.map((t) => String(t).trim()).filter(Boolean))];
    }
    if (typeof tagInput !== "string") return [];
    return [
      ...new Set(
        tagInput
          .split(",")
          .map((t) => t.trim())
          .filter(Boolean)
      ),
    ];
  }

  function buildItemName({ authorHandle, pageTitle, index, total }) {
    const base = authorHandle
      ? `${authorHandle.replace(/^@/, "")}`
      : (pageTitle || "Image").replace(/[\\/:*?"<>|]+/g, " ").trim().slice(0, 60) || "Image";
    return total > 1 ? `${base} (${index + 1}/${total})` : base;
  }

  function buildEagleSinglePayload({
    url,
    name,
    website,
    annotation,
    tags,
    folderId,
    referer,
  }) {
    const normalizedUrl = toOriginalXImageUrl(url);
    if (!normalizedUrl) {
      throw new Error("Invalid image URL");
    }
    const payload = {
      url: normalizedUrl,
      name: name || "Image",
    };
    if (website) payload.website = website;
    if (annotation) payload.annotation = annotation;
    const cleanTags = parseTags(tags);
    if (cleanTags.length > 0) payload.tags = cleanTags;
    if (folderId) payload.folderId = folderId;
    if (referer) payload.headers = { referer };
    return payload;
  }

  function buildEagleBatchPayload({
    urls,
    authorHandle,
    pageTitle,
    website,
    annotation,
    tags,
    folderId,
    referer,
  }) {
    const uniqueUrls = deduplicateImageUrls(urls);
    if (uniqueUrls.length === 0) {
      throw new Error("No valid image URLs to save");
    }
    const cleanTags = parseTags(tags);
    const now = Date.now();
    const items = uniqueUrls.map((url, idx) => {
      const item = {
        url,
        name: buildItemName({
          authorHandle,
          pageTitle,
          index: idx,
          total: uniqueUrls.length,
        }),
        modificationTime: now + idx,
      };
      if (website) item.website = website;
      if (annotation) item.annotation = annotation;
      if (cleanTags.length > 0) item.tags = cleanTags;
      if (referer) item.headers = { referer };
      return item;
    });

    const payload = { items };
    if (folderId) payload.folderId = folderId;
    return payload;
  }

  const exportsObj = {
    isXMediaUrl,
    toOriginalXImageUrl,
    deduplicateImageUrls,
    parseTags,
    buildItemName,
    buildEagleSinglePayload,
    buildEagleBatchPayload,
  };

  root.XEagleMedia = exportsObj;
  if (typeof module !== "undefined" && module.exports) {
    module.exports = exportsObj;
  }
})(globalThis);
