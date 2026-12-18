// V028 browser text extraction. Research-only.
// Runs in a browser context (content script or extension page).
// Exports a function that accepts a document/root and options.

export const DEFAULT_EXTRACT_OPTIONS = {
  maxChars: 8000,
  maxNodes: 200,
  maxTimeMs: 50,
  selectors: ["h1", "h2", "h3", "h4", "p", "li", "article", "main", "section", "a"],
  includeLinks: false,
};

function now() {
  return (typeof performance !== "undefined" && performance.now) ? performance.now() : Date.now();
}

function isHidden(el, win) {
  if (!el || el.nodeType !== 1) return true;
  try {
    if (el.hasAttribute && el.hasAttribute("hidden")) return true;
    if (el.getAttribute && el.getAttribute("aria-hidden") === "true") return true;
    if (el.inert) return true;
  } catch (e) {}
  // style checks
  try {
    const style = (win && win.getComputedStyle) ? win.getComputedStyle(el) : null;
    if (style) {
      if (style.display === "none") return true;
      if (style.visibility === "hidden") return true;
      if (style.visibility === "collapse") return true;
    }
  } catch (e) {}
  return false;
}

function isSensitive(el) {
  if (!el || el.nodeType !== 1) return false;
  const tag = (el.tagName || "").toLowerCase();
  if (tag === "input" || tag === "textarea" || tag === "select" || tag === "form") return true;
  if (tag === "nav" || tag === "footer" || tag === "aside" || tag === "header") return true;
  if (el.isContentEditable) return true;
  if (el.getAttribute && el.getAttribute("contenteditable") != null) return true;
  // skip script/style/noscript/template
  if (tag === "script" || tag === "style" || tag === "noscript" || tag === "template") return true;
  // skip password-ish
  if (el.getAttribute && (el.getAttribute("type") || "").toLowerCase() === "password") return true;
  return false;
}

function isCrossOriginIframe(el, win) {
  const tag = (el && el.tagName || "").toLowerCase();
  if (tag !== "iframe") return false;
  try {
    // Accessing contentDocument throws for cross-origin.
    const doc = el.contentDocument;
    if (!doc) return true;
  } catch (e) {
    return true;
  }
  return false;
}

export function extractVisibleText(root, options) {
  const opts = { ...DEFAULT_EXTRACT_OPTIONS, ...(options || {}) };
  const doc = root && root.ownerDocument ? root.ownerDocument : (root && root.nodeType === 9 ? root : (typeof document !== "undefined" ? document : null));
  const win = (typeof window !== "undefined") ? window : (doc && doc.defaultView) || null;
  const scope = root && root.nodeType === 1 ? root : (doc ? doc.body || doc.documentElement : null);

  const started = now();
  const collected = [];
  const seen = new Set();
  let nodeCount = 0;
  let truncated = false;

  if (!scope) {
    return { text: "", nodeCount: 0, charCount: 0, truncated: false, durationMs: 0 };
  }

  // Candidate elements
  let candidates = [];
  try {
    const selector = opts.selectors.join(",");
    candidates = Array.from(scope.querySelectorAll(selector));
  } catch (e) {
    candidates = [];
  }

  for (const el of candidates) {
    if (now() - started > opts.maxTimeMs) { truncated = true; break; }
    if (nodeCount >= opts.maxNodes) { truncated = true; break; }
    if (collected.join(" ").length >= opts.maxChars) { truncated = true; break; }
    if (isSensitive(el)) continue;
    if (isHidden(el, win)) continue;
    if (isCrossOriginIframe(el, win)) continue;
    // skip if inside a sensitive or non-content ancestor
    let skipAncestor = false;
    let p = el.parentElement;
    while (p && p !== scope) {
      if (isSensitive(p)) { skipAncestor = true; break; }
      const tag = (p.tagName || "").toLowerCase();
      if (tag === "nav" || tag === "footer" || tag === "aside" || tag === "header") { skipAncestor = true; break; }
      if (p.getAttribute) {
        const role = (p.getAttribute("role") || "").toLowerCase();
        if (role === "navigation" || role === "banner" || role === "contentinfo" || role === "complementary") { skipAncestor = true; break; }
      }
      p = p.parentElement;
    }
    if (skipAncestor) continue;

    const text = (el.innerText || el.textContent || "").replace(/\s+/g, " ").trim();
    if (!text) continue;
    if (seen.has(text)) continue;
    seen.add(text);
    collected.push(text);
    nodeCount++;
  }

  let joined = collected.join(" ");
  if (joined.length > opts.maxChars) {
    joined = joined.slice(0, opts.maxChars);
    truncated = true;
  }

  return {
    text: joined,
    nodeCount: nodeCount,
    charCount: joined.length,
    truncated: truncated,
    durationMs: now() - started,
  };
}