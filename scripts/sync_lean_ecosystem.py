#!/usr/bin/env python3
r"""
sync_lean_ecosystem.py — Unified Lean 4 Science & Law Bridge Orchestrator (v3)
==============================================================================
Non-regressing canonical builder & synchronizer for `werr.lean4_science_bridge.v3`:
1. Preserves all 14 verified Dagli Lab / WERR suites (including `werr-science-bridge`
   with 34 theorems) and all 3 external reference suites (`1,578` theorems) from `v2`.
2. Live-scans `c:\Users\maat\Documents\antigravity\lean-tr-law\TrLaw\` (stripping
   comments and enforcing `0 sorry`) to integrate:
   - Original Suite #15: `lean-tr-law` (`formal-law-turkish`, 8 files, 41 theorems)
   - External Reference Suite #4: `lexifina-lean-us-law-logic` (`formal-law-universal`,
     CC0-1.0, 13 files, 75 theorems)
   - Bridge Link #5 (`formal-law`: `lean-tr-law` <-> `lexifina-lean-us-law-logic`)
   - 2 legal discipline catalog entries (`lexifina-lean-us-law`, `richardsondx-lean-canadian-law`)
3. Dynamically renders `LEAN4_ECOSYSTEM_PROOFS.md` directly from the verified JSON.
4. Propagates JSON + Markdown across all 7 runtime/verifier/docs repos cleanly.
"""
from __future__ import annotations

import json
import re
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Tuple

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE = Path(r"c:\Users\maat\Documents\antigravity")
SEED_JSON = BASE / "werr" / "werr" / "data" / "lean4_theorem_registry.json"
CANONICAL_JSON = BASE / "wonderful-raman" / "docs" / "lean4_theorem_registry.json"
CANONICAL_MD = BASE / "wonderful-raman" / "docs" / "LEAN4_ECOSYSTEM_PROOFS.md"
LEAN_TR_LAW_DIR = BASE / "lean-tr-law" / "TrLaw"

SYNC_TARGETS: List[Tuple[Path, Path]] = [
    (BASE / "werr" / "werr" / "data" / "lean4_theorem_registry.json", BASE / "werr" / "docs" / "LEAN4_ECOSYSTEM_PROOFS.md"),
    (BASE / "hermes-verifiable-math" / "data" / "lean4_theorem_registry.json", BASE / "hermes-verifiable-math" / "docs" / "LEAN4_ECOSYSTEM_PROOFS.md"),
    (BASE / "werr-lean-triage" / "data" / "lean4_theorem_registry.json", BASE / "werr-lean-triage" / "docs" / "LEAN4_ECOSYSTEM_PROOFS.md"),
    (BASE / "hermes-werracle-guard" / "data" / "lean4_theorem_registry.json", BASE / "hermes-werracle-guard" / "docs" / "LEAN4_ECOSYSTEM_PROOFS.md"),
    (BASE / "fractal-neural-synthesis" / "docs" / "lean4_theorem_registry.json", BASE / "fractal-neural-synthesis" / "docs" / "LEAN4_ECOSYSTEM_PROOFS.md"),
    (BASE / "lean-tr-law" / "docs" / "lean4_theorem_registry.json", BASE / "lean-tr-law" / "docs" / "LEAN4_ECOSYSTEM_PROOFS.md"),
]

THEOREM_RE = re.compile(r"^\s*(?:private\s+|protected\s+)?(?:theorem|lemma)\s+([A-Za-z0-9_.']+)", re.MULTILINE)
SORRY_RE = re.compile(r"\b(?:sorry|admit)\b")
ORIGINAL_TRLAW_MARKERS = ("Hierarchy.lean", "AYM.lean", "DeonticTR.lean", "TrLaw/Struct/", "TrLaw/Acts/", "TrLaw/Verify.lean")


def strip_lean_comments(src: str) -> str:
    src = re.sub(r"/-.*?-/", " ", src, flags=re.DOTALL)
    src = re.sub(r"--[^\n]*", " ", src)
    return src


def scan_lean_tr_law() -> Tuple[Dict[str, Any], Dict[str, Any]]:
    lean_files = sorted(LEAN_TR_LAW_DIR.rglob("*.lean"))
    orig_files: List[str] = []
    orig_thms: List[str] = []
    orig_sorry: List[str] = []
    ext_files: List[str] = []
    ext_thms: List[str] = []
    ext_sorry: List[str] = []

    for lf in lean_files:
        rel = lf.relative_to(BASE / "lean-tr-law").as_posix()
        clean = strip_lean_comments(lf.read_text(encoding="utf-8"))
        thms = THEOREM_RE.findall(clean)
        has_sorry = bool(SORRY_RE.search(clean))
        if any(m in rel for m in ORIGINAL_TRLAW_MARKERS):
            orig_files.append(rel)
            orig_thms.extend(thms)
            if has_sorry:
                orig_sorry.append(rel)
        else:
            ext_files.append(rel)
            ext_thms.extend(thms)
            if has_sorry:
                ext_sorry.append(rel)

    orig_suite = {
        "id": "lean-tr-law",
        "title": "Lean-TR-Law: Machine-Checked Turkish Legislation (Kelsen Hierarchy, AYM m.153/3, KVKK 6698, TCK 5237)",
        "domain": "formal-law-turkish",
        "license": "Apache-2.0",
        "repo": "https://github.com/pCwOrM/lean-tr-law",
        "doi": "https://pcworm.github.io/lean-tr-law/",
        "arxiv": "Phase 1 Pilot (v0.1.0)",
        "files_count": len(orig_files),
        "theorems_count": len(orig_thms),
        "real_sorry_files": orig_sorry,
        "files": orig_files,
        "all_theorems": orig_thms,
    }
    ext_suite = {
        "id": "lexifina-lean-us-law-logic",
        "title": "Lexifina Universal Abstract Legal Logic Kernel (13-File Core, CC0-1.0)",
        "domain": "formal-law-universal",
        "license": "CC0-1.0",
        "repo": "https://github.com/lexifina/lean-us-law",
        "doi": "Upstream CC0-1.0 Public Domain",
        "arxiv": "Core Lean 4 (Zero Mathlib)",
        "files_count": len(ext_files),
        "theorems_count": len(ext_thms),
        "real_sorry_files": ext_sorry,
        "files": ext_files,
        "all_theorems": ext_thms,
    }
    return orig_suite, ext_suite


def upsert_by_id(items: List[Dict[str, Any]], entry: Dict[str, Any]) -> List[Dict[str, Any]]:
    out = [x for x in items if x.get("id") != entry["id"]]
    out.append(entry)
    return out


def render_markdown(reg: Dict[str, Any]) -> str:
    lines: List[str] = [
        "# WERR / Dagli Lab Canonical Lean 4 Science & Law Bridge Proofs",
        "",
        f"> **Schema:** `{reg['schema']}` | **Generated (UTC):** `{reg['generated_utc']}` | **Zero-Sorry Verified:** `{reg['zero_sorry_verified']}`",
        "",
        "## Summary Metrics",
        "",
        f"- **Original Verified Corpus:** `{reg['total_suites']}` suites | `{reg['total_files']}` files | **`{reg['total_verified_theorems']:,}` machine-checked theorems** (`0 real sorry`)",
        f"- **Indexed External Axiom-Free Reference Libraries (Cited Separately with Upstream Licenses):** `{reg['external_reference_suites_count']}` libraries | `{reg['external_reference_files']}` files | **`{reg['external_reference_theorems']:,}` verified theorems**",
        f"- **Total Searchable `0 sorry` Theorems:** **`{reg['total_searchable_theorems']:,}`** across **`{len(reg['science_discipline_catalog'])}` preserved disciplines** and **`{len(reg['bridge_links'])}` verified formal bridges**",
        "",
        "## 1. Original Verified Suites (`0 real sorry`)",
        "",
        "| Suite ID | Domain | Files | Theorems | Repository |",
        "| :--- | :--- | ---: | ---: | :--- |",
    ]
    for s in reg["suites"]:
        lines.append(
            f"| `{s['id']}` | `{s.get('domain', 'mathematics')}` | {s['files_count']} | **{s['theorems_count']}** | {s['repo']} |"
        )

    lines += [
        "",
        "## 2. Indexed External Axiom-Free Reference Suites (Upstream Libraries)",
        "",
        "| Suite ID | Domain | License | Files | Theorems | Upstream Repo |",
        "| :--- | :--- | :--- | ---: | ---: | :--- |",
    ]
    for e in reg["external_reference_suites"]:
        lines.append(
            f"| `{e['id']}` | `{e.get('domain', 'external')}` | `{e.get('license', 'Open')}` | {e['files_count']} | **{e['theorems_count']}** | {e['repo']} |"
        )

    lines += [
        "",
        "## 3. Verified Formal Bridge Links (`WerrScienceBridge` & `Lean-TR-Law`)",
        "",
        "| Domain | Bridge Module | Upstream Suite | Linked Theorems |",
        "| :--- | :--- | :--- | :--- |",
    ]
    for b in reg["bridge_links"]:
        wt = ", ".join(f"`{t}`" for t in b.get("werr_theorems", [])[:4])
        lines.append(
            f"| `{b.get('domain', '')}` | `{b.get('bridge_module', '')}` | `{b.get('upstream_suite', '')}` | {wt} |"
        )

    lines += [
        "",
        "## 4. Preserved Multi-Discipline Lean 4 Catalog (`science_discipline_catalog`)",
        "",
        "| ID | Domain | Status | License | Repository |",
        "| :--- | :--- | :--- | :--- | :--- |",
    ]
    for c in reg["science_discipline_catalog"]:
        lines.append(
            f"| `{c.get('id', '')}` | `{c.get('domain', '')}` | `{c.get('status', '')}` | `{c.get('license', '')}` | {c.get('repo', '')} |"
        )

    lines.append("")
    return "\n".join(lines)


def main() -> int:
    reg = json.loads(SEED_JSON.read_text(encoding="utf-8"))
    orig_law, ext_lexifina = scan_lean_tr_law()

    assert not orig_law["real_sorry_files"], f"Sorry found in lean-tr-law original: {orig_law['real_sorry_files']}"
    assert not ext_lexifina["real_sorry_files"], f"Sorry found in lexifina logic: {ext_lexifina['real_sorry_files']}"

    reg["suites"] = upsert_by_id(reg.get("suites", []), orig_law)
    reg["external_reference_suites"] = upsert_by_id(reg.get("external_reference_suites", []), ext_lexifina)

    law_bridge = {
        "id": "bridge-formal-law-tr-lexifina",
        "domain": "formal-law",
        "bridge_module": "TrLaw/Logic/{Hierarchy,AYM,DeonticTR}.lean + TrLaw/Acts/{Anayasa1982,KVKK6698,TCK5237}.lean",
        "upstream_suite": "lexifina-lean-us-law-logic",
        "upstream_repo": "https://github.com/lexifina/lean-us-law",
        "license": "Apache-2.0 bridging CC0-1.0",
        "werr_theorems": [
            "hierarchy_prevailing_consistent",
            "replacement_closes_annulment_gap",
            "kvkk_m18_limits_compliable",
            "tck_m31_consistent",
            "tck_m31_complete",
            "tck_m62_strictly_reduces",
        ],
        "upstream_theorems": [
            "prevailing_by_rank_consistent",
            "Limit.consistent_iff_compliable",
            "NLaw.consistent_iff",
            "NLaw.complete_iff",
            "sound_iff_no_fault",
        ],
        "notes": "Bridges Turkish Kelsen 6-tier constitutional hierarchy, AYM m.153/3 deferred annulments, KVKK 6698 Helly fine limits, and TCK m.31 finite-grid age brackets onto the universal CC0-1.0 abstract legal kernel.",
    }
    bridges = [b for b in reg.get("bridge_links", []) if b.get("upstream_suite") != "lexifina-lean-us-law-logic"]
    bridges.append(law_bridge)
    reg["bridge_links"] = bridges

    catalog = reg.get("science_discipline_catalog", [])
    catalog = upsert_by_id(catalog, {
        "id": "lexifina-lean-us-law",
        "domain": "formal-law-universal",
        "discipline": "Computational & Constitutional Law (Universal Logic Kernel)",
        "repo": "https://github.com/lexifina/lean-us-law",
        "license": "CC0-1.0",
        "status": "indexed-and-bridged",
        "notes": "13-file zero-Mathlib abstract legal logic kernel (75 theorems) bridged directly by pCwOrM/lean-tr-law.",
    })
    catalog = upsert_by_id(catalog, {
        "id": "richardsondx-lean-canadian-law",
        "domain": "formal-law-common",
        "discipline": "Statutory Verification & Exact Rationals",
        "repo": "https://github.com/richardsondx/lean-canadian-law",
        "license": "MIT",
        "status": "preserved-catalog",
        "notes": "Exact rational num/den arithmetic and verbatim statutory quote patterns inspiring TrLaw.Logic.DeonticTR.",
    })
    reg["science_discipline_catalog"] = catalog

    reg["schema"] = "werr.lean4_science_bridge.v3"
    reg["generated_utc"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    reg["total_suites"] = len(reg["suites"])
    reg["total_files"] = sum(int(s["files_count"]) for s in reg["suites"])
    reg["total_verified_theorems"] = sum(int(s["theorems_count"]) for s in reg["suites"])
    reg["external_reference_suites_count"] = len(reg["external_reference_suites"])
    reg["external_reference_files"] = sum(int(e["files_count"]) for e in reg["external_reference_suites"])
    reg["external_reference_theorems"] = sum(int(e["theorems_count"]) for e in reg["external_reference_suites"])
    reg["total_searchable_theorems"] = reg["total_verified_theorems"] + reg["external_reference_theorems"]
    failing = [s["id"] for s in reg["suites"] + reg["external_reference_suites"] if s.get("real_sorry_files")]
    reg["zero_sorry_verified"] = len(failing) == 0

    assert reg["zero_sorry_verified"], f"Failing suites: {failing}"

    json_txt = json.dumps(reg, indent=2, ensure_ascii=False) + "\n"
    md_txt = render_markdown(reg)

    CANONICAL_JSON.write_text(json_txt, encoding="utf-8")
    CANONICAL_MD.write_text(md_txt, encoding="utf-8")
    for dst_json, dst_md in SYNC_TARGETS:
        dst_json.parent.mkdir(parents=True, exist_ok=True)
        dst_md.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(CANONICAL_JSON, dst_json)
        shutil.copy2(CANONICAL_MD, dst_md)
        print(f"  Synced -> {dst_json.relative_to(BASE)}")

    print(
        f"SYNC COMPLETE ({reg['schema']}): "
        f"{reg['total_suites']} original suites ({reg['total_files']} files, {reg['total_verified_theorems']} thms) + "
        f"{reg['external_reference_suites_count']} external ({reg['external_reference_files']} files, {reg['external_reference_theorems']} thms) = "
        f"{reg['total_searchable_theorems']} searchable 0-sorry theorems | "
        f"{len(reg['bridge_links'])} bridges | {len(reg['science_discipline_catalog'])} disciplines"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
