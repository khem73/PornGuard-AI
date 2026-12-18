import { getSettings, saveSettings } from "./settings.js";

const sections = document.querySelectorAll("nav button[data-section]");
const panels = document.querySelectorAll("main section");

function showSection(name) {
  panels.forEach((p) => {
    p.classList.toggle("hidden", p.id !== `section-${name}`);
  });
  sections.forEach((b) => b.classList.toggle("active", b.dataset.section === name));
}

sections.forEach((b) => b.addEventListener("click", () => showSection(b.dataset.section)));

document.getElementById("openOptions").addEventListener("click", () => {
  chrome.tabs.create({ url: chrome.runtime.getURL("options.html") });
});
document.getElementById("goOptions1").addEventListener("click", () => {
  chrome.tabs.create({ url: chrome.runtime.getURL("options.html") });
});

const toast = document.getElementById("toast");
function showToast(text) {
  toast.textContent = text;
  toast.classList.add("show");
  setTimeout(() => toast.classList.remove("show"), 1800);
}

let keywords = [];

async function loadKeywords() {
  const settings = await getSettings();
  keywords = Array.isArray(settings.customKeywords) ? settings.customKeywords : [];
  renderTable();
}

function renderTable() {
  const tbody = document.getElementById("kwTable");
  tbody.innerHTML = "";
  if (!keywords.length) {
    const tr = document.createElement("tr");
    const td = document.createElement("td");
    td.colSpan = 5;
    td.textContent = "No custom keywords yet.";
    td.className = "muted";
    tr.appendChild(td);
    tbody.appendChild(tr);
    return;
  }
  keywords.forEach((entry, index) => {
    const tr = document.createElement("tr");
    const textTd = document.createElement("td");
    textTd.textContent = entry.text;
    const modeTd = document.createElement("td");
    modeTd.textContent = entry.matchMode;
    const scopesTd = document.createElement("td");
    scopesTd.textContent = (entry.scopes || []).join(", ");
    const enabledTd = document.createElement("td");
    const toggle = document.createElement("input");
    toggle.type = "checkbox";
    toggle.checked = entry.enabled !== false;
    toggle.addEventListener("change", async () => {
      keywords[index].enabled = toggle.checked;
      await persist();
      showToast("Saved");
    });
    enabledTd.appendChild(toggle);
    const actionsTd = document.createElement("td");
    const editBtn = document.createElement("button");
    editBtn.textContent = "Edit";
    editBtn.addEventListener("click", async () => {
      const newText = prompt("Edit keyword", entry.text);
      if (newText === null) return;
      const trimmed = newText.trim();
      if (!trimmed) { showToast("Empty keyword"); return; }
      keywords[index].text = trimmed;
      await persist();
      renderTable();
      showToast("Updated");
    });
    const delBtn = document.createElement("button");
    delBtn.textContent = "Delete";
    delBtn.addEventListener("click", async () => {
      keywords.splice(index, 1);
      await persist();
      renderTable();
      showToast("Deleted");
    });
    actionsTd.appendChild(editBtn);
    actionsTd.appendChild(delBtn);
    tr.appendChild(textTd);
    tr.appendChild(modeTd);
    tr.appendChild(scopesTd);
    tr.appendChild(enabledTd);
    tr.appendChild(actionsTd);
    tbody.appendChild(tr);
  });
}

async function persist() {
  await saveSettings({ customKeywords: keywords });
  // trigger background rebuild
  try { await chrome.runtime.sendMessage({ type: "refreshRules" }); } catch (e) {}
}

document.getElementById("kwAdd").addEventListener("click", async () => {
  const text = document.getElementById("kwText").value.trim();
  if (!text) { showToast("Enter a keyword"); return; }
  const mode = document.getElementById("kwMode").value;
  const scopes = Array.from(document.querySelectorAll(".kwScope:checked")).map((c) => c.value);
  if (!scopes.length) { showToast("Select at least one scope"); return; }
  const entry = {
    id: (crypto.randomUUID ? crypto.randomUUID() : `kw-${Date.now()}-${Math.random()}`),
    text,
    enabled: true,
    scopes,
    matchMode: mode,
  };
  keywords.push(entry);
  document.getElementById("kwText").value = "";
  await persist();
  renderTable();
  showToast("Added");
});

loadKeywords();
