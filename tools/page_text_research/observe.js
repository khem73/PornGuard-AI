// V029 debounced mutation observer helper. Research-only.
// Does not rescan the entire document for every mutation.

export function createDebouncedObserver(callback, options) {
  const opts = {
    debounceMs: 250,
    maxPending: 1,
    ... (options || {}),
  };
  let timer = null;
  let pending = false;
  let observer = null;
  let cancelled = false;

  function schedule() {
    if (cancelled) return;
    if (timer) clearTimeout(timer);
    timer = setTimeout(() => {
      timer = null;
      if (cancelled) return;
      if (pending) return; // drop if already processing
      pending = true;
      try {
        callback();
      } finally {
        pending = false;
      }
    }, opts.debounceMs);
  }

  function start(root) {
    if (typeof MutationObserver === "undefined") return null;
    observer = new MutationObserver((mutations) => {
      // Only trigger if relevant nodes added/changed; keep bounded.
      let relevant = false;
      for (const m of mutations) {
        if (m.type === "childList" && (m.addedNodes.length || m.removedNodes.length)) {
          relevant = true;
          break;
        }
        if (m.type === "characterData") {
          relevant = true;
          break;
        }
      }
      if (relevant) schedule();
    });
    observer.observe(root || (typeof document !== "undefined" ? document.body : null), {
      childList: true,
      subtree: true,
      characterData: true,
    });
    return observer;
  }

  function stop() {
    cancelled = true;
    if (timer) clearTimeout(timer);
    timer = null;
    if (observer) observer.disconnect();
    observer = null;
  }

  function cancel() {
    if (timer) clearTimeout(timer);
    timer = null;
    pending = false;
  }

  return { start, stop, cancel, schedule };
}