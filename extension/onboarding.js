// First-run page. It opens once, at install.
// This file is small on purpose: the page is text, and a page that cannot fail
// is better than a page with features.

const $ = (id) => document.getElementById(id);

try {
  $("version").textContent = `v${chrome.runtime.getManifest().version}`;
} catch (err) {
  // Opened outside the extension there is no chrome object. Leave the version out.
}

$("settings").addEventListener("click", () => chrome.runtime.openOptionsPage());
$("done").addEventListener("click", () => window.close());
