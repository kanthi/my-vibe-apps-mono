(() => {
  const api = globalThis.browser ?? globalThis.chrome;
  const BUTTON_ATTR = "data-x-to-eagle-btn";

  function toOriginalUrl(rawUrl) {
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

  function extractFromArticle(article) {
    const rawImgs = Array.from(
      article.querySelectorAll('img[src*="twimg.com/media/"]')
    );
    const primaryImgs = rawImgs.filter((img) => !isInsideQuotedTweet(img, article));
    const selectedImgs = primaryImgs.length > 0 ? primaryImgs : rawImgs;

    const seen = new Set();
    const urls = [];
    for (const img of selectedImgs) {
      const orig = toOriginalUrl(img.src);
      if (!seen.has(orig)) {
        seen.add(orig);
        urls.push(orig);
      }
    }

    const timeLink = article.querySelector('a[href*="/status/"] time')?.closest("a");
    const statusLink = timeLink || article.querySelector('a[href*="/status/"]');
    const website = statusLink
      ? new URL(statusLink.getAttribute("href"), location.origin).toString()
      : location.href;

    const handleMatch = website.match(/https?:\/\/(?:x|twitter)\.com\/([^/]+)\/status\//i);
    const authorHandle = handleMatch ? `@${handleMatch[1]}` : "";

    const textEl = article.querySelector('[data-testid="tweetText"]');
    const annotation = textEl ? textEl.innerText.trim().slice(0, 500) : "";

    return {
      urls,
      authorHandle,
      pageTitle: document.title,
      website,
      annotation,
      referer: location.href,
    };
  }

  function extractCurrentPostOrPage() {
    const articles = Array.from(document.querySelectorAll('article[data-testid="tweet"]'));
    const statusIdMatch = location.pathname.match(/\/status\/(\d+)/);
    if (statusIdMatch && articles.length > 0) {
      const focal = articles.find((a) =>
        a.querySelector(`a[href*="/status/${statusIdMatch[1]}"]`)
      );
      if (focal) {
        const data = extractFromArticle(focal);
        if (data.urls.length > 0) return data;
      }
    }

    for (const article of articles) {
      const rect = article.getBoundingClientRect();
      if (rect.bottom > 0 && rect.top < window.innerHeight) {
        const data = extractFromArticle(article);
        if (data.urls.length > 0) return data;
      }
    }

    const allMedia = Array.from(
      document.querySelectorAll('img[src*="twimg.com/media/"]')
    ).map((img) => toOriginalUrl(img.src));
    return {
      urls: [...new Set(allMedia)],
      authorHandle: "",
      pageTitle: document.title,
      website: location.href,
      annotation: "",
      referer: location.href,
    };
  }

  function injectButtons() {
    const articles = document.querySelectorAll('article[data-testid="tweet"]');
    for (const article of articles) {
      if (article.querySelector(`[${BUTTON_ATTR}]`)) continue;
      const data = extractFromArticle(article);
      if (data.urls.length === 0) continue;

      const actionBar = article.querySelector('[role="group"]');
      if (!actionBar) continue;

      const btn = document.createElement("button");
      btn.type = "button";
      btn.setAttribute(BUTTON_ATTR, "1");
      btn.textContent = data.urls.length > 1 ? `Eagle (${data.urls.length})` : "Eagle";
      btn.title = `Save ${data.urls.length} image(s) to Eagle`;
      Object.assign(btn.style, {
        marginLeft: "8px",
        padding: "2px 8px",
        borderRadius: "999px",
        border: "1px solid rgba(56, 189, 248, 0.5)",
        background: "rgba(15, 23, 42, 0.75)",
        color: "#e0f2fe",
        fontSize: "12px",
        fontWeight: "600",
        cursor: "pointer",
        lineHeight: "20px",
      });

      btn.addEventListener("click", async (e) => {
        e.preventDefault();
        e.stopPropagation();
        const freshData = extractFromArticle(article);
        btn.disabled = true;
        btn.textContent = "Saving…";
        try {
          const res = await api.runtime.sendMessage({
            type: "SAVE_IMAGES",
            payload: freshData,
          });
          if (res?.ok) {
            btn.textContent = `Saved (${res.count})`;
            btn.style.borderColor = "#22c55e";
          } else {
            btn.textContent = "Error";
            btn.title = res?.error || "Failed to save to Eagle";
            btn.style.borderColor = "#ef4444";
          }
        } catch (err) {
          btn.textContent = "Error";
          btn.title = err?.message || String(err);
          btn.style.borderColor = "#ef4444";
        } finally {
          setTimeout(() => {
            btn.disabled = false;
            btn.textContent =
              freshData.urls.length > 1 ? `Eagle (${freshData.urls.length})` : "Eagle";
            btn.style.borderColor = "rgba(56, 189, 248, 0.5)";
          }, 2200);
        }
      });

      actionBar.appendChild(btn);
    }
  }

  api.runtime.onMessage.addListener((message, _sender, sendResponse) => {
    if (message?.type === "EXTRACT_MEDIA") {
      sendResponse({ ok: true, data: extractCurrentPostOrPage() });
      return true;
    }
    return false;
  });

  async function init() {
    let showInline = true;
    try {
      const stored = await api.storage.local.get({ showInlineButton: true });
      showInline = stored.showInlineButton !== false;
    } catch {
      // default true
    }
    if (!showInline) return;
    injectButtons();
    const observer = new MutationObserver(() => injectButtons());
    observer.observe(document.body, { childList: true, subtree: true });
  }

  init();
})();
