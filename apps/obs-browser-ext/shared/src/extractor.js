/**
 * Self-contained page extractor injected via scripting.executeScript into the active tab.
 * Extracts either an X/Twitter post or a general web page (selection or main article) as Markdown.
 */
function extractActivePage() {
  const host = location.hostname.toLowerCase();
  const isX = host === "x.com" || host === "www.x.com" || host === "twitter.com" || host === "www.twitter.com";

  function toOrigXImg(raw) {
    try {
      const u = new URL(raw);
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
      return raw;
    }
  }

  function isInsideQuotedTweet(el, article) {
    let cur = el.parentElement;
    while (cur && cur !== article) {
      if (
        cur.getAttribute("role") === "link" &&
        cur.querySelector('[data-testid="User-Name"]')
      ) {
        return true;
      }
      cur = cur.parentElement;
    }
    return false;
  }

  if (isX) {
    const articles = Array.from(document.querySelectorAll('article[data-testid="tweet"]'));
    const statusIdMatch = location.pathname.match(/\/status\/(\d+)/);
    let article = null;
    if (statusIdMatch) {
      article = articles.find((a) =>
        a.querySelector(`a[href*="/status/${statusIdMatch[1]}"]`)
      );
    }
    if (!article) {
      article =
        articles.find((a) => {
          const r = a.getBoundingClientRect();
          return r.bottom > 0 && r.top < window.innerHeight;
        }) || articles[0];
    }

    if (article) {
      const timeEl = article.querySelector("time");
      const statusLink =
        timeEl?.closest("a") || article.querySelector('a[href*="/status/"]');
      const url = statusLink
        ? new URL(statusLink.getAttribute("href"), location.origin).toString()
        : location.href;

      const handleMatch = url.match(/https?:\/\/(?:x|twitter)\.com\/([^/]+)\/status\//i);
      const authorHandle = handleMatch ? `@${handleMatch[1]}` : "";

      const userNameBlock = article.querySelector('[data-testid="User-Name"]');
      const authorName =
        userNameBlock?.querySelector("span")?.innerText?.trim() || authorHandle;

      const textEls = Array.from(article.querySelectorAll('[data-testid="tweetText"]'));
      const primaryTextEl = textEls.find((el) => !isInsideQuotedTweet(el, article)) || textEls[0];
      const quotedTextEl = textEls.find((el) => isInsideQuotedTweet(el, article));

      const text = primaryTextEl ? primaryTextEl.innerText.trim() : "";
      const quotedText = quotedTextEl ? quotedTextEl.innerText.trim() : "";

      const images = Array.from(article.querySelectorAll('img[src*="twimg.com/media/"]'))
        .map((img) => toOrigXImg(img.src));

      const snippet = text.split("\n")[0].slice(0, 60).trim();
      const title = authorHandle
        ? `${authorHandle} — ${snippet || "X Post"}`
        : snippet || document.title;

      return {
        kind: "x-post",
        title,
        url,
        authorName,
        authorHandle,
        published: timeEl?.getAttribute("datetime")?.slice(0, 10) || "",
        text,
        quotedText,
        images: [...new Set(images)],
      };
    }
  }

  // General web page extraction
  function getMeta(selectors) {
    for (const sel of selectors) {
      const el = document.querySelector(sel);
      const val = el?.getAttribute("content")?.trim();
      if (val) return val;
    }
    return "";
  }

  const SKIP_TAGS = new Set([
    "SCRIPT",
    "STYLE",
    "NOSCRIPT",
    "IFRAME",
    "SVG",
    "NAV",
    "FOOTER",
    "HEADER",
    "ASIDE",
    "BUTTON",
    "FORM",
  ]);

  function nodeToMarkdown(node) {
    if (!node) return "";
    if (node.nodeType === Node.TEXT_NODE) {
      return node.nodeValue.replace(/\s+/g, " ");
    }
    if (node.nodeType !== Node.ELEMENT_NODE) return "";
    const tag = node.tagName;
    if (SKIP_TAGS.has(tag)) return "";

    const childrenMd = () =>
      Array.from(node.childNodes)
        .map(nodeToMarkdown)
        .join("");

    if (/^H[1-6]$/.test(tag)) {
      const level = Number(tag[1]);
      const txt = childrenMd().trim();
      return txt ? `\n\n${"#".repeat(level)} ${txt}\n\n` : "";
    }
    if (tag === "P") {
      const txt = childrenMd().trim();
      return txt ? `\n\n${txt}\n\n` : "";
    }
    if (tag === "BR") return "\n";
    if (tag === "HR") return "\n\n---\n\n";
    if (tag === "STRONG" || tag === "B") {
      const txt = childrenMd().trim();
      return txt ? `**${txt}**` : "";
    }
    if (tag === "EM" || tag === "I") {
      const txt = childrenMd().trim();
      return txt ? `*${txt}*` : "";
    }
    if (tag === "CODE" && node.parentElement?.tagName !== "PRE") {
      const txt = node.textContent.trim();
      return txt ? `\`${txt}\`` : "";
    }
    if (tag === "PRE") {
      const txt = node.textContent.replace(/\n$/, "");
      return txt ? `\n\n\`\`\`\n${txt}\n\`\`\`\n\n` : "";
    }
    if (tag === "BLOCKQUOTE") {
      const txt = childrenMd().trim();
      if (!txt) return "";
      return (
        "\n\n" +
        txt
          .split("\n")
          .map((l) => `> ${l}`)
          .join("\n") +
        "\n\n"
      );
    }
    if (tag === "A") {
      const href = node.getAttribute("href");
      const txt = childrenMd().trim();
      if (!href || !txt || href.startsWith("#")) return txt;
      try {
        const abs = new URL(href, location.href).toString();
        return `[${txt}](${abs})`;
      } catch {
        return txt;
      }
    }
    if (tag === "IMG") {
      const src = node.getAttribute("src");
      if (!src) return "";
      try {
        const abs = new URL(src, location.href).toString();
        const alt = (node.getAttribute("alt") || "").replace(/[\[\]]/g, "");
        return `![${alt}](${abs})`;
      } catch {
        return "";
      }
    }
    if (tag === "LI") {
      const txt = childrenMd().trim();
      return txt ? `\n- ${txt}` : "";
    }
    if (tag === "UL" || tag === "OL") {
      const txt = childrenMd().trim();
      return txt ? `\n\n${txt}\n\n` : "";
    }
    return childrenMd();
  }

  const selection = window.getSelection()?.toString()?.trim();
  let bodyMarkdown = "";
  if (selection) {
    bodyMarkdown = selection;
  } else {
    const root =
      document.querySelector("article") ||
      document.querySelector("main") ||
      document.querySelector('[role="main"]') ||
      document.body;
    bodyMarkdown = nodeToMarkdown(root)
      .replace(/[ \t]+\n/g, "\n")
      .replace(/\n{3,}/g, "\n\n")
      .trim();
  }

  return {
    kind: "web-clip",
    title:
      getMeta(['meta[property="og:title"]', 'meta[name="twitter:title"]']) ||
      document.title ||
      location.hostname,
    url: location.href,
    author: getMeta(['meta[name="author"]', 'meta[property="article:author"]']),
    description: getMeta([
      'meta[name="description"]',
      'meta[property="og:description"]',
    ]),
    published: getMeta([
      'meta[property="article:published_time"]',
      'meta[name="date"]',
    ]).slice(0, 10),
    bodyMarkdown,
  };
}
