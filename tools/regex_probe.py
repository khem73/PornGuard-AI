"""Find the real regex limit of this browser, with our own domain list.

    python tools/regex_probe.py

It reads extension/blocklist.txt, builds the regex that rules.js builds with
2, 3, 4 ... 8 domains per rule, and asks the browser's own
`chrome.declarativeNetRequest.isRegexSupported`. It then tries a real
`updateDynamicRules` with each rule set, because the rule compiler is the final
judge.
"""

from __future__ import annotations

import asyncio
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from browser_smoke import prepare_copy, new_browser, stop  # noqa: E402

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLOCKLIST = os.path.join(BASE, "extension", "blocklist.txt")


def domains() -> list[str]:
    with open(BLOCKLIST, encoding="utf-8") as fh:
        return [
            line.strip().lower()
            for line in fh
            if line.strip() and not line.startswith("#") and "." in line
        ]


def escape(text: str) -> str:
    return "".join(("\\" + ch) if ch in ".*+?^${}()|[]\\" else ch for ch in text)


def regex_for(group: list[str]) -> str:
    body = "|".join(escape(d) for d in group)
    return f"^https?://([^/]+\\.)?({body})(:\\d+)?(?:/.*)?$"


def groups(items: list[str], size: int) -> list[list[str]]:
    return [items[i : i + size] for i in range(0, len(items), size)]


async def main() -> int:
    items = domains()
    print(f"{len(items)} curated domains, longest {max(len(d) for d in items)} characters")
    root = tempfile.mkdtemp(prefix="pornguard-regex-")
    ext_dir = prepare_copy(os.path.join(root, "main"), keep_model=True)
    browser = new_browser(os.path.join(root, "main"), ext_dir, True, True)
    try:
        await browser.connect()
        with open(os.path.join(ext_dir, "manifest.json"), encoding="utf-8") as fh:
            name = json.load(fh)["name"]
        _, _t, session = await browser.find_extension(name)

        for size in (8, 6, 5, 4, 3, 2):
            patterns = [regex_for(group) for group in groups(items, size)]
            answer = await browser.evaluate(
                """
                (async () => {
                  const out = [];
                  for (const regex of %s) {
                    const res = await chrome.declarativeNetRequest.isRegexSupported({ regex });
                    out.push({ regex, ok: res.isSupported, reason: res.reason || "" });
                  }
                  return out;
                })()
                """
                % json.dumps(patterns),
                session,
            )
            bad = [row for row in answer if not row["ok"]]
            longest = max(len(row["regex"]) for row in answer)
            print(
                f"{size} per rule: {len(answer)} rules, longest regex {longest} chars, "
                f"{len(bad)} refused{'' if not bad else ' e.g. ' + bad[0]['reason']}"
            )

            rules = [
                {
                    "id": index + 1,
                    "priority": 100,
                    "action": {"type": "block"},
                    "condition": {"regexFilter": pattern, "resourceTypes": ["main_frame"]},
                }
                for index, pattern in enumerate(patterns)
            ]
            try:
                await browser.evaluate(
                    """
                    (async () => {
                      const dm = chrome.declarativeNetRequest;
                      const old = await dm.getDynamicRules();
                      await dm.updateDynamicRules({ removeRuleIds: old.map((r) => r.id), addRules: %s });
                      return true;
                    })()
                    """
                    % json.dumps(rules),
                    session,
                )
                print("    updateDynamicRules: accepted")
            except Exception as err:  # noqa: BLE001
                print(f"    updateDynamicRules: refused ({str(err)[:110]})")
    finally:
        stop(browser)
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
