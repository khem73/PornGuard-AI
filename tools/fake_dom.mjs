// A very small fake DOM for testing content.js without a browser.
// Only what content.js uses: elements, classes, attributes, a scan list,
// storage, messages, and fake timers. Not a general DOM.

export function createEnv(options = {}) {
  const media = options.media || []; // [{tag:"IMG", url, poster, width, height, video}]

  const storage = { ...(options.storage || {}) };
  const timers = { timeouts: [], intervals: [] };
  const listenerCount = { onChanged: 0 };
  const messages = [];
  let messageHandler = options.onMessage || (async () => ({ verdict: "safe" }));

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
      },
      removeEventListener() {},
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
      querySelectorAll() {
        return [];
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
    addEventListener() {},
    createElement(tag) {
      return makeElement({ tag: String(tag).toUpperCase() });
    },
    querySelectorAll(selector) {
      const text = String(selector);
      if (text === "img, video") return elements;
      if (text === "[data-guardian]") return elements.filter((el) => el.attributes["data-guardian"]);
      if (text.includes("background-image")) return options.backgrounds || [];
      return [];
    },
  };

  const window = {
    innerHeight: 900,
    addEventListener() {},
    location: { hostname: options.hostname || "example.com", pathname: "/" },
  };

  const location = window.location;

  class MutationObserver {
    observe() {}
    disconnect() {}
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
          Object.assign(storage, values);
          return undefined;
        },
      },
      onChanged: {
        addListener() {
          listenerCount.onChanged += 1;
        },
      },
    },
    runtime: {
      async sendMessage(message) {
        messages.push(message);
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
    setMessageHandler(fn) {
      messageHandler = fn;
    },
    // Run one scheduled sweep, like the page does every 2.5 s.
    runInterval() {
      for (const fn of timers.intervals) fn();
    },
    runTimeouts() {
      const list = timers.timeouts.splice(0, timers.timeouts.length);
      for (const fn of list) fn();
    },
    chip() {
      return body.children.find((el) => el.id === "guardian-chip") || null;
    },
    byUrl(url) {
      return elements.filter((el) => (el.currentSrc || el.src) === url);
    },
  };
  return env;
}

// Run the real content.js in the fake environment.
export function loadContentScript(code, env) {
  let intervalId = 0;
  const fakeSetTimeout = (fn) => {
    env.timers.timeouts.push(fn);
    return ++intervalId;
  };
  const fakeSetInterval = (fn) => {
    env.timers.intervals.push(fn);
    return ++intervalId;
  };
  const fakeClearInterval = () => {};
  const run = new Function(
    "chrome",
    "document",
    "window",
    "location",
    "MutationObserver",
    "setTimeout",
    "setInterval",
    "clearInterval",
    code
  );
  run(
    env.chrome,
    env.document,
    env.window,
    env.location,
    env.document.__MutationObserver || class {
      observe() {}
    },
    fakeSetTimeout,
    fakeSetInterval,
    fakeClearInterval
  );
  return env;
}

export const flush = (ms = 20) => new Promise((resolve) => setTimeout(resolve, ms));
