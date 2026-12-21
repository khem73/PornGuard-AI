"""V031 acceptance hardening real-Edge regression test.

Covers dashboard + legacy commitment enforcement, keyword add/edit validation
and edit-at-limit, legacy website export/import round-trip, media memory
disclosure/clear, and model-free copy loading.
"""

import asyncio
import json
import os
import shutil
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import browser_smoke as bs  # noqa: E402
bs.set_browser("edge")
bs.edge_path = bs.browser_path
import browser_status_test as bst  # noqa: E402
import browser_website_acceptance_test as w  # noqa: E402

EXTENSION_NAME = "PornGuard AI - Model-Free Dev"
REPORT = os.path.join(HERE, "browser_hardening_acceptance_report.json")
SENTENCE = "I choose to protect myself."


async def dash_eval(browser, session, expression):
    return await browser.evaluate(expression, session, await_promise=False)


async def get_settings(browser, session):
    return await browser.evaluate(
        "(async () => { const { settings } = await chrome.storage.local.get('settings'); return settings || {}; })()",
        session,
    )


async def set_settings(browser, session, patch):
    return await browser.evaluate(
        "(async () => { const { settings } = await chrome.storage.local.get('settings'); "
        f"await chrome.storage.local.set({{ settings: {{ ...(settings || {{}}), ...{json.dumps(patch)} }} }}); "
        "const r = await chrome.storage.local.get('settings'); return r.settings; })()",
        session,
    )


async def reload_and_wait(browser, session):
    await browser.send("Page.reload", {}, session=session)
    await asyncio.sleep(0.8)

    async def ready():
        try:
            return await browser.evaluate("document.readyState === 'complete'", session, await_promise=False)
        except Exception:
            return None

    await bst.wait_until(ready, timeout=8.0, step=0.15)


async def go_section(browser, session, name):
    await dash_eval(browser, session, f"document.querySelector('nav button[data-section={json.dumps(name)}]').click()")

    async def shown():
        try:
            return await browser.evaluate(
                f"!document.getElementById('section-{name}').classList.contains('hidden')",
                session, await_promise=False,
            )
        except Exception:
            return None

    return await bst.wait_until(shown, timeout=6.0, step=0.15)


async def wait_until(fn, timeout=8.0):
    return await bst.wait_until(fn, timeout=timeout, step=0.15)


async def run(report, root, headless):
    checks = []

    def rec(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": str(detail)[:300]})
        print(f"{'PASS' if ok else 'FAIL'} {name}" + (f" :: {detail}" if detail and not ok else ""))

    ext_dir = w.build_test_copy(root)
    profile = os.path.join(root, "profile")
    browser = w.launch_browser(profile, ext_dir, headless, os.path.join(root, "edge-hardening.log"))
    dash_tid = None
    options_tid = None
    try:
        await browser.connect()
        ext_id, _worker, worker = await browser.find_extension(EXTENSION_NAME)
        await bst.wait_rule_state(browser, worker, "redirect", timeout=25.0)
        report["extension_id"] = ext_id

        # ---- Dashboard: Long Sentence refusal and authorized success ----
        seed = {
            "enabled": True, "blockAdult": True, "safeSearch": True, "shorts": True,
            "longSentence": True, "lockUntil": 0,
            "categories": {"social": True, "gaming": False, "gambling": False, "dating": False},
            "customBlock": [{"id": "b1", "hostname": "block-one.test", "enabled": True, "includeSubdomains": False, "createdAt": 1}],
            "allowList": [],
            "customKeywords": [{"id": "k1", "text": "bad phrase", "enabled": True, "scopes": ["url", "title", "visible_text"], "matchMode": "exact_phrase"}],
            "shortsPlatforms": {"youtube": True, "instagram": True, "facebook": True},
        }
        dash_tid, dsess = await w.open_dashboard(browser, ext_id)
        await set_settings(browser, dsess, seed)
        await reload_and_wait(browser, dsess)
        await go_section(browser, dsess, "settings")
        await wait_until(lambda: browser.evaluate("document.getElementById('setEnabled').checked === true && !document.getElementById('setEnabled').disabled", dsess, await_promise=False))
        await dash_eval(browser, dsess, "document.getElementById('setEnabled').click()")
        modal_open = await wait_until(lambda: browser.evaluate("!document.getElementById('sentenceModal').hidden", dsess, await_promise=False))
        rec("dashboard Long Sentence opens confirmation for protection off", bool(modal_open))
        await dash_eval(browser, dsess, "document.getElementById('sentenceCancel').click()")
        await asyncio.sleep(0.3)
        s = await get_settings(browser, dsess)
        notice = await browser.evaluate("document.getElementById('accessNotice').textContent", dsess, await_promise=False)
        rec("dashboard cancel keeps protection on with explanation", s.get("enabled") is True and "refused" in notice.lower(), notice)

        await dash_eval(browser, dsess, "document.getElementById('setEnabled').click()")
        await wait_until(lambda: browser.evaluate("!document.getElementById('sentenceModal').hidden", dsess, await_promise=False))
        await dash_eval(browser, dsess, "document.getElementById('sentenceInput').value = 'wrong words'; document.getElementById('sentenceOk').click()")
        await asyncio.sleep(0.2)
        s = await get_settings(browser, dsess)
        still_open = await browser.evaluate("!document.getElementById('sentenceModal').hidden", dsess, await_promise=False)
        rec("dashboard wrong sentence is refused", s.get("enabled") is True and still_open is True)
        await dash_eval(browser, dsess, f"document.getElementById('sentenceInput').value = {json.dumps(SENTENCE)}; document.getElementById('sentenceOk').click()")
        saved = await w.wait_settings(browser, worker, lambda st: st.get("enabled") is False)
        rec("dashboard exact sentence authorizes protection off", bool(saved))

        # Reset enabled and test website/trusted and keyword weakening.
        await set_settings(browser, dsess, {"enabled": True})
        await reload_and_wait(browser, dsess)
        await go_section(browser, dsess, "websites")
        await asyncio.sleep(0.6)
        await dash_eval(browser, dsess, "window.confirm = () => true; document.getElementById('weHost').value = 'trusted-new.test'; document.getElementById('weAdd').click()")
        modal_open = await wait_until(lambda: browser.evaluate("!document.getElementById('sentenceModal').hidden", dsess, await_promise=False))
        rec("dashboard trusted exception addition asks Long Sentence", bool(modal_open))
        await dash_eval(browser, dsess, "document.getElementById('sentenceCancel').click()")
        await asyncio.sleep(0.3)
        s = await get_settings(browser, dsess)
        rec("dashboard trusted cancellation preserves list", (s.get("allowList") or []) == [], str(s.get("allowList")))
        await dash_eval(browser, dsess, "document.getElementById('weHost').value = 'trusted-new.test'; document.getElementById('weAdd').click()")
        await wait_until(lambda: browser.evaluate("!document.getElementById('sentenceModal').hidden", dsess, await_promise=False))
        await dash_eval(browser, dsess, f"document.getElementById('sentenceInput').value = {json.dumps(SENTENCE)}; document.getElementById('sentenceOk').click()")
        saved = await w.wait_settings(browser, worker, lambda st: any(isinstance(e, dict) and e.get("hostname") == "trusted-new.test" for e in (st.get("allowList") or [])))
        rec("dashboard exact sentence authorizes trusted exception", bool(saved))

        # Keyword validation UI: duplicate, oversized, boundary, no truncation, edit-at-limit.
        await go_section(browser, dsess, "keywords")
        await asyncio.sleep(0.4)
        long_text = "b" * 121
        await dash_eval(browser, dsess, f"document.getElementById('kwText').value = {json.dumps(long_text)}; document.getElementById('kwAdd').click()")
        await asyncio.sleep(0.3)
        kw_status = await browser.evaluate("document.getElementById('kwStatus').textContent", dsess, await_promise=False)
        input_value = await browser.evaluate("document.getElementById('kwText').value", dsess, await_promise=False)
        s = await get_settings(browser, dsess)
        rec("dashboard keyword >120 shows inline error and does not truncate or save", "120" in kw_status and len(input_value) == 121 and len(s.get("customKeywords") or []) == 1, kw_status)
        dup_text = " bad   phrase "
        await dash_eval(browser, dsess, f"document.getElementById('kwText').value = {json.dumps(dup_text)}; document.getElementById('kwAdd').click()")
        await asyncio.sleep(0.3)
        kw_status = await browser.evaluate("document.getElementById('kwStatus').textContent", dsess, await_promise=False)
        s = await get_settings(browser, dsess)
        rec("dashboard duplicate keyword shows inline error and preserves list", "already exists" in kw_status.lower() and len(s.get("customKeywords") or []) == 1, kw_status)
        exact_120 = "c" * 120
        await dash_eval(browser, dsess, f"document.getElementById('kwText').value = {json.dumps(exact_120)}; document.getElementById('kwAdd').click()")
        saved = await w.wait_settings(browser, worker, lambda st: any(e.get("text") == exact_120 for e in (st.get("customKeywords") or [])))
        rec("dashboard exactly 120-char keyword saves", bool(saved))

        # Fill to 200 directly, then edit an existing keyword and refuse add.
        full_kw = [{"id": f"cap{i}", "text": f"kw{i}", "enabled": True, "scopes": ["url"], "matchMode": "exact_phrase"} for i in range(200)]
        await set_settings(browser, dsess, {"customKeywords": full_kw, "longSentence": False})
        await reload_and_wait(browser, dsess)
        await go_section(browser, dsess, "keywords")
        await asyncio.sleep(0.5)
        await dash_eval(browser, dsess, "window.prompt = () => 'edited-at-limit'")
        await dash_eval(browser, dsess, "Array.from(document.querySelectorAll('#kwTable tr button')).find(b => b.textContent === 'Edit').click()")
        saved = await w.wait_settings(browser, worker, lambda st: any(e.get("id") == "cap0" and e.get("text") == "edited-at-limit" for e in (st.get("customKeywords") or [])))
        rec("dashboard edit at 200-entry cap succeeds", bool(saved))
        await dash_eval(browser, dsess, "document.getElementById('kwText').value = 'over-cap-new'; document.getElementById('kwAdd').click()")
        await asyncio.sleep(0.3)
        kw_status = await browser.evaluate("document.getElementById('kwStatus').textContent", dsess, await_promise=False)
        s = await get_settings(browser, dsess)
        rec("dashboard add at 200-entry cap refused with inline error", "200" in kw_status and len(s.get("customKeywords") or []) == 200, kw_status)
        await set_settings(browser, dsess, {"customKeywords": seed["customKeywords"]})

        # ---- Timer lock refuses protected writes even if UI guard is bypassed ----
        locked_until = int(time.time() * 1000) + 600000
        await set_settings(browser, dsess, {"longSentence": False, "lockUntil": locked_until, "enabled": True, "customBlock": seed["customBlock"], "allowList": []})
        await reload_and_wait(browser, dsess)
        await go_section(browser, dsess, "settings")
        disabled = await browser.evaluate("document.getElementById('setEnabled').disabled", dsess, await_promise=False)
        rec("dashboard timer lock disables general controls", disabled is True)
        await dash_eval(browser, dsess, "const el = document.getElementById('setEnabled'); el.disabled = false; el.click()")
        await asyncio.sleep(0.4)
        s = await get_settings(browser, dsess)
        notice = await browser.evaluate("document.getElementById('accessNotice').textContent", dsess, await_promise=False)
        rec("dashboard timer lock refuses protected general write with explanation", s.get("enabled") is True and "locked" in notice.lower(), notice)
        await go_section(browser, dsess, "websites")
        await asyncio.sleep(0.5)
        await dash_eval(browser, dsess, "document.getElementById('wbHost').value = 'locked-add.test'; document.getElementById('wbAdd').click()")
        await asyncio.sleep(0.4)
        s = await get_settings(browser, dsess)
        notice = await browser.evaluate("document.getElementById('accessNotice').textContent", dsess, await_promise=False)
        rec("dashboard timer lock refuses protected website write", not any((isinstance(e, dict) and e.get("hostname") == "locked-add.test") for e in (s.get("customBlock") or [])) and "locked" in notice.lower(), notice)

        # ---- Media memory disclosure and clear control ----
        await set_settings(browser, dsess, {"lockUntil": 0, "enabled": True, "blockAdult": True, "longSentence": False})
        await reload_and_wait(browser, dsess)
        await go_section(browser, dsess, "activity")
        disclosure = await browser.evaluate("document.getElementById('mediaMemoryDisclosure').textContent", dsess, await_promise=False)
        rec("dashboard discloses media memory cap, retention, purpose and clear location",
            all(p in disclosure for p in ["5,000", "30 days", "flagged media URLs", "re-blur", "Clear media memory", "Activity counters and diagnostic exports do not include"]), disclosure)
        await browser.evaluate(
            "(async () => { await chrome.storage.local.set({ mediaMemory: { 'https://media.example.test/flagged.jpg': { ts: Date.now(), verdict: 'explicit' } } }); })()",
            dsess,
        )
        await w.close_page(browser, dash_tid)
        dash_tid = None
        popup_tid, popup_sess = await w.open_page(browser, f"chrome-extension://{ext_id}/popup.html")
        try:
            await wait_until(lambda: browser.evaluate("Boolean(document.getElementById('forget'))", popup_sess, await_promise=False))
            await dash_eval(browser, popup_sess, "document.getElementById('forget').click()")
            cleared = await wait_until(lambda: browser.evaluate(
                "chrome.storage.local.get('mediaMemory').then(r => r.mediaMemory && Object.keys(r.mediaMemory).length === 0)",
                popup_sess,
            ))
            rec("popup Clear media memory deletes retained entries", bool(cleared))
        finally:
            await w.close_page(browser, popup_tid)

        # ---- Legacy options: commitment modal, timer lock, export/import round-trip ----
        await set_settings(browser, worker, {
            "enabled": True, "longSentence": True, "lockUntil": 0,
            "customBlock": [
                {"id": "e1", "hostname": "exact-legacy.test", "enabled": True, "includeSubdomains": False, "createdAt": 1},
                {"id": "e2", "hostname": "sub-legacy.test", "enabled": True, "includeSubdomains": True, "createdAt": 2},
                {"id": "e3", "hostname": "disabled-legacy.test", "enabled": False, "includeSubdomains": False, "createdAt": 3},
            ],
            "allowList": [{"id": "a1", "hostname": "allow-legacy.test", "enabled": True, "includeSubdomains": False, "createdAt": 4}],
        })
        options_tid, options_sess = await w.open_page(browser, f"chrome-extension://{ext_id}/options.html")
        await wait_until(lambda: browser.evaluate("Boolean(document.getElementById('fEnabled')) && document.getElementById('fEnabled').checked === true && !document.getElementById('fEnabled').disabled", options_sess, await_promise=False))
        await dash_eval(browser, options_sess, "document.getElementById('fEnabled').click()")
        opens = await wait_until(lambda: browser.evaluate("!document.getElementById('modal').hidden", options_sess, await_promise=False))
        rec("legacy Long Sentence opens confirmation for protection off", bool(opens))
        await dash_eval(browser, options_sess, "document.getElementById('modalCancel').click()")
        await asyncio.sleep(0.3)
        s = await get_settings(browser, worker)
        rec("legacy cancel keeps protection on", s.get("enabled") is True)
        await dash_eval(browser, options_sess, "document.getElementById('fEnabled').click()")
        await wait_until(lambda: browser.evaluate("!document.getElementById('modal').hidden", options_sess, await_promise=False))
        await dash_eval(browser, options_sess, f"document.getElementById('sentenceInput').value = {json.dumps(SENTENCE)}; document.getElementById('modalOk').click()")
        saved = await w.wait_settings(browser, worker, lambda st: st.get("enabled") is False)
        rec("legacy exact sentence authorizes protection off", bool(saved))

        await set_settings(browser, worker, {"enabled": True, "longSentence": False, "lockUntil": int(time.time() * 1000) + 600000})
        await reload_and_wait(browser, options_sess)
        disabled = await browser.evaluate("document.getElementById('fEnabled').disabled", options_sess, await_promise=False)
        rec("legacy timer lock disables protected controls", disabled is True)
        await dash_eval(browser, options_sess, "const el = document.getElementById('fEnabled'); el.disabled = false; el.click()")
        await asyncio.sleep(0.4)
        s = await get_settings(browser, worker)
        toast = await browser.evaluate("document.getElementById('toast').textContent", options_sess, await_promise=False)
        rec("legacy timer lock refuses protected write with explanation", s.get("enabled") is True and "locked" in toast.lower(), toast)

        # Legacy export preserves scope and round-trips through legacy bulk import.
        await set_settings(browser, worker, {"lockUntil": 0, "longSentence": False})
        await reload_and_wait(browser, options_sess)
        await asyncio.sleep(0.5)
        await dash_eval(browser, options_sess, """
          window.__capturedExport = null;
          URL.createObjectURL = (blob) => {
            blob.text().then((t) => { window.__capturedExport = t; });
            return 'blob:captured';
          };
          HTMLAnchorElement.prototype.click = function () {};
          document.getElementById('tabBlock').click();
          document.getElementById('bulkExport').click();
        """)
        exported = await wait_until(lambda: browser.evaluate("window.__capturedExport", options_sess, await_promise=False))
        rec("legacy block export serializes hostnames not [object Object]",
            bool(exported) and "[object Object]" not in exported and "=exact-legacy.test" in exported and "sub-legacy.test" in exported and "!=disabled-legacy.test" in exported, str(exported))
        await dash_eval(browser, options_sess, "window.__capturedExport = null; document.getElementById('tabAllow').click(); document.getElementById('bulkExport').click()")
        exported_allow = await wait_until(lambda: browser.evaluate("window.__capturedExport", options_sess, await_promise=False))
        rec("legacy allow export is separate and preserves scope",
            bool(exported_allow) and "=allow-legacy.test" in exported_allow and "exact-legacy.test" not in exported_allow, str(exported_allow))

        await set_settings(browser, worker, {"customBlock": []})
        await reload_and_wait(browser, options_sess)
        await asyncio.sleep(0.5)
        await dash_eval(browser, options_sess, f"document.getElementById('tabBlock').click(); document.getElementById('bulkInput').value = {json.dumps(exported)}; document.getElementById('bulkPreview').click();")
        await asyncio.sleep(0.2)
        await dash_eval(browser, options_sess, "document.getElementById('bulkApply').click()")
        saved = await w.wait_settings(browser, worker, lambda st: len(st.get("customBlock") or []) == 3)
        blocks = (saved or {}).get("customBlock", []) if saved else []
        by_host = {e.get("hostname"): e for e in blocks if isinstance(e, dict)}
        rec("legacy import round-trip restores hostname and exact/subdomain scope",
            len(blocks) == 3
            and by_host.get("exact-legacy.test", {}).get("includeSubdomains") is False
            and by_host.get("sub-legacy.test", {}).get("includeSubdomains") is True
            and by_host.get("disabled-legacy.test", {}).get("enabled") is False
            and by_host.get("disabled-legacy.test", {}).get("includeSubdomains") is False,
            blocks)
    except Exception as exc:  # noqa: BLE001
        rec("hardening acceptance flow completed without exception", False, repr(exc))
    finally:
        for tid in (dash_tid, options_tid):
            if tid:
                try:
                    await w.close_page(browser, tid)
                except Exception:
                    pass
        try:
            bs.stop(browser)
        except Exception:
            pass
    report["checks"] = checks
    report["passed"] = sum(1 for c in checks if c["ok"])
    report["failed"] = sum(1 for c in checks if not c["ok"])
    return 0 if report["failed"] == 0 else 1


def main():
    headless = "--headed" not in sys.argv
    report = {"date": time.strftime("%Y-%m-%d %H:%M:%S"), "browser": "", "extension_name": EXTENSION_NAME}
    root = tempfile.mkdtemp(prefix="pornguard-hardening-")
    try:
        code = asyncio.run(run(report, root, headless))
    finally:
        shutil.rmtree(root, ignore_errors=True)
    with open(REPORT, "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
        fh.write("\n")
    print(f"\nRESULT: {'PASS' if code == 0 else 'FAIL'} ({report.get('passed', 0)} PASS, {report.get('failed', 0)} FAIL)")
    return code


if __name__ == "__main__":
    sys.exit(main())
