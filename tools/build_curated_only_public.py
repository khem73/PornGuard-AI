#!/usr/bin/env python3
"""Build an isolated model-free candidate from the project's curated blocklist.

The candidate excludes imported adult-domain feeds and third-party AI model
runtime files. It is a site/URL-keyword beta, not full AI protection.
It is a review candidate only; public_distribution_authorized remains false.

Run from the repository root:
    python tools/build_curated_only_public.py
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import sys
import subprocess
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import build  # noqa: E402
from tools.generate_candidate_icons import generate_icons  # noqa: E402

PROFILE = "public-curated-only"
CURATED_SOURCE = ROOT / "extension" / "blocklist.txt"
LEGACY_BLOCKLIST_NOTICE = "third_party_licenses/StevenBlack-hosts-license.txt"
PSL_NOTICE = "third_party_licenses/public_suffix_list-LICENSE.txt"
OISD_NOTICE = "third_party_licenses/oisd-LICENSE.txt"
MODEL_NOTICES_DIR = "third_party_licenses/notsosafety"
MODEL_PROVENANCE = "model_provenance.json"

NOTICES = """# Third-party notices — PornGuard AI curated-only review candidate

This package is a model-free site and URL-keyword beta. It contains no AI
model weights, no ONNX Runtime inference files, and no imported third-party
adult-domain feed snapshots.

## Project licence

PornGuard AI source code is licensed under GNU AGPL-3.0. See LICENSE.

## Public Suffix List

The domain normalizer uses the Public Suffix List under MPL-2.0. The applicable
licence text is supplied as third_party_licenses/public_suffix_list-LICENSE.txt.

## Project-maintained curated blocklist

The packaged site rules are generated only from extension/blocklist.txt.
No imported third-party adult-domain feed is included in this candidate.
The input file hash, normalized entry count, generated rule hash, and source
revision are recorded in blocklist-provenance.json.

The project describes this as its curated list. Entry-by-entry historical
origin has not been independently audited. This record is not a warranty of
third-party rights and does not constitute legal clearance.

AI image and video classification are unavailable in this build. This beta
does not provide complete protection. It is not authorized for public
distribution or store submission.
"""


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_json(path: Path) -> dict:
    with path.open(encoding="utf-8") as fh:
        value = json.load(fh)
    if not isinstance(value, dict):
        raise ValueError(f"Expected JSON object: {path}")
    return value


def replace_exactly_once(text: str, old: str, new: str, label: str) -> str:
    count = text.count(old)
    if count != 1:
        raise RuntimeError(f"Expected exactly one {label} marker, found {count}.")
    return text.replace(old, new, 1)


def load_curated_source() -> tuple[Path, dict, dict]:
    """Compile the project-maintained curated input without imported feeds."""
    from tools.make_big_list import parse

    if not CURATED_SOURCE.is_file():
        raise FileNotFoundError(CURATED_SOURCE)
    raw = CURATED_SOURCE.read_text(encoding="utf-8")
    active = [
        line.strip() for line in raw.splitlines()
        if line.strip() and not line.lstrip().startswith(("#", "!", ";"))
    ]
    if not active:
        raise RuntimeError("The project-curated blocklist is empty.")

    hosts_style = all(
        line.split() and line.split()[0] in ("0.0.0.0", "127.0.0.1")
        for line in active
    )
    source_kind = "hosts" if hosts_style else "plain"
    domains = sorted(parse(source_kind, raw))
    if len(domains) < 50:
        raise RuntimeError(
            f"Curated blocklist produced only {len(domains)} valid entries; refusing candidate."
        )

    compiled_rules = []
    for index in range(0, len(domains), 1000):
        compiled_rules.append({
            "id": len(compiled_rules) + 1,
            "priority": 80,
            "action": {
                "type": "redirect",
                "redirect": {"extensionPath": "/blocked.html"},
            },
            "condition": {
                "requestDomains": domains[index:index + 1000],
                "resourceTypes": ["main_frame"],
            },
        })

    rules_path = Path(build.stage_dir(PROFILE)) / "generated" / "adult.json"
    rules_path.parent.mkdir(parents=True, exist_ok=True)
    rules_path.write_text(
        json.dumps(compiled_rules, separators=(",", ":"), ensure_ascii=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )

    source_sha = sha256_file(CURATED_SOURCE)
    rules_sha = sha256_file(rules_path)
    source_commit = os.environ.get("PORNGUARD_SOURCE_COMMIT") or build._git_value(
        ["rev-parse", "HEAD"], "unknown"
    )
    meta = {
        "count": len(domains),
        "rules": len(compiled_rules),
        "sources": ["PornGuard AI curated list"],
        "provenance": "blocklist-provenance.json",
    }
    provenance = {
        "sources": [{
            "key": "project-curated",
            "title": "PornGuard AI project-maintained curated list",
            "commit": source_commit,
            "sha256": source_sha,
            "kind": source_kind,
            "acquired_utc": None,
            "parsed_domain_count": len(domains),
        }],
        "rules_sha256": rules_sha,
        "rules_file_size_bytes": rules_path.stat().st_size,
        "final_rule_count": len(domains),
        "deterministic": True,
        "third_party_domain_feeds_included": False,
    }
    return rules_path, meta, provenance


def prepare_candidate() -> tuple[Path, Path]:
    """Return (staged extension directory, output ZIP path)."""
    if build.prepare_stage("public") != 0:
        raise RuntimeError("Base model-free staging failed.")

    base_ext = Path(build.stage_ext("public"))
    target_root = Path(build.stage_dir(PROFILE))
    target_ext = Path(build.stage_ext(PROFILE))
    if target_root.exists():
        shutil.rmtree(target_root)
    target_root.mkdir(parents=True, exist_ok=True)
    shutil.copytree(base_ext, target_ext)

    # This profile has no media classifier. Lock the content script into the
    # unavailable state before its first protection sweep, and do not let a
    # stale aiMode value from an earlier installation re-enable media capture.
    content_script = target_ext / "content.js"
    content_code = content_script.read_text(encoding="utf-8")
    content_code = replace_exactly_once(
        content_code,
        "let aiUnavailable = false;",
        "let aiUnavailable = true; // this candidate has no media classifier",
        "no-AI content-script initial state",
    )
    stale_model_resets = content_code.count("aiUnavailable = false;")
    if stale_model_resets != 2:
        raise RuntimeError(
            f"Expected two stale model-state reset branches, found {stale_model_resets}."
        )
    content_code = content_code.replace("aiUnavailable = false;", "aiUnavailable = true;")
    content_script.write_text(content_code, encoding="utf-8", newline="\\n")

    # Copy the reviewed no-AI privacy notice into the package.
    privacy_notice_source = ROOT / "extension" / "PRIVACY_NOTICE_CURATED_ONLY.md"
    if not privacy_notice_source.is_file():
        raise FileNotFoundError(privacy_notice_source)
    shutil.copyfile(privacy_notice_source, target_ext / "PRIVACY_NOTICE.md")

    # Replace the historical, unverified extension icon PNGs with a fresh
    # geometric set generated from this repository's own script. The source
    # assets remain untouched; only this candidate staging directory changes.
    generated_icons = generate_icons(target_ext / "icons")

    rules_source, meta, provenance = load_curated_source()

    # Replace only the staged combined rule file; the source tree remains intact.
    rules_target = target_ext / "rules" / "adult.json"
    rules_target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(rules_source, rules_target)

    # Remove model-only provenance and notices: this profile ships no model.
    for rel in (MODEL_PROVENANCE, "MODEL_DISTRIBUTION_STATUS.json"):
        candidate = target_ext / rel
        if candidate.exists():
            candidate.unlink()
    model_notices = target_ext / MODEL_NOTICES_DIR
    if model_notices.exists():
        shutil.rmtree(model_notices)

    # Remove the unused model-upload UI and model-storage helper from this
    # model-free profile. There is no inference runtime in this package.
    options_html = target_ext / "options.html"
    html_text = options_html.read_text(encoding="utf-8").replace("\r\n", "\n")
    # Remove the model-specific status section if this source version has it.
    # Older revisions used a model-upload heading; newer revisions use AI engine.
    section_start = html_text.find('<section style="margin-top:24px" aria-labelledby="aiEngineHeading">')
    if section_start < 0:
        heading_token = "<h2>AI model (experimental)</h2>"
        heading_start = html_text.find(heading_token)
        if heading_start >= 0:
            section_start = html_text.rfind("<section", 0, heading_start)
    if section_start >= 0:
        section_end = html_text.find("</section>", section_start)
        if section_end < 0:
            raise RuntimeError("Could not locate the model-status section end in options.html.")
        html_text = html_text[:section_start] + html_text[section_end + len("</section>"):]
    options_html.write_text(html_text, encoding="utf-8")

    options_js = target_ext / "options.js"
    js_text = options_js.read_text(encoding="utf-8").replace("\r\n", "\n")
    js_lines = js_text.splitlines()
    js_lines = [line for line in js_lines if
                'from "./local_model_loader.js"' not in line and
                'from "./notsosafety_manifest.js"' not in line]
    js_text = "\n".join(js_lines) + "\n"
    model_code_start = js_text.find("// ---------------------------------------------------------------- AI model")
    if model_code_start >= 0:
        js_text = js_text[:model_code_start].rstrip() + "\n"
    options_js.write_text(js_text, encoding="utf-8")

    for rel in ("local_model_loader.js", "notsosafety_manifest.js", "demo.html", "demo.js", "demo.css"):
        candidate = target_ext / rel
        if candidate.exists():
            candidate.unlink()


    # Remove legacy dashboard navigation and its model-specific page entirely.
    popup_html = target_ext / "popup.html"
    popup_text = popup_html.read_text(encoding="utf-8")
    popup_text = replace_exactly_once(
        popup_text,
        '    <button class="primary" id="dashboard">Open dashboard</button>\n',
        "",
        "popup dashboard button",
    )
    popup_html.write_text(popup_text, encoding="utf-8", newline="\n")

    popup_js = target_ext / "popup.js"
    popup_code = popup_js.read_text(encoding="utf-8")
    popup_code = replace_exactly_once(
        popup_code,
        '''  $("dashboard").addEventListener("click", () => {
    chrome.tabs.create({ url: chrome.runtime.getURL("dashboard.html") });
    window.close();
  });

''',
        "",
        "popup dashboard handler",
    )
    popup_code = popup_code.replace("AI content blocker", "Site and URL keyword blocker")
    popup_code = popup_code.replace(
        "Site blocker · AI images off (dev build)",
        "Site and URL keyword blocker · AI media checks unavailable",
    )
    popup_code = popup_code.replace("Site blocker · AI off", "Site and URL keyword blocker")
    popup_code = popup_code.replace("AI ready.", "Protection rules ready.")
    warm_start = popup_code.find("// Start the model now, so the first page is not slow.")
    warm_end = popup_code.find("\nasync function init()", warm_start)
    if warm_start < 0 or warm_end < 0:
        raise RuntimeError("Could not locate popup model warm-up helper.")
    popup_code = popup_code[:warm_start] + '''// This profile has no image/video model to warm up.
async function warmEngine() {
  return showEngine();
}
''' + popup_code[warm_end:]
    popup_js.write_text(popup_code, encoding="utf-8", newline="\n")

    options_html = target_ext / "options.html"
    options_ui = options_html.read_text(encoding="utf-8")
    options_ui = replace_exactly_once(
        options_ui,
        '      <div class="row-actions" style="margin-bottom:16px"><button class="primary small" id="openDashboard">Open dashboard</button></div>\n',
        "",
        "options dashboard button",
    )
    options_ui = options_ui.replace("AI content blocker · version", "Site and URL keyword blocker · version")
    options_ui = options_ui.replace(
        "Turn all protection on or off. Site blocking, categories, safe search and image checks follow this switch.",
        "Turn site and URL keyword protection on or off. Site blocking, categories and safe-search rules follow this switch. AI image and video checks are unavailable in this build.",
    )
    options_ui = options_ui.replace(
        "These settings apply only when image detection is available.",
        "AI image and video checks are not included in this build. These media settings are disabled.",
    )
    options_ui = options_ui.replace(
        "Block known adult websites, even when the address is not on your list. The AI also checks the pictures on a new site.",
        "Block known adult websites using the bundled list and URL rules. Unlisted sites and images are not classified by AI in this build.",
    )
    options_ui = options_ui.replace('<select id="fSensitivity">', '<select id="fSensitivity" disabled>')
    options_ui = options_ui.replace('<select id="fMode">', '<select id="fMode" disabled>')
    options_ui = options_ui.replace(
        '<input type="checkbox" id="fReveal" aria-label="Click to reveal soft content" />',
        '<input type="checkbox" id="fReveal" aria-label="Click to reveal soft content" disabled />',
    )
    options_html.write_text(options_ui, encoding="utf-8", newline="\n")

    options_js = target_ext / "options.js"
    options_code = options_js.read_text(encoding="utf-8")
    options_code = replace_exactly_once(
        options_code,
        '''  const openDashboard = document.getElementById("openDashboard");
  if (openDashboard) {
    openDashboard.addEventListener("click", () => {
      chrome.tabs.create({ url: chrome.runtime.getURL("dashboard.html") });
    });
  }

''',
        "",
        "options dashboard handler",
    )
    warm_start = options_code.find("async function warmEngine() {")
    warm_end = options_code.find("\n// ------------------------------------------------------------ rule status", warm_start)
    if warm_start < 0 or warm_end < 0:
        raise RuntimeError("Could not locate options model warm-up helper.")
    options_code = options_code[:warm_start] + '''async function warmEngine() {
  return showEngine();
}
''' + options_code[warm_end:]
    options_js.write_text(options_code, encoding="utf-8", newline="\n")

    # Replace model-only classifier functions with deterministic unavailable
    # responses. This removes page-image and data-URL fetches from the ZIP.
    background_js = target_ext / "background.js"
    background_code = background_js.read_text(encoding="utf-8")
    classify_start = background_code.find("async function classifyUrl(")
    remember_start = background_code.find("// A video is one URL", classify_start)
    if classify_start < 0 or remember_start < 0:
        raise RuntimeError("Could not locate background classifier section.")
    model_free_classifiers = '''async function classifyUrl(_url, kind = "image") {
  const settings = await getSettings();
  if (!settings.enabled || !settings.blockAdult) return { verdict: "safe", skipped: true };
  const unavailable = modelFreeResult();
  await noteClassify(kind, unavailable, null);
  return unavailable;
}

async function classifyDataUrl(_dataUrl, kind = "image") {
  const settings = await getSettings();
  if (!settings.enabled || !settings.blockAdult) return { verdict: "safe", skipped: true };
  const unavailable = modelFreeResult();
  await noteClassify(kind, unavailable, null);
  return unavailable;
}

'''
    background_code = background_code[:classify_start] + model_free_classifiers + background_code[remember_start:]

    # No offscreen document is shipped or used in this profile.
    offscreen_start = background_code.find("async function ensureOffscreen() {")
    engine_status_start = background_code.find("async function engineStatus() {", offscreen_start)
    if offscreen_start < 0 or engine_status_start < 0:
        raise RuntimeError("Could not locate offscreen engine helpers.")
    model_free_engine = '''async function warmUp() {
  return modelFreeResult();
}

'''
    background_code = background_code[:offscreen_start] + model_free_engine + background_code[engine_status_start:]
    engine_status_start = background_code.find("async function engineStatus() {")
    classify_section_start = background_code.find("// ---------------------------------------------------------------- classify", engine_status_start)
    if engine_status_start < 0 or classify_section_start < 0:
        raise RuntimeError("Could not locate engine status section.")
    background_code = background_code[:engine_status_start] + '''async function engineStatus() {
  await loadMemory();
  return modelFreeStatus({ remembered: memory.size });
}

''' + background_code[classify_section_start:]
    background_code = background_code.replace('const OFFSCREEN_FILE = "offscreen.html";\n', "")
    background_code = background_code.replace("let creating = null;\n", "")
    background_js.write_text(background_code, encoding="utf-8", newline="\n")

    # Prune model/dashboard-only modules unreachable from this profile's entry points.
    model_free_exclusions = (
        "dashboard.html", "dashboard.js",
        "ai_config_notsosafety_experimental.js", "ai_config_owen_xs.js",
        "candidate_adapter_experimental.js", "engine_owen_xs.js",
        "model_capabilities.js", "model_consensus.js", "ai_orchestrator.js",
        "temporal_moderation.js", "context_intelligence.js",
    )
    for rel in model_free_exclusions:
        candidate = target_ext / rel
        if candidate.exists():
            candidate.unlink()

    for notice_rel in (OISD_NOTICE, LEGACY_BLOCKLIST_NOTICE):
        notice_path = target_ext / notice_rel
        if notice_path.exists():
            notice_path.unlink()

    # Store package-relative provenance without upstream download URLs.
    package_sources = []
    for item in provenance["sources"]:
        package_sources.append({
            "key": item["key"],
            "title": item["title"],
            "commit": item["commit"],
            "snapshot_sha256": item["sha256"],
            "acquired_utc": item.get("acquired_utc"),
            "kind": item.get("kind"),
            "parsed_domain_count": item.get("parsed_domain_count"),
        })
    package_provenance = {
        "schema_version": 1,
        "component": "domain-blocklist",
        "rules_file": "rules/adult.json",
        "rules_sha256": provenance["rules_sha256"],
        "rules_file_size_bytes": provenance["rules_file_size_bytes"],
        "final_rule_count": provenance["final_rule_count"],
        "meta_file": "blocklist-meta.json",
        "deterministic": provenance.get("deterministic") is True,
        "live_download_during_package_build": False,
        "sources": package_sources,
        "third_party_domain_feeds_included": False,
        "notice": (
            "Project-maintained curated input only; no imported third-party adult-domain feeds are included. "
            "Entry-level historical origin remains owner-reported and not independently audited."
        ),
    }
    package_meta = dict(meta)
    package_meta["provenance"] = "blocklist-provenance.json"
    with (target_ext / "blocklist-meta.json").open("w", encoding="utf-8", newline="\n") as fh:
        json.dump(package_meta, fh, indent=2)
        fh.write("\n")
    with (target_ext / "blocklist-provenance.json").open("w", encoding="utf-8", newline="\n") as fh:
        json.dump(package_provenance, fh, indent=2)
        fh.write("\n")

    # Re-label the profile truthfully: no model, no AI image/video detection.
    manifest_path = target_ext / "manifest.json"
    manifest = read_json(manifest_path)
    manifest["name"] = "PornGuard - Site Blocking Beta (No AI)"
    manifest["description"] = (
        "Blocks a curated site list and URL keywords. No AI image or video detection."
    )
    with manifest_path.open("w", encoding="utf-8", newline="\n") as fh:
        json.dump(manifest, fh, indent=2)
        fh.write("\n")
    with (target_ext / "THIRD_PARTY_NOTICES.md").open("w", encoding="utf-8", newline="\n") as fh:
        fh.write(NOTICES)

    build.write_distribution_status(target_ext, PROFILE)

    source_commit = os.environ.get("PORNGUARD_SOURCE_COMMIT") or build._git_value(["rev-parse", "HEAD"], "unknown")
    modifications = f"""# Modification and build notice — {PROFILE}

Date: 24 December 2026
Source commit: {source_commit}

This model-free, curated-only package is an engineering review candidate.
It is not the model-backed PornGuard AI product and does not provide AI
image or video classification. Public distribution remains unauthorized.

Profile-specific transformations performed by this build:
- manifest name, description, Content Security Policy and permissions are
  configured for site and URL-keyword protection; the offscreen permission
  and model inference runtime are not included;
- model configuration is set to no provider; model status, model provenance,
  model-upload controls, model loader, model manifest and demo files are
  removed from the staged package;
- adult-domain rules are compiled only from the project-maintained
  extension/blocklist.txt input; this build does not read or merge OISD or
  StevenBlack feed snapshots;
- the OISD and StevenBlack feed licence files and the NotSoSafety model
  licence directory are excluded from this candidate package only;
- blocklist metadata and provenance are generated for the project-curated
  input, with the original input and compiled output hashes recorded;
- extension icons are replaced only in the staged package by procedural
  geometric PNGs generated by tools/generate_candidate_icons.py;
- candidate-specific CANDIDATE_ASSET_PROVENANCE.json, THIRD_PARTY_NOTICES.md,
  PRIVACY_NOTICE.md, MODIFICATIONS.md and DISTRIBUTION_STATUS.json are included;
- the content script starts with media scanning permanently unavailable for
  this profile, including when old model settings remain in browser storage.

The historic, entry-by-entry origin of the project-maintained curated list
has not been independently audited. This notice does not establish ownership
or legal clearance for that list. The build transformations do not change
the source repository or the existing model-backed candidate. The exact
package file inventory, hashes and corresponding-source archive are recorded
in the generated package manifest. This is technical evidence, not a legal
opinion on AGPL compliance or the sufficiency of any notice.
"""
    (target_ext / "MODIFICATIONS.md").write_text(modifications, encoding="utf-8", newline="\n")

    asset_record = {
        "schema_version": 1,
        "status": "generated_for_this_candidate; owner_and_reviewer_confirmation_pending",
        "generator": "tools/generate_candidate_icons.py",
        "source_commit": source_commit,
        "method": "new geometric shapes rasterized using Python standard library; no external images, fonts, templates, or third-party logos loaded",
        "assets": generated_icons,
        "replaced_source_assets": [
            "extension/icons/icon16.png", "extension/icons/icon32.png",
            "extension/icons/icon48.png", "extension/icons/icon128.png"
        ],
        "not_packaged": [
            "assets/icon512.png", "assets/icon-crops.png",
            "assets/icon-preview.png", "assets/logo.png"
        ],
        "note": "Generated icon set applies only to this candidate package. It does not establish provenance of historical assets in the source repository or store-listing artwork."
    }
    (target_ext / "CANDIDATE_ASSET_PROVENANCE.json").write_text(
        json.dumps(asset_record, indent=2) + "\n", encoding="utf-8"
    )

    # Fail closed on required files and model/runtime exclusions.
    required = set(build.required_files("public"))
    required.discard(OISD_NOTICE)
    required.discard(LEGACY_BLOCKLIST_NOTICE)
    required.discard("dashboard.html")
    required.discard("dashboard.js")
    required = {p for p in required if not p.startswith(MODEL_NOTICES_DIR + "/")}
    required.discard(MODEL_PROVENANCE)
    required.add("blocklist-provenance.json")
    required.add("MODIFICATIONS.md")
    required.add("CANDIDATE_ASSET_PROVENANCE.json")
    required.add("PRIVACY_NOTICE.md")
    missing = [rel for rel in sorted(required) if not (target_ext / rel).is_file()]
    if missing:
        raise RuntimeError("Candidate is missing required files: " + ", ".join(missing))

    forbidden = build.find_forbidden_model_assets(str(target_ext))
    if forbidden:
        raise RuntimeError("Model/runtime assets are present: " + ", ".join(forbidden))
    import_errors = build.static_import_check(str(target_ext))
    if import_errors:
        raise RuntimeError("Static imports failed: " + "; ".join(import_errors))

    for notice_rel in (OISD_NOTICE, LEGACY_BLOCKLIST_NOTICE):
        if (target_ext / notice_rel).exists():
            raise RuntimeError(f"Excluded-source licence file remains in the candidate: {notice_rel}")

    forbidden_profile_files = (
        "dashboard.html", "dashboard.js",
        "ai_config_notsosafety_experimental.js", "ai_config_owen_xs.js",
        "candidate_adapter_experimental.js", "engine_owen_xs.js",
        "model_capabilities.js", "model_consensus.js", "ai_orchestrator.js",
        "temporal_moderation.js", "context_intelligence.js",
    )
    leftovers = [rel for rel in forbidden_profile_files if (target_ext / rel).exists()]
    if leftovers:
        raise RuntimeError("Model/dashboard-only files remain: " + ", ".join(leftovers))
    if "fetch(url" in background_code or "fetch(dataUrl" in background_code:
        raise RuntimeError("Model-free background still fetches page images or data URLs.")
    staged_content = (target_ext / "content.js").read_text(encoding="utf-8")
    if "let aiUnavailable = true;" not in staged_content:
        raise RuntimeError("No-AI candidate must disable media scanning at content-script startup.")
    if "aiUnavailable = false;" in staged_content:
        raise RuntimeError("Stale model settings must not re-enable media scanning.")
    if "if (settings.blockAdult && !aiUnavailable)" not in staged_content:
        raise RuntimeError("No-AI candidate media-scan gate has changed; review before packaging.")
    if "dashboard.html" in popup_code or "dashboard.html" in options_code:
        raise RuntimeError("Model-free UI still links to the removed dashboard.")
    if 'id="dashboard"' in popup_text or 'id="openDashboard"' in options_ui:
        raise RuntimeError("Model-free HTML still exposes the removed dashboard controls.")
    if ((target_ext / MODEL_NOTICES_DIR).exists() or (target_ext / MODEL_PROVENANCE).exists()
            or (target_ext / "MODEL_DISTRIBUTION_STATUS.json").exists()):
        raise RuntimeError("Model-only provenance/status remains in the model-free candidate.")
    for rel in ("local_model_loader.js", "notsosafety_manifest.js", "demo.html", "demo.js", "demo.css"):
        if (target_ext / rel).exists():
            raise RuntimeError(f"Model-only helper/demo file remains: {rel}")
    options_text = (target_ext / "options.html").read_text(encoding="utf-8")
    options_js_text = (target_ext / "options.js").read_text(encoding="utf-8")
    if "AI model (experimental)" in options_text or "verifyAndStore" in options_js_text:
        raise RuntimeError("Model-upload UI or handler remains in model-free candidate.")
    if "indexedDB" in options_js_text:
        raise RuntimeError("Model-free options page still references IndexedDB.")
    if not (target_ext / "MODIFICATIONS.md").is_file():
        raise RuntimeError("Candidate modification notice is missing.")
    asset_record = read_json(target_ext / "CANDIDATE_ASSET_PROVENANCE.json")
    if asset_record.get("generator") != "tools/generate_candidate_icons.py":
        raise RuntimeError("Candidate icon provenance record is invalid.")
    if len(asset_record.get("assets", [])) != 4:
        raise RuntimeError("Expected four generated icon assets.")
    for item in asset_record["assets"]:
        icon_path = target_ext / item["path"]
        if not icon_path.is_file() or sha256_file(icon_path) != item["sha256"]:
            raise RuntimeError(f"Generated icon hash mismatch: {item['path']}")

    notices = (target_ext / "THIRD_PARTY_NOTICES.md").read_text(encoding="utf-8").lower()
    if "oisd" in notices or "stevenblack" in notices:
        raise RuntimeError("Excluded-source reference remains in package notices.")
    meta_out = read_json(target_ext / "blocklist-meta.json")
    prov_out = read_json(target_ext / "blocklist-provenance.json")
    if meta_out.get("sources") != ["PornGuard AI curated list"]:
        raise RuntimeError("Packaged metadata does not identify the curated source.")
    if len(prov_out.get("sources", [])) != 1 or prov_out["sources"][0].get("key") != "project-curated":
        raise RuntimeError("Packaged provenance is not project-curated-only.")
    metadata_text = (json.dumps(meta_out) + json.dumps(prov_out)).lower()
    if "oisd" in metadata_text or "stevenblack" in metadata_text:
        raise RuntimeError("Excluded-source reference remains in package metadata.")

    return target_ext, target_root


def build_zip() -> Path:
    extension_dir, _ = prepare_candidate()
    manifest = read_json(extension_dir / "manifest.json")
    version = str(manifest.get("version", "unknown"))
    output = Path(build.DIST) / f"pornguard-ai-{version}-public-beta-curated-only.zip"
    count = build.write_extension_zip(str(extension_dir), str(output))
    digest = sha256_file(output)
    with Path(str(output) + ".sha256").open("w", encoding="utf-8", newline="\n") as fh:
        fh.write(f"{digest}  {output.name}\n")
    build.write_build_manifest(PROFILE, str(output), count, [], str(extension_dir))

    # Re-open the exact ZIP and validate the packaged, not just staged, contents.
    with zipfile.ZipFile(output) as zf:
        names = set(zf.namelist())
        required = ("manifest.json", "rules/adult.json", "blocklist-meta.json",
                    "blocklist-provenance.json", "THIRD_PARTY_NOTICES.md",
                    "MODIFICATIONS.md", "PRIVACY_NOTICE.md",
                    "CANDIDATE_ASSET_PROVENANCE.json",
                    "LICENSE", "DISTRIBUTION_STATUS.json",
                    "blocklist.txt", PSL_NOTICE)
        missing = [name for name in required if name not in names]
        if missing:
            raise RuntimeError("ZIP missing required files: " + ", ".join(missing))
        forbidden_paths = [name for name in names if
                           name in {OISD_NOTICE, LEGACY_BLOCKLIST_NOTICE, "MODEL_DISTRIBUTION_STATUS.json"} or name.startswith(MODEL_NOTICES_DIR + "/")
                           or name.startswith("models/") or name.startswith("vendor/ort/")]
        if forbidden_paths:
            raise RuntimeError("ZIP contains excluded components: " + ", ".join(forbidden_paths))
        package_status = json.loads(zf.read("DISTRIBUTION_STATUS.json").decode("utf-8"))
        if package_status.get("public_distribution_authorized") is not False:
            raise RuntimeError("Candidate authorization flag must remain false.")
        if "MODEL_DISTRIBUTION_STATUS.json" in names:
            raise RuntimeError("Model distribution status must not be packaged in this no-AI candidate.")
        package_notices = zf.read("THIRD_PARTY_NOTICES.md").decode("utf-8").lower()
        if "oisd" in package_notices or "stevenblack" in package_notices:
            raise RuntimeError("ZIP notices contain an excluded-source reference.")
    # Create the corresponding source archive as a private CI build artifact.
    # It is not published or uploaded by this workflow.
    source_commit = os.environ.get("PORNGUARD_SOURCE_COMMIT") or build._git_value(
        ["rev-parse", "HEAD"], "unknown"
    )
    source_archive = Path(build.DIST) / (
        f"pornguard-ai-{version}-public-beta-curated-only-corresponding-source.zip"
    )
    archive_paths = [
        "LICENSE",
        "build.py",
        "extension",
        "tools/build_curated_only_public.py",
        "tools/generate_candidate_icons.py",
        "tools/make_big_list.py",
        "tools/curated_blocklist_provenance.json",
        "extension/PRIVACY_NOTICE_CURATED_ONLY.md",
    ]
    subprocess.run(
        ["git", "-C", str(ROOT), "archive", "--format=zip",
         f"--output={source_archive}", "HEAD", *archive_paths],
        check=True,
    )
    source_archive_sha = sha256_file(source_archive)

    package_files = []
    with zipfile.ZipFile(output) as package_zip:
        for info in sorted(package_zip.infolist(), key=lambda item: item.filename):
            if info.is_dir():
                continue
            data = package_zip.read(info.filename)
            packaged_sha = hashlib.sha256(data).hexdigest()
            source_path = "extension/" + info.filename
            if info.filename == "LICENSE":
                source_path = "extension/LICENSE"
            elif info.filename == "PRIVACY_NOTICE.md":
                source_path = "extension/PRIVACY_NOTICE_CURATED_ONLY.md"
            source_file = ROOT / source_path
            source_sha = sha256_file(source_file) if source_file.is_file() else None
            package_files.append({
                "path": info.filename,
                "size_bytes": len(data),
                "sha256": packaged_sha,
                "source_path": source_path if source_file.is_file() else None,
                "source_sha256": source_sha,
                "byte_identical_to_source": source_sha == packaged_sha if source_sha else False,
                "transformer": (
                    None if source_sha == packaged_sha else
                    "tools/build_curated_only_public.py / build.py; see MODIFICATIONS.md"
                ),
            })

    package_manifest = {
        "schema_version": 1,
        "status": "INSPECTION_EVIDENCE_ONLY_NOT_RELEASE_AUTHORIZATION",
        "source_commit": source_commit,
        "package_name": output.name,
        "package_sha256": digest,
        "package_bytes": output.stat().st_size,
        "package_member_count": count,
        "corresponding_source_archive": source_archive.name,
        "corresponding_source_archive_sha256": source_archive_sha,
        "corresponding_source_archive_bytes": source_archive.stat().st_size,
        "included_source_paths": archive_paths,
        "package_files": package_files,
        "limitations": [
            "This maps exact package members to source bytes or a documented build transformation.",
            "It does not establish legal ownership, rights-holder authority, or legal sufficiency of notices.",
            "The curated list's entry-level historical origin remains owner-reported and unaudited.",
            "The AI model and imported third-party adult-domain feeds are excluded from this candidate.",
        ],
    }
    manifest_path = Path(build.DIST) / (
        f"pornguard-ai-{version}-public-beta-curated-only-package-manifest.json"
    )
    manifest_path.write_text(json.dumps(package_manifest, indent=2) + "\n", encoding="utf-8")

    source_note = Path(build.DIST) / (
        f"pornguard-ai-{version}-public-beta-curated-only-source-readme.txt"
    )
    source_note.write_text(
        "Corresponding source for the curated-only review candidate.\n"
        f"Source commit: {source_commit}\n"
        f"Package SHA-256: {digest}\n"
        f"Source archive SHA-256: {source_archive_sha}\n"
        "Inspection/reproduction only. No distribution is authorized.\n",
        encoding="utf-8",
    )

    print(f"REVIEW CANDIDATE ONLY: {output}")
    print(f"files={count} bytes={output.stat().st_size} sha256={digest}")
    print("public_distribution_authorized=false")
    return output


if __name__ == "__main__":
    build_zip()
