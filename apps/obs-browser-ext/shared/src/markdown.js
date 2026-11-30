/**
 * Pure Markdown formatting helpers for clipping X posts and web pages into Obsidian.
 */
(function (root) {
  function sanitizeFileName(rawTitle, fallback = "Clipped Note") {
    const cleaned = String(rawTitle || "")
      .replace(/[\\/:*?"<>|#^[\]]+/g, " ")
      .replace(/\s+/g, " ")
      .trim()
      .slice(0, 100);
    return cleaned || fallback;
  }

  function parseTags(tagInput) {
    if (Array.isArray(tagInput)) {
      return [
        ...new Set(
          tagInput
            .map((t) => String(t).trim().replace(/^#/, ""))
            .filter(Boolean)
        ),
      ];
    }
    if (typeof tagInput !== "string") return [];
    return [
      ...new Set(
        tagInput
          .split(",")
          .map((t) => t.trim().replace(/^#/, ""))
          .filter(Boolean)
      ),
    ];
  }

  function escapeYamlString(value) {
    return `"${String(value ?? "")
      .replace(/\\/g, "\\\\")
      .replace(/"/g, '\\"')
      .replace(/\r?\n/g, " ")}"`;
  }

  function formatFrontmatter(fields) {
    const lines = ["---"];
    for (const [key, value] of Object.entries(fields)) {
      if (value === undefined || value === null || value === "") continue;
      if (Array.isArray(value)) {
        if (value.length === 0) continue;
        lines.push(`${key}:`);
        for (const item of value) {
          lines.push(`  - ${item}`);
        }
      } else {
        lines.push(`${key}: ${escapeYamlString(value)}`);
      }
    }
    lines.push("---");
    return lines.join("\n");
  }

  function normalizeXImageUrl(rawUrl) {
    try {
      const u = new URL(rawUrl);
      if (u.hostname.endsWith("twimg.com") && u.pathname.startsWith("/media/")) {
        const colonIdx = u.pathname.indexOf(":");
        if (colonIdx !== -1) u.pathname = u.pathname.slice(0, colonIdx);
        if (!u.searchParams.has("format") && !/\.[a-zA-Z0-9]+$/.test(u.pathname)) {
          u.searchParams.set("format", "jpg");
        }
        u.searchParams.set("name", "orig");
        return u.toString();
      }
      return u.toString();
    } catch {
      return rawUrl;
    }
  }

  function buildXPostMarkdown({
    title,
    url,
    authorName,
    authorHandle,
    published,
    text,
    images = [],
    quotedText = "",
    quotedAuthor = "",
    tags = [],
    clippedDate = new Date().toISOString().slice(0, 10),
  }) {
    const handle = authorHandle ? `@${authorHandle.replace(/^@/, "")}` : "";
    const noteTitle = title || (handle ? `X post by ${handle}` : "X Post");
    const cleanTags = parseTags(["x-post", ...parseTags(tags)]);

    const fm = formatFrontmatter({
      title: noteTitle,
      source: url,
      author: authorName || handle,
      handle,
      type: "x-post",
      published,
      clipped: clippedDate,
      tags: cleanTags,
    });

    const sections = [fm, "", `# ${noteTitle}`, ""];
    if (authorName || handle) {
      const byline =
        authorName && handle
          ? `**${authorName}** (${handle})`
          : `**${authorName || handle}**`;
      sections.push(`${byline}${published ? ` — ${published}` : ""}`, "");
    }
    if (text) {
      sections.push(text.trim(), "");
    }
    if (quotedText) {
      const qHeader = quotedAuthor ? `> **Quoted (${quotedAuthor}):**\n` : "";
      const qBody = quotedText
        .trim()
        .split("\n")
        .map((line) => `> ${line}`)
        .join("\n");
      sections.push(`${qHeader}${qBody}`, "");
    }
    const normalizedImages = [...new Set(images.map(normalizeXImageUrl).filter(Boolean))];
    if (normalizedImages.length > 0) {
      sections.push("## Media", "");
      normalizedImages.forEach((imgUrl, i) => {
        sections.push(`![Image ${i + 1}](${imgUrl})`);
      });
      sections.push("");
    }
    if (url) {
      sections.push(`Source: ${url}`, "");
    }

    return sections.join("\n").replace(/\n{3,}/g, "\n\n").trim() + "\n";
  }

  function buildWebClipMarkdown({
    title,
    url,
    author = "",
    description = "",
    published = "",
    bodyMarkdown = "",
    tags = [],
    clippedDate = new Date().toISOString().slice(0, 10),
  }) {
    const noteTitle = title || "Web Clip";
    const cleanTags = parseTags(["web-clip", ...parseTags(tags)]);

    const fm = formatFrontmatter({
      title: noteTitle,
      source: url,
      author,
      description,
      type: "web-clip",
      published,
      clipped: clippedDate,
      tags: cleanTags,
    });

    const sections = [fm, "", `# ${noteTitle}`, ""];
    if (url) {
      sections.push(`> Source: ${url}`, "");
    }
    if (bodyMarkdown) {
      sections.push(bodyMarkdown.trim(), "");
    }

    return sections.join("\n").replace(/\n{3,}/g, "\n\n").trim() + "\n";
  }

  const exportsObj = {
    sanitizeFileName,
    parseTags,
    formatFrontmatter,
    normalizeXImageUrl,
    buildXPostMarkdown,
    buildWebClipMarkdown,
  };

  root.ObsMarkdown = exportsObj;
  if (typeof module !== "undefined" && module.exports) {
    module.exports = exportsObj;
  }
})(globalThis);
