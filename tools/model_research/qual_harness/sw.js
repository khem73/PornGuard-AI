// Research probe only. NOT production code.
// This service worker lets the local Edge test find the research extension by
// its manifest name. It has no content logic and no permissions.
chrome.runtime.onMessage.addListener(() => false);
setInterval(() => {}, 30000);
