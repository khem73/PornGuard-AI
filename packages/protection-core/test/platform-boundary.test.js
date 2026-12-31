import test from "node:test";
import assert from "node:assert/strict";
import { readdir, readFile } from "node:fs/promises";

const sourceDirectory = new URL("../src/", import.meta.url);
const sourceFiles = (await readdir(sourceDirectory))
  .filter((name) => name.endsWith(".js"))
  .sort();

const forbiddenPatterns = [
  { label: "Chrome extension API", pattern: /\bchrome\s*\./ },
  { label: "WebExtensions browser API", pattern: /\bbrowser\s*\./ },
  { label: "DOM/window globals", pattern: /\b(?:window|document|navigator)\b/ },
  { label: "browser storage globals", pattern: /\b(?:localStorage|sessionStorage|indexedDB)\b/ },
  { label: "direct network access", pattern: /\bfetch\s*\(/ },
  { label: "worker-only global", pattern: /\bself\s*\./ },
  { label: "Android framework import", pattern: /\bfrom\s*["'][^"']*(?:android|androidx|kotlin)[^"']*["']/i },
];

test("shared protection core remains platform-neutral", async () => {
  assert.ok(sourceFiles.length > 0, "expected shared JavaScript source files");

  for (const fileName of sourceFiles) {
    const source = await readFile(new URL(fileName, sourceDirectory), "utf8");
    for (const { label, pattern } of forbiddenPatterns) {
      assert.equal(
        pattern.test(source),
        false,
        `${fileName} must not directly depend on ${label}`,
      );
    }
  }
});
