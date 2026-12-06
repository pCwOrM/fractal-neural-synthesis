#!/usr/bin/env python3
"""
werr_term_guard.py — Permanent WERR-STD-2026-REV4 Pre-Release Terminology Gate
==============================================================================
Scans (and optionally safely standardizes with --fix) public-facing WERR files
(.md, .html, .tex, .cff) across a single path or all local WERR repos (--all-repos).

Protects against regression to deprecated terms:
  - Zero-Storage / Zero-Memory / Sifir-Depolama / Sifir-Bellekli / Sifir-VRAM / Bellesizlik
    -> Constant-Storage (O(1) / 24-Byte) / Sabit-Depolamali (O(1) / 24-Bayt)
  - Tesla 3-6-9 / Tesla Harmonics -> Z/9Z Modular Residue Ring
  - Mandelbrot Escape / Mandelbrot Neural -> Complex Quadratic Boundary Dynamics (dM)
  - High-school affiliations (Toros Fen, Toros Science High, Yusuf Kalkavan, YKAL)

Safety exclusions (never flagged / never mutated):
  - Registered Turkish Patent titles (TR 2026/016285, TR 2026/016633, TURKPATENT)
  - Terminology standard reference docs (WERR_TERMINOLOJI_STANDARDIZASYON*, KOZMIK_YUNUS_USLUP_KILAVUZU*)
  - Historical/sealed directories (archive/, _archive/, sealed_*, private_vault_*, *_git_backup_*)
  - URLs and file paths (https://..., *.pdf, *.zip)

Exit codes:
  0 = CLEAN
  1 = VIOLATIONS FOUND (blocks release / push)
"""
import argparse
import os
import re
import sys
from typing import Dict, List, Tuple

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ANTIGRAVITY_ROOT = r"c:\Users\maat\Documents\antigravity"

WERR_REPOS = [
    "wonderful-raman", "fractal-neural-synthesis", "gunes-dili", "pCwOrM",
    "aegissat", "astrosoma", "orbitalsar-reflex", "werr", "werracle", "WerreduR", "WerrSoma", "answerr",
    "werr-elliptic-sieve", "werr-pi-guard", "gap-lean4-port",
    "niemeier-a8-umbral-moonshine", "WERRadio", "WerrAileronControls",
    "WERRobotics", "WerrOzan", "werralem", "werrealm", "hermes-fractal-memory",
    "hermes-verifiable-math", "hermes-werracle-guard", "jumper-werr-reflex",
    "werr-lean-triage", "werr-pitch-tracker", "general-divisor-theorem",
    "integer-mult-bounds", "lean-workers-union", "future-agi",
]

PUBLIC_TOP_FILES = ("README.md", "README_TR.md", "corpus.html", "index.html", "CITATION.cff")

SKIP_FILE_MARKERS = (
    "WERR_TERMINOLOJI_STANDARDIZASYON",
    "KOZMIK_YUNUS_USLUP_KILAVUZU",
    "human_lint.py",
    "werr_term_guard.py",
)

PATENT_LINE_RE = re.compile(
    r"TR\s*2026/016285|TR\s*2026/016633|TR\s*2026/020266|TÜRKPATENT|TURKPATENT|tescilli başvuru başlığı|Eski / Gayriresmi|DEPRECATED",
    re.IGNORECASE,
)

# Protected spans (URLs, markdown/HTML hrefs, filenames with extensions)
PROTECTED_SPAN_RE = re.compile(
    r"https?://[^\s\"'<>)\]]+|[A-Za-z0-9_./-]+\.(?:pdf|zip|tar\.gz|html|png|jpg|jpeg|svg|py|lean|bib|tex|md|json|mp4|wav)",
    re.IGNORECASE,
)

CHECKS: List[Tuple[str, re.Pattern]] = [
    ("Zero-Storage/Memory", re.compile(r"\b(?:zero[- ]storage|zero[- ]memory|sıfır[- ]?depolamalı|sıfır[- ]?depolama|sıfır[- ]?bellekli|sıfır[- ]?vram|bellesizlik)\b", re.IGNORECASE)),
    ("Tesla-369", re.compile(r"\b(?:tesla\s*3[-– ]?6[-– ]?9|tesla\s+harmoni\w*)\b", re.IGNORECASE)),
    ("Mandelbrot-Method", re.compile(r"\b(?:mandelbrot\s+(?:escape|kaçış|neural|geometric))\b", re.IGNORECASE)),
    ("HighSchool", re.compile(r"\b(?:toros\s+(?:fen|science\s+high)|yusuf\s+kalkavan|ykal)\b", re.IGNORECASE)),
]

SAFE_FIX_RULES_EN = [
    (re.compile(r"\bZero-Storage\b"), "Constant-Storage"),
    (re.compile(r"\bZero-storage\b"), "Constant-storage"),
    (re.compile(r"\bZero Storage\b"), "Constant-Storage"),
    (re.compile(r"\bzero-storage\b"), "constant-storage"),
    (re.compile(r"\bzero storage\b"), "constant-storage"),
    (re.compile(r"\bZERO-STORAGE\b"), "CONSTANT-STORAGE"),
    (re.compile(r"\bZero-Memory\b"), "Constant-Storage"),
    (re.compile(r"\bZero-memory\b"), "Constant-storage"),
    (re.compile(r"\bZERO-MEMORY\b"), "CONSTANT-STORAGE"),
    (re.compile(r"\bZero Memory\b"), "Constant-Storage"),
    (re.compile(r"\bzero-memory\b"), "constant-storage"),
    (re.compile(r"\bzero memory\b"), "constant-storage"),
    (re.compile(r"\bTesla\s*3[-– ]?6[-– ]?9\b", re.IGNORECASE), "Z/9Z Modular Residue Ring"),
    (re.compile(r"\bMandelbrot\s+Escape\b"), "Complex Quadratic Boundary Escape"),
    (re.compile(r"\bMandelbrot\s+Neural\s+Synthesis\b"), "Fractal Neural Synthesis"),
]

SAFE_FIX_RULES_TR = [
    (re.compile(r"\bSıfır-Depolamalı\b"), "Sabit-Depolamalı"),
    (re.compile(r"\bSıfır-depolamalı\b"), "Sabit-depolamalı"),
    (re.compile(r"\bSıfır Depolamalı\b"), "Sabit-Depolamalı"),
    (re.compile(r"\bsıfır-depolamalı\b"), "sabit-depolamalı"),
    (re.compile(r"\bsıfır depolamalı\b"), "sabit-depolamalı"),
    (re.compile(r"\bSıfır-Depolama\b"), "Sabit-Depolama"),
    (re.compile(r"\bSıfır Depolama\b"), "Sabit-Depolama"),
    (re.compile(r"\bSıfır-Bellekli\b"), "Sabit-Depolamalı"),
    (re.compile(r"\bSıfır Bellekli\b"), "Sabit-Depolamalı"),
    (re.compile(r"\bsıfır-bellekli\b"), "sabit-depolamalı"),
    (re.compile(r"\bsıfır bellekli\b"), "sabit-depolamalı"),
    (re.compile(r"\bSIFIR-BELLEKLİ\b"), "SABİT-DEPOLAMALI"),
    (re.compile(r"\bSIFIR BELLEKLİ\b"), "SABİT-DEPOLAMALI"),
    (re.compile(r"\bSıfır-VRAM\b", re.IGNORECASE), "Sabit-Depolamalı (O(1))"),
    (re.compile(r"\bSıfır VRAM\b", re.IGNORECASE), "Sabit-Depolamalı (O(1))"),
    (re.compile(r"\bBellesizlik\b"), "Sabit-Depolamalı (O(1)) Sentez"),
    (re.compile(r"\bbellesizlik\b"), "sabit-depolamalı (O(1)) sentez"),
    (re.compile(r"\bTesla\s*3[-– ]?6[-– ]?9\b", re.IGNORECASE), "Z/9Z Modüler Kalan Halkası"),
    (re.compile(r"\bTesla\s+Harmonikleri\b", re.IGNORECASE), "Z/9Z Modüler Harmonikleri"),
]


def is_turkish_file(path: str) -> bool:
    bn = os.path.basename(path).upper()
    return "_TR" in bn or "REHBER" in bn or "RAPOR" in bn


def mask_protected(line: str) -> Tuple[str, List[str]]:
    saved: List[str] = []
    def _repl(m: re.Match) -> str:
        idx = len(saved)
        saved.append(m.group(0))
        return f"__WERR_PROTECTED_{idx}__"
    return PROTECTED_SPAN_RE.sub(_repl, line), saved


def unmask_protected(line: str, saved: List[str]) -> str:
    for idx, val in enumerate(saved):
        line = line.replace(f"__WERR_PROTECTED_{idx}__", val)
    return line


def scan_and_optionally_fix_file(path: str, do_fix: bool = False, mode: str = "repo") -> Tuple[List[Tuple[int, str, str]], int]:
    bn = os.path.basename(path)
    if any(m in bn for m in SKIP_FILE_MARKERS):
        return [], 0

    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            lines = f.readlines()
    except Exception:
        return [], 0

    tr_mode = is_turkish_file(path)
    rules = (SAFE_FIX_RULES_TR + SAFE_FIX_RULES_EN) if tr_mode else (SAFE_FIX_RULES_EN + SAFE_FIX_RULES_TR)
    is_tex = path.lower().endswith(".tex")

    changed_lines = 0
    new_lines: List[str] = []
    violations: List[Tuple[int, str, str]] = []

    for lineno, line in enumerate(lines, start=1):
        if PATENT_LINE_RE.search(line):
            new_lines.append(line)
            continue

        masked, saved = mask_protected(line)
        updated = masked
        if do_fix:
            for rx, repl in rules:
                updated = rx.sub(repl, updated)
            if updated != masked:
                changed_lines += 1

        # Re-check remaining violations on the (possibly updated) masked line
        for label, rx in CHECKS:
            # Tier 2 Preprint PDF print editions (.tex) explicitly allow full print high-school affiliations
            if label == "HighSchool" and mode == "preprint" and is_tex:
                continue
            for m in rx.finditer(updated):
                violations.append((lineno, label, m.group(0)))

        # Tier 1 Q1 Journal mode: enforce ASCII author names (no Dağlı/Dağhan diacritics) for 1:1 Form Parity
        if mode == "q1" and is_tex and re.search(r"Da\\u\{g\}l\\i|Dağlı|Da\\u\{g\}han|Dağhan", updated):
            violations.append((lineno, "Q1-ASCII-Parity", "Use ASCII 'Dagli'/'Daghan' in Q1 submissions for PDF<->Form parity"))

        new_lines.append(unmask_protected(updated, saved))

    if do_fix and changed_lines > 0:
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.writelines(new_lines)

    return violations, changed_lines


def collect_targets(paths: List[str], all_repos: bool) -> List[str]:
    files: List[str] = []
    if all_repos:
        for repo in WERR_REPOS:
            rpath = os.path.join(ANTIGRAVITY_ROOT, repo)
            if not os.path.isdir(rpath):
                continue
            for fn in PUBLIC_TOP_FILES:
                fp = os.path.join(rpath, fn)
                if os.path.isfile(fp):
                    files.append(fp)
    for p in paths:
        if os.path.isfile(p):
            files.append(p)
        elif os.path.isdir(p):
            for dp, dns, fns in os.walk(p):
                dns[:] = [
                    d for d in dns
                    if d not in {".git", "node_modules", "__pycache__", ".lake", "archive", "_archive"}
                    and not d.startswith(("sealed_", "private_vault_", "backup_", "."))
                    and "_git_backup_" not in d
                ]
                for fn in fns:
                    if os.path.splitext(fn)[1].lower() in {".md", ".html", ".tex", ".cff"}:
                        files.append(os.path.join(dp, fn))
    # Deduplicate preserving order
    seen = set()
    uniq = []
    for f in files:
        norm = os.path.normcase(os.path.abspath(f))
        if norm not in seen:
            seen.add(norm)
            uniq.append(f)
    return uniq


def main() -> int:
    parser = argparse.ArgumentParser(description="WERR-STD-2026-REV4.1 Pre-Release Terminology & Affiliation Guard")
    parser.add_argument("paths", nargs="*", help="Files or directories to check")
    parser.add_argument("--all-repos", action="store_true", help="Check top-level public files across all local WERR repos")
    parser.add_argument("--mode", choices=("repo", "q1", "preprint"), default="repo",
                        help="repo=GitHub/web (no high schools), q1=Q1 journal (ASCII parity + no high schools), preprint=PDF print (.tex allows full print header)")
    parser.add_argument("--fix", action="store_true", help="Safely auto-standardize prose occurrences (skips URLs, filenames, patents)")
    args = parser.parse_args()

    targets = collect_targets(args.paths, args.all_repos)
    if not targets:
        print("No target files specified. Pass paths or --all-repos.", file=sys.stderr)
        return 1

    total_fixed_files = 0
    total_fixed_lines = 0
    total_violations = 0

    for fp in targets:
        viols, fixed = scan_and_optionally_fix_file(fp, do_fix=args.fix, mode=args.mode)
        if fixed:
            total_fixed_files += 1
            total_fixed_lines += fixed
        if viols:
            total_violations += len(viols)
            print(f"[FAIL] {fp} ({len(viols)} issue(s))")
            for ln, label, tok in viols[:10]:
                print(f"   L{ln}: [{label}] '{tok}'")
            if len(viols) > 10:
                print(f"   ... +{len(viols)-10} more")

    print(f"\n[werr_term_guard] Mode={args.mode} | Checked {len(targets)} file(s). Fixed {total_fixed_lines} line(s) in {total_fixed_files} file(s). Remaining violations: {total_violations}.")
    return 1 if total_violations > 0 else 0


if __name__ == "__main__":
    sys.exit(main())
