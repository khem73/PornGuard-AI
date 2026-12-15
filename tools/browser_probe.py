"""Print the Edge targets and what each one can see. Debug helper only.

    python tools/browser_probe.py
"""

from __future__ import annotations

import asyncio
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from browser_smoke import prepare_copy, new_browser, stop


async def main() -> int:
    root = tempfile.mkdtemp(prefix="pornguard-probe-")
    ext_dir = prepare_copy(os.path.join(root, "main"), keep_model=True)
    browser = new_browser(os.path.join(root, "main"), ext_dir, True, True)
    try:
        await browser.connect()
        await asyncio.sleep(3)
        targets = await browser.targets()
        for target in targets:
            print(f"{target['type']:<16} {target.get('url', '')[:90]}")
        for target in targets:
            if target["type"] not in ("service_worker", "background_page"):
                continue
            session = await browser.attach(target["targetId"])
            info = await browser.evaluate(
                """
                ({
                  hasChrome: typeof chrome,
                  keys: typeof chrome === "object" ? Object.keys(chrome).slice(0, 12) : [],
                  id: chrome && chrome.runtime && chrome.runtime.id,
                  hasStorage: !!(chrome && chrome.storage),
                  manifest: chrome && chrome.runtime ? chrome.runtime.getManifest().name : null,
                })
                """,
                session,
            )
            print(json.dumps(info, indent=2))
    finally:
        stop(browser)
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
