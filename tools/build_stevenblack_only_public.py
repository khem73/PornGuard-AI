#!/usr/bin/env python3
"""Build a model-free PornGuard review package with one pinned blocklist source.

This is an isolated alternative build. It never edits extension/ or replaces the
existing combined public/model-backed candidates. It is a review candidate only:
the generated DISTRIBUTION_STATUS.json keeps public_distribution_authorized=false.

Run from the repository root:
    python tools/build_stevenblack_only_public.py
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import build  # noqa: E402
from tools.generate_candidate_icons import generate_icons  # noqa: E402

PROFILE = "public-stevenblack-only"
ALT = ROOT / "tools" / "alt_build_stevenblack_only"
SOURCE_CONFIG = ROOT / "tools" / "blocklist_sources_stevenblack_only.json"
BLOCKLIST_NOTICE = "third_party_licenses/StevenBlack-hosts-license.txt"
PSL_NOTICE = "third_party_licenses/public_suffix_list-LICENSE.txt"
OISD_NOTICE = "third_party_licenses/oisd-LICENSE.txt"
MODEL_NOTICES_DIR = "third_party_licenses/notsosafety"
MODEL_PROVENANCE = "model_provenance.json"

NOTICES = """# Third-party notices — PornGuard AI model-free single-source candidate

This package contains no AI model weights and no ONNX Runtime inference files.
AI image and video classification are unavailable in this build profile.

## Public Suffix List

The domain normalizer uses a pinned Public Suffix List snapshot under MPL-2.0.
Its revision and snapshot hash are recorded in blocklist-provenance.json.
The licence text is supplied as third_party_licenses/public_suffix_list-LICENSE.txt.

## Aggregated domain-list data

The packaged rules are derived from the pinned StevenBlack/hosts category-only
variant (repository revision 8f043bbc6051809afd4507ccf145aa1e04a56695). The
aggregator's root source code is MIT-licensed; the six category inputs have
their own licence declarations and attributions, which are listed separately
below. The root MIT licence is not represented as a blanket licence for every
input.

| Upstream source | Declared licence in pinned metadata | Source project |
|---|---|---|
| BigDargon / hostsVN-derived input | MIT | https://github.com/bigdargon/hostsVN/ |
| brijrajparmar27 input | CC BY 4.0 | https://github.com/brijrajparmar27/host-sources |
| Clefspeare13 input | MIT | https://github.com/Clefspeare13/pornhosts |
| Sinfonietta input A | MIT | https://github.com/Sinfonietta/hostfiles |
| Sinfonietta input B | MIT | https://github.com/Sinfonietta/hostfiles |
| Tiuxo input | CC BY 4.0 | https://github.com/tiuxo/hosts |

The CC BY 4.0 inputs are attributed to their upstream project labels above.
The canonical licence is https://creativecommons.org/licenses/by/4.0/ .
The MIT-declared inputs retain the upstream source attribution and are covered
by their applicable MIT notices; the aggregator MIT text is included as
third_party_licenses/StevenBlack-hosts-license.txt.

Changes made by this build: the pinned snapshot is parsed and normalized,
duplicate entries are removed, 150 curator-excluded entries are omitted, and
the resulting records are converted to declarativeNetRequest rules. The local
input snapshot and generated output hashes are recorded in
blocklist-provenance.json.

The upstream licence fields are publisher-declared metadata. This inventory
does not independently prove that each upstream publisher controls all
contributed records or that each declared licence covers every underlying
entry. Qualified rights review remains required. This package does not imply
endorsement by any upstream maintainer.

## Project licence

PornGuard AI source code is licensed under GNU AGPL-3.0. See LICENSE.

This is a review candidate, not release authorization. It does not include AI
image or video classification and is not complete protection.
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


def load_verified_alternative() -> tuple[Path, dict, dict]:
    rules = ALT / "adult.json"
    meta_path = ALT / "blocklist-meta.json"
    provenance_path = ALT / "blocklist_provenance.json"
    config = read_json(SOURCE_CONFIG)
    provenance = read_json(provenance_path)
    meta = read_json(meta_path)

    source_config = config.get("stevenblack")
    sources = provenance.get("sources")
    if not isinstance(source_config, dict):
        raise ValueError("Pinned single-source configuration is missing.")
    if not isinstance(sources, list) or len(sources) != 1:
        raise ValueError("Alternative provenance must have exactly one source.")
    source = sources[0]
    if source.get("key") != "stevenblack":
        raise ValueError("Alternative provenance does not identify the pinned source.")
    if source.get("commit") != source_config.get("commit"):
        raise ValueError("Alternative source commit differs from the pinned configuration.")
    if source.get("sha256") != source_config.get("sha256"):
        raise ValueError("Alternative source snapshot hash differs from the pinned configuration.")
    if not rules.is_file():
        raise FileNotFoundError(rules)

    expected_sha = provenance.get("rules_sha256")
    expected_size = provenance.get("rules_file_size_bytes")
    if not isinstance(expected_sha, str) or sha256_file(rules).lower() != expected_sha.lower():
        raise ValueError("Alternative rules SHA-256 does not match its provenance.")
    if not isinstance(expected_size, int) or rules.stat().st_size != expected_size:
        raise ValueError("Alternative rules size does not match its provenance.")
    if meta.get("sources") != ["StevenBlack/hosts porn-only"]:
        raise ValueError("Alternative metadata source list is not exact.")
    if meta.get("count") != provenance.get("final_rule_count"):
        raise ValueError("Alternative metadata count differs from provenance.")
    if not isinstance(meta.get("rules"), int) or meta["rules"] <= 0:
        raise ValueError("Alternative metadata rule count is invalid.")

    return rules, meta, provenance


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

    # Replace the historical, unverified extension icon PNGs with a fresh
    # geometric set generated from this repository's own script. The source
    # assets remain untouched; only this candidate staging directory changes.
    generated_icons = generate_icons(target_ext / "icons")

    rules_source, meta, provenance = load_verified_alternative()

    # Replace only the staged combined rule file; the source tree remains intact.
    rules_target = target_ext / "rules" / "adult.json"
    rules_target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(rules_source, rules_target)

    # Remove model-only provenance and notices: this profile ships no model.
    for rel in (MODEL_PROVENANCE,):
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
    heading_token = "<h2>AI model (experimental)</h2>"
    heading_start = html_text.find(heading_token)
    if heading_start < 0:
        raise RuntimeError("Could not locate the model-upload heading in options.html.")
    section_start = html_text.rfind("<section", 0, heading_start)
    section_end = html_text.find("</section>", heading_start)
    if section_start < 0 or section_end < 0:
        raise RuntimeError("Could not locate the model-upload section boundaries.")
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
    if model_code_start < 0:
        raise RuntimeError("Could not locate the model-upload handlers in options.js.")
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

    oisd_notice = target_ext / OISD_NOTICE
    if oisd_notice.exists():
        oisd_notice.unlink()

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
        "notice": (
            "Single-source review profile. The upstream repository aggregates "
            "data; additional upstream attribution and licence review remains open."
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
    manifest["name"] = "PornGuard AI - Model-Free Single-Source Beta"
    manifest["description"] = (
        "Blocks a pinned site list and URL keywords. AI image and video detection are not included."
    )
    with manifest_path.open("w", encoding="utf-8", newline="\n") as fh:
        json.dump(manifest, fh, indent=2)
        fh.write("\n")
    with (target_ext / "THIRD_PARTY_NOTICES.md").open("w", encoding="utf-8", newline="\n") as fh:
        fh.write(NOTICES)

    build.write_distribution_status(target_ext, PROFILE)

    source_commit = build._git_value(["rev-parse", "HEAD"], "unknown")
    modifications = f"""# Modification and build notice — {PROFILE}

Date: 22 December 2026
Source commit: {source_commit}

This is a model-free, single-source review candidate. The packaged extension
is generated from the corresponding repository source at the commit above.

Profile-specific changes made by the build:
- manifest name, description, Content Security Policy and permissions are set
  for a site/keyword-only build; no offscreen AI permission is requested;
- model configuration is set to no provider; model-upload UI, model loader,
  model manifest and demo files are removed from the staged package;
- the compiled rule file is replaced with the pinned single-source alternative
  output and accompanied by package-relative provenance;
- the unused ONNX/model-only notices, model provenance and OISD notice are
  excluded from this profile;
- extension icons are replaced in the staged package by geometric PNGs
  generated by tools/generate_candidate_icons.py;
- distribution status is explicitly marked review-candidate-only.

These are project build transformations and data transformations. This notice
is not a legal opinion on whether any particular third-party modification
notice is required. The exact third-party attributions are in
THIRD_PARTY_NOTICES.md. Public distribution remains unauthorized.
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
    required.discard("dashboard.html")
    required.discard("dashboard.js")
    required = {p for p in required if not p.startswith(MODEL_NOTICES_DIR + "/")}
    required.discard(MODEL_PROVENANCE)
    required.add("blocklist-provenance.json")
    required.add("MODIFICATIONS.md")
    required.add("CANDIDATE_ASSET_PROVENANCE.json")
    missing = [rel for rel in sorted(required) if not (target_ext / rel).is_file()]
    if missing:
        raise RuntimeError("Candidate is missing required files: " + ", ".join(missing))

    forbidden = build.find_forbidden_model_assets(str(target_ext))
    if forbidden:
        raise RuntimeError("Model/runtime assets are present: " + ", ".join(forbidden))
    import_errors = build.static_import_check(str(target_ext))
    if import_errors:
        raise RuntimeError("Static imports failed: " + "; ".join(import_errors))

    if (target_ext / OISD_NOTICE).exists():
        raise RuntimeError("Excluded-source licence file remains in the candidate.")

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
    if "dashboard.html" in popup_code or "dashboard.html" in options_code:
        raise RuntimeError("Model-free UI still links to the removed dashboard.")
    if 'id="dashboard"' in popup_text or 'id="openDashboard"' in options_ui:
        raise RuntimeError("Model-free HTML still exposes the removed dashboard controls.")
    if (target_ext / MODEL_NOTICES_DIR).exists() or (target_ext / MODEL_PROVENANCE).exists():
        raise RuntimeError("Model-only provenance remains in the model-free candidate.")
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
    if "oisd" in notices:
        raise RuntimeError("Excluded-source reference remains in package notices.")
    meta_out = read_json(target_ext / "blocklist-meta.json")
    prov_out = read_json(target_ext / "blocklist-provenance.json")
    if meta_out.get("sources") != ["StevenBlack/hosts porn-only"]:
        raise RuntimeError("Packaged metadata does not identify the single source.")
    if len(prov_out.get("sources", [])) != 1 or prov_out["sources"][0].get("key") != "stevenblack":
        raise RuntimeError("Packaged provenance is not single-source.")
    if "oisd" in json.dumps(meta_out).lower() or "oisd" in json.dumps(prov_out).lower():
        raise RuntimeError("Excluded-source reference remains in package metadata.")

    return target_ext, target_root


def build_zip() -> Path:
    extension_dir, _ = prepare_candidate()
    manifest = read_json(extension_dir / "manifest.json")
    version = str(manifest.get("version", "unknown"))
    output = Path(build.DIST) / f"pornguard-ai-{version}-public-beta-single-source.zip"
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
                    "MODIFICATIONS.md", "CANDIDATE_ASSET_PROVENANCE.json",
                    "LICENSE", "DISTRIBUTION_STATUS.json",
                    PSL_NOTICE, BLOCKLIST_NOTICE)
        missing = [name for name in required if name not in names]
        if missing:
            raise RuntimeError("ZIP missing required files: " + ", ".join(missing))
        forbidden_paths = [name for name in names if
                           name == OISD_NOTICE or name.startswith(MODEL_NOTICES_DIR + "/")
                           or name.startswith("models/") or name.startswith("vendor/ort/")]
        if forbidden_paths:
            raise RuntimeError("ZIP contains excluded components: " + ", ".join(forbidden_paths))
        package_status = json.loads(zf.read("DISTRIBUTION_STATUS.json").decode("utf-8"))
        if package_status.get("public_distribution_authorized") is not False:
            raise RuntimeError("Candidate authorization flag must remain false.")
        package_notices = zf.read("THIRD_PARTY_NOTICES.md").decode("utf-8").lower()
        if "oisd" in package_notices:
            raise RuntimeError("ZIP notices contain an excluded-source reference.")
    print(f"REVIEW CANDIDATE ONLY: {output}")
    print(f"files={count} bytes={output.stat().st_size} sha256={digest}")
    print("public_distribution_authorized=false")
    return output


if __name__ == "__main__":
    build_zip()
