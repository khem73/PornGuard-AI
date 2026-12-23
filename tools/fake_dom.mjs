// A very small fake DOM for testing content.js without a browser.
// Only what content.js uses: elements, classes, attributes, a scan list,
// storage, messages, and fake timers. Not a general DOM.
//
// The environment now records instrumentation so tests can prove that
// pre-consent work is absent instead of relying on no-op mocks.

export function createDeferred() {
  let resolve;
  let reject;
  const promise = new Promise((res, rej) => {
    resolve = res;
    reject = rej;
  });
  return { promise, resolve, reject };
}

export function createEnv(options = {}) {
  const media = options.media || []; // [{tag:"IMG", url, poster, width, height, video}]

  const storage = { ...(options.storage || {}) };
  const timers = { timeouts: [], intervals: [] };
  const listenerCount = { onChanged: 0 };
  const changeListeners = [];
  const intervalMap = new Map();
  const messages = [];
  let messageHandler = options.onMessage || (async () => ({ verdict: "safe" }));

  const instrumentation = {
    mutationObservers: [],
    mutationObserve: [],
    mutationDisconnect: [],
    querySelectorAll: [],
    windowAddEventListener: [],
    windowRemoveEventListener: [],
    documentAddEventListener: [],
    documentRemoveEventListener: [],
    elementAddEventListener: [],
    elementRemoveEventListener: [],
    storageSet: [],
    storageSetKeys: [],
    timeouts: [],
    intervals: [],
    clearedTimeouts: [],
    clearedIntervals: [],
    messages: messages,
  };

  class ClassList {
    constructor(el) {
      this.el = el;
      this.set = new Set();
    }
    add(...names) {
      names.forEach((name) => this.set.add(name));
    }
    remove(...names) {
      names.forEach((name) => this.set.delete(name));
    }
    contains(name) {
      return this.set.has(name);
    }
    toggle(name, on) {
      if (on === undefined ? !this.set.has(name) : on) this.set.add(name);
      else this.set.delete(name);
    }
  }

  function recordQuery(scope, selector, result) {
    instrumentation.querySelectorAll.push({ scope, selector: String(selector), count: Array.isArray(result) ? result.length : 0 });
    return result;
  }

  function makeElement(item = {}) {
    const el = {
      tagName: item.tag || "IMG",
      dataset: {},
      attributes: {},
      src: item.url || "",
      currentSrc: item.url || "",
      poster: item.poster || "",
      style: {},
      videoWidth: item.width || 800,
      videoHeight: item.height || 600,
      paused: item.paused !== false,
      ended: item.ended === true,
      readyState: item.readyState === undefined ? 4 : item.readyState,
      textContent: "",
      id: "",
      classList: null,
      listeners: {},
      children: [],
      pause() {
        this.paused = true;
      },
      play() {
        this.paused = false;
      },
      setAttribute(name, value) {
        this.attributes[name] = String(value);
      },
      removeAttribute(name) {
        delete this.attributes[name];
      },
      getAttribute(name) {
        return this.attributes[name];
      },
      addEventListener(type, fn) {
        (this.listeners[type] ||= []).push(fn);
        instrumentation.elementAddEventListener.push({ tag: this.tagName, type });
      },
      removeEventListener(type, fn) {
        instrumentation.elementRemoveEventListener.push({ tag: this.tagName, type });
      },
      closest() {
        return null;
      },
      appendChild(child) {
        this.children.push(child);
        return child;
      },
      getBoundingClientRect() {
        return {
          width: item.box === undefined ? 400 : item.box,
          height: item.box === undefined ? 400 : item.box,
          top: 10,
          bottom: 410,
          left: 0,
          right: 400,
        };
      },
      getContext() {
        return { drawImage() {}, getImageData: () => ({ data: new Uint8ClampedArray(4) }) };
      },
      toDataURL() {
        return "data:image/jpeg;base64,AAAA";
      },
      querySelectorAll(selector) {
        const result = [];
        instrumentation.elementQuerySelectorAll = instrumentation.elementQuerySelectorAll || [];
        instrumentation.elementQuerySelectorAll.push({ tag: this.tagName, selector: String(selector) });
        return result;
      },
    };
    el.classList = new ClassList(el);
    return el;
  }

  const elements = media.map((item) => makeElement(item));
  const body = makeElement({ tag: "BODY" });
  const documentElement = makeElement({ tag: "HTML" });

  const document = {
    readyState: "complete",
    visibilityState: "visible",
    body,
    documentElement,
    addEventListener(type, fn) {
      instrumentation.documentAddEventListener.push({ type });
    },
    removeEventListener(type, fn) {
      instrumentation.documentRemoveEventListener.push({ type });
    },
    createElement(tag) {
      return makeElement({ tag: String(tag).toUpperCase() });
    },
    contains() { return true; },
    querySelectorAll(selector) {
      const text = String(selector);
      let result = [];
      if (text === "img, video") result = elements;
      else if (text === "[data-guardian]") result = elements.filter((el) => el.attributes["data-guardian"]);
      else if (text.includes("background-image")) result = options.backgrounds || [];
      else result = [];
      return recordQuery("document", selector, result);
    },
  };

  const window = {
    innerHeight: 900,
    addEventListener(type, fn) {
      instrumentation.windowAddEventListener.push({ type });
    },
    removeEventListener(type, fn) {
      instrumentation.windowRemoveEventListener.push({ type });
    },
    location: { hostname: options.hostname || "example.com", pathname: "/" },
  };

  const location = window.location;

  class MutationObserver {
    constructor(callback) {
      this.callback = callback;
      this.target = null;
      this.options = null;
      instrumentation.mutationObservers.push(this);
    }
    observe(target, options) {
      this.target = target;
      this.options = options || null;
      instrumentation.mutationObserve.push({ observer: this, target, options: options || null });
    }
    disconnect() {
      instrumentation.mutationDisconnect.push({ observer: this });
    }
  }

  const chrome = {
    storage: {
      local: {
        async get(key) {
          if (key === null || key === undefined) return { ...storage };
          if (typeof key === "string") return { [key]: storage[key] };
          if (Array.isArray(key)) return Object.fromEntries(key.map((k) => [k, storage[k]]));
          const out = { ...(key || {}) };
          for (const name of Object.keys(key || {})) {
            if (name in storage) out[name] = storage[name];
          }
          return out;
        },
        async set(values) {
          const keys = Object.keys(values || {});
          instrumentation.storageSet.push({ values: { ...(values || {}) } });
          instrumentation.storageSetKeys.push(...keys);
          Object.assign(storage, values);
          return undefined;
        },
      },
      onChanged: {
        addListener(fn) {
          listenerCount.onChanged += 1;
          if (typeof fn === "function") changeListeners.push(fn);
        },
      },
    },
    runtime: {
      async sendMessage(message) {
        messages.push(message);
        instrumentation.messages.push(message);
        return messageHandler(message);
      },
    },
  };

  const env = {
    document,
    window,
    location,
    chrome,
    storage,
    timers,
    messages,
    elements,
    body,
    listenerCount,
    instrumentation,
    _intervals: intervalMap,
    createDeferred,
    setMessageHandler(fn) {
      messageHandler = fn;
    },
    // Run one scheduled sweep, like the page does every 2.5 s. Cleared
    // intervals are not run.
    runInterval() {
      for (const fn of [...intervalMap.values()]) fn();
    },
    runTimeouts() {
      const list = timers.timeouts.splice(0, timers.timeouts.length);
      for (const fn of list) fn();
    },
    changeSettings(next) {
      const oldValue = storage.settings;
      storage.settings = next;
      for (const fn of changeListeners) {
        fn({ settings: { oldValue, newValue: next } }, "local");
      }
    },
    changeStorage(next) {
      const changes = {};
      for (const [key, value] of Object.entries(next || {})) {
        changes[key] = { oldValue: storage[key], newValue: value };
        storage[key] = value;
      }
      for (const fn of changeListeners) fn(changes, "local");
    },
    intervalCount() {
      return intervalMap.size;
    },
    chip() {
      return body.children.find((el) => el.id === "guardian-chip") || null;
    },
    byUrl(url) {
      return elements.filter((el) => (el.currentSrc || el.src) === url);
    },
  };

  document.__MutationObserver = MutationObserver;
  env.MutationObserver = MutationObserver;

  return env;
}

// Run the real content.js in the fake environment.
export function loadContentScript(code, env) {
  let timerCounter = 0;
  const fakeSetTimeout = (fn) => {
    const id = ++timerCounter;
    env.timers.timeouts.push(fn);
    env.instrumentation.timeouts.push({ id, cleared: false });
    return id;
  };
  const fakeClearTimeout = (id) => {
    env.instrumentation.clearedTimeouts.push(id);
  };
  const fakeSetInterval = (fn) => {
    const id = ++timerCounter;
    env.timers.intervals.push(fn);
    env._intervals.set(id, fn);
    env.instrumentation.intervals.push({ id, cleared: false });
    return id;
  };
  const fakeClearInterval = (id) => {
    env._intervals.delete(id);
    env.instrumentation.clearedIntervals.push(id);
  };
  const run = new Function(
    "chrome",
    "document",
    "window",
    "location",
    "MutationObserver",
    "setTimeout",
    "setInterval",
    "clearInterval",
    "clearTimeout",
    code
  );
  run(
    env.chrome,
    env.document,
    env.window,
    env.location,
    env.MutationObserver,
    fakeSetTimeout,
    fakeSetInterval,
    fakeClearInterval,
    fakeClearTimeout
  );
  return env;
}

export const flush = (ms = 20) => new Promise((resolve) => setTimeout(resolve, ms));
