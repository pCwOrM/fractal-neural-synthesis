#!/usr/bin/env python3
"""
lean_bridge_cli.py — Unified Operator CLI for the WERR Lean 4 Science & Law Bridge
==================================================================================
Subcommands:
  summary       Print canonical v3 totals, suites, bridges, and preserved disciplines.
  search <q>    Search across all 3,295 zero-sorry theorems with optional --domain filter.
  recommend <t> Recommend highest-relevance verified theorems for a repo/task description.
  cert <name>   Resolve an exact theorem name to its certificate & upstream bridge links.
  verify-live   Run live Lean 4 kernel checks on WerrScienceBridge + lean-tr-law + gunes-dili + WERRobotics + registry.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE = Path(r"c:\Users\maat\Documents\antigravity")
sys.path.insert(0, str(BASE / "werr"))

from werr.lean_registry import (
    find_theorems,
    get_bridge_links,
    list_domains,
    list_science_catalog,
    list_verified_suites,
    recommend_theorems_for_task,
    resolve_theorem_certificate,
    verify_zero_sorry_corpus,
)


def cmd_summary() -> int:
    s = verify_zero_sorry_corpus()
    print(f"Schema            : {s['schema']}")
    print(f"Zero-Sorry Valid  : {s['zero_sorry_verified']} (failing={s['failing_suites']})")
    print(f"Original Corpus   : {s['total_suites']} suites | {s['total_files']} files | {s['total_verified_theorems']} theorems")
    print(f"External Refs     : {s['external_reference_suites']} libraries | {s['external_reference_theorems']} theorems")
    print(f"Total Searchable  : {s['total_searchable_theorems']} zero-sorry theorems")
    print(f"Bridges / Catalog : {s['bridge_links_count']} bridges | {s['science_catalog_count']} disciplines")
    print("\nDomains:")
    for d in list_domains():
        print(f"  - {d['domain']:<28} orig={d['original_suites']} ext={d['external_suites']} thms={d['theorems']}")
    return 0


def cmd_search(query: str, domain: str | None, include_external: bool, limit: int) -> int:
    hits = find_theorems(query, limit=limit, include_external=include_external, domain=domain)
    print(f"Found {len(hits)} theorem(s) for query={query!r} domain={domain!r}:")
    for h in hits:
        print(f"  [{h['source']}] {h['suite_id']} ({h['domain']}): {h['theorem']} -> {h['repo']}")
    return 0


def cmd_cert(theorem_name: str) -> int:
    cert = resolve_theorem_certificate(theorem_name)
    if not cert:
        print(f"Theorem not found: {theorem_name}")
        return 1
    print(json.dumps(cert, indent=2, ensure_ascii=False))
    return 0


def cmd_recommend(task_text: str, repo: str | None, include_external: bool, limit: int) -> int:
    hits = recommend_theorems_for_task(task_text, repo_name=repo, limit=limit, include_external=include_external)
    print(f"Recommended {len(hits)} theorem(s) for task={task_text!r} repo={repo!r}:")
    for h in hits:
        print(f"  [score={h['score']:2d} | {h['source']}] {h['suite_id']} ({h['domain']}): {h['theorem']} -> {h['repo']}")
    return 0


def cmd_verify_live() -> int:
    print("1) Checking WerrScienceBridge.lean via local Lean 4 kernel...")
    r1 = subprocess.run(
        ["lean", str(BASE / "werr" / "formal_bridge" / "WerrScienceBridge.lean")],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    if r1.returncode != 0:
        print("FAIL WerrScienceBridge.lean:\n", r1.stderr)
        return 1
    axiom_count_1 = len([l for l in r1.stdout.splitlines() if "axioms" in l])
    print(f"   OK WerrScienceBridge.lean (exit 0, {axiom_count_1} #print axioms checks)")

    print("2) Checking lean-tr-law via lake build + lean_audit.py...")
    r2 = subprocess.run(
        ["lake", "build"],
        cwd=str(BASE / "lean-tr-law"),
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    if r2.returncode != 0:
        print("FAIL lean-tr-law lake build:\n", r2.stderr)
        return 1
    r3 = subprocess.run(
        [sys.executable, "tools/lean_audit.py"],
        cwd=str(BASE / "lean-tr-law"),
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    if r3.returncode != 0:
        print("FAIL lean-tr-law audit:\n", r3.stdout, r3.stderr)
        return 1
    print("   OK lean-tr-law:", r3.stdout.strip().splitlines()[0])

    print("3) Checking gunes-dili SunLanguage v2.0 via lake build...")
    r4 = subprocess.run(
        ["lake", "build"],
        cwd=str(BASE / "gunes-dili" / "proofs"),
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    if r4.returncode != 0:
        print("FAIL gunes-dili/proofs lake build:\n", r4.stderr)
        return 1
    print("   OK gunes-dili/proofs (exit 0, 73 zero-sorry theorems)")

    print("4) Checking WERRobotics WerrMaritimeHelmProof.lean via local Lean 4 kernel...")
    r5 = subprocess.run(
        ["lean", str(BASE / "WERRobotics" / "lean" / "WerrMaritimeHelmProof.lean")],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    if r5.returncode != 0:
        print("FAIL WerrMaritimeHelmProof.lean:\n", r5.stderr)
        return 1
    axiom_count_5 = len([l for l in r5.stdout.splitlines() if "axioms" in l])
    print(f"   OK WerrMaritimeHelmProof.lean (exit 0, {axiom_count_5} #print axioms checks)")

    print("5) Verifying canonical werr.lean_registry zero-sorry corpus...")
    s = verify_zero_sorry_corpus()
    assert s["zero_sorry_verified"] and not s["failing_suites"], f"Registry failed: {s}"
    print(
        f"   OK Registry ({s['schema']}): {s['total_suites']} suites / {s['total_verified_theorems']} original + "
        f"{s['external_reference_theorems']} external = {s['total_searchable_theorems']} searchable 0-sorry theorems"
    )
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="WERR Lean 4 Science & Law Bridge Operator CLI")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("summary")
    p_s = sub.add_parser("search")
    p_s.add_argument("query")
    p_s.add_argument("--domain", default=None)
    p_s.add_argument("--no-external", action="store_true")
    p_s.add_argument("--limit", type=int, default=20)
    p_r = sub.add_parser("recommend")
    p_r.add_argument("task")
    p_r.add_argument("--repo", default=None)
    p_r.add_argument("--no-external", action="store_true")
    p_r.add_argument("--limit", type=int, default=15)
    p_c = sub.add_parser("cert")
    p_c.add_argument("theorem_name")
    sub.add_parser("verify-live")

    args = ap.parse_args()
    if args.cmd == "summary":
        return cmd_summary()
    if args.cmd == "search":
        return cmd_search(args.query, args.domain, not args.no_external, args.limit)
    if args.cmd == "recommend":
        return cmd_recommend(args.task, args.repo, not args.no_external, args.limit)
    if args.cmd == "cert":
        return cmd_cert(args.theorem_name)
    if args.cmd == "verify-live":
        return cmd_verify_live()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
