// Research probe only. NOT production code.
// This service worker has one purpose: let the local Edge test find the
// research extension by its manifest name. It has no content logic.
chrome.runtime.onMessage.addListener(() => false);
setInterval(() => {}, 30000);
