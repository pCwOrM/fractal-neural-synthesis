#!/usr/bin/env python3
"""
human_lint.py — Deterministic Anti-AI, Platform-Gate & WERR-STD-2026-REV4.1 Linter
================================================================================
Checks external drafts before posting to Zulip, GitHub, X, LinkedIn, or Academic venues.
Optionally runs Gunes Dili morphological rhythm telemetry via gunes_dil_v4.py (--gunes).

Exit codes:
  0 = PASS (no blocking errors; warnings may still be printed)
  1 = FAIL (one or more blocking errors found)

Usage:
  python scripts/human_lint.py --platform zulip --text "hi, quick question on..."
  python scripts/human_lint.py --platform x-tr --gunes --text "Dev agirlik yiginlari..."
  python scripts/human_lint.py --platform github --file draft.txt
"""
import argparse
import os
import re
import statistics
import sys
from typing import List, Tuple

# Ensure UTF-8 output on Windows consoles
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

TECH_PLATFORMS = {"zulip", "github", "academic", "x-en", "linkedin-en"}
GUNES_PLATFORMS = {"x-tr", "linkedin-tr", "halka", "manifesto"}
ALL_PLATFORMS = TECH_PLATFORMS | GUNES_PLATFORMS

HYPE_EMOJIS = ["🚀", "🔥", "✨", "💡", "🤯", "🌟", "⚡", "💥", "🎯"]

AI_CLICHES_EN = [
    r"\bdelve\b",
    r"\btapestry\b",
    r"\bgroundbreaking\b",
    r"\bgame[- ]changer\b",
    r"\bparadigm shift\b",
    r"\btestament to\b",
    r"\bunlock the power\b",
    r"\bin today'?s rapidly evolving\b",
    r"\bpivotal\b",
    r"\bnot just\b.{1,60}\bbut also\b",
    r"\bnot only\b.{1,60}\bbut also\b",
    r"\bi hope this (message |email )?finds you well\b",
    r"\bgreat question!\b",
    r"\bspot on\b",
    r"\bgreat catch\b",
    r"\bawesome catch\b",
    r"\bnail on the head\b",
]

AI_CLICHES_TR = [
    r"\bbu bağlamda\b",
    r"\bözellikle belirtmek gerekir ki\b",
    r"\bsadece\b.{1,60}\bdeğil[,\s]+aynı zamanda\b",
    r"\bdevrim niteliğinde\b",
    r"\bezber bozan\b",
    r"\bçığır açan\b",
    r"\bkritik bir öneme sahip\b",
    r"\bdönüştürücü bir\b",
]

EDEP_VIOLATIONS = [
    r"\bwe\s+(?:crushed|destroyed|obliterated|annihilated|demolished)\b",
    r"\bproved\s+everyone\s+wrong\b",
    r"\bnobody\s+else\s+(?:can|has)\b",
    r"\b(?:ezdik|yıktık|çöpe\s+attık|herkesi\s+yanılttık|rakipsiziz|bizden\s+başka\s+kimse)\b",
]

DEPRECATED_WERR_TERMS = [
    (r"\bzero[- ]storage\b", "Use 'Constant-Storage (O(1) / 24-Byte)' (WERR-STD-2026-REV4.1)"),
    (r"\bzero[- ]memory\b", "Use 'Constant-Storage (O(1) / 24-Byte)' (WERR-STD-2026-REV4.1)"),
    (r"\bsıfır[- ]?(depolama|depolamalı|bellekli|vram)\b", "Use 'Sabit-Depolamalı (O(1) / 24-Bayt)' (WERR-STD-2026-REV4.1)"),
    (r"\bbellesizlik\b", "Use 'Sabit-Depolamalı (O(1) / 24-Bayt) Prosedürel Sentez'"),
    (r"\btesla\s*3[- ]?6[- ]?9\b", "Use 'Z/9Z Modular Residue Ring' (WERR-STD-2026-REV4.1)"),
    (r"\btesla\s+harmoni", "Use 'Z/9Z Modular Residue Ring' (WERR-STD-2026-REV4.1)"),
    (r"\bmandelbrot\s+(escape|kaçış|neural|geometric)\b", "Use 'Complex Quadratic Boundary Dynamics (dM)' (WERR-STD-2026-REV4.1)"),
    (r"\btoros\s+(fen|science\s+high)\b", "Omit high-school affiliation; use university/ITouch Systems"),
    (r"\b(yusuf\s+kalkavan|ykal)\b", "Omit high-school affiliation; use Mersin University"),
    (r"\b(brakisefal|kafatası\s+ölçüm)\b", "Keep 1930s anthropological notes strictly in historical archive"),
]

COSMIC_MYSTIC_TERMS = [
    r"\bkozmik\b",
    r"\bcosmic\b",
    r"\byunus\s+emre\b",
    r"\btengri\b",
    r"\bşaman",
    r"\bshaman",
    r"\bmitoloji",
    r"\bmytholog",
    r"\bulvi\b",
    r"\bilahi\b",
    r"\berlik\b",
    r"\bbayterek\b",
    r"\bdokuz\s+gök\b",
    r"\bevrenin\s+işletim\s+sistemi\b",
    r"\bkuş\s+dili\b",
]


def detect_turkish(text: str) -> bool:
    if re.search(r"[çğıöşüÇĞİÖŞÜ]", text):
        return True
    tr_words = len(re.findall(r"\b(ve|bir|bu|için|ile|olan|gibi|ama|fakat|daha|çok|değil|olarak|kadar|nasıl)\b", text, flags=re.IGNORECASE))
    return tr_words >= 2


def detect_platform_from_url(url: str, text: str = "") -> str:
    u = url.lower()
    is_tr = detect_turkish(text) if text else False
    if any(k in u for k in ("zulipchat.com", "zulip.")):
        return "zulip"
    if any(k in u for k in ("github.com", "gist.github.com")):
        return "github"
    if any(k in u for k in ("arxiv.org", "alphaxiv.org", "zenodo.org", "ssrn.com", "openreview.net")):
        return "academic"
    if any(k in u for k in ("lnkd.in", "linkedin.com")):
        return "linkedin-tr" if is_tr else "linkedin-en"
    if any(k in u for k in ("x.com", "twitter.com", "t.co")):
        return "x-tr" if is_tr else "x-en"
    return ""


def split_sentences(text: str) -> List[str]:
    parts = re.split(r"(?<=[.!?])\s+|\n+", text.strip())
    return [p.strip() for p in parts if len(p.strip().split()) >= 2]


def run_gunes_telemetry(text: str) -> Tuple[List[str], List[str]]:
    """Optional Gunes Dili tokenizer rhythm/morpheme check."""
    notes: List[str] = []
    warnings: List[str] = []
    gunes_dir = r"c:\Users\maat\Documents\antigravity\gunes-dili\tokenizer"
    if not os.path.isdir(gunes_dir):
        warnings.append(f"Gunes tokenizer dir not found at {gunes_dir}; skipping --gunes telemetry.")
        return notes, warnings

    sys.path.insert(0, gunes_dir)
    try:
        import gunes_dil_v4  # type: ignore
        words = re.findall(r"[A-Za-zÇĞİÖŞÜçğıöşü]+", text)
        if not words:
            return notes, warnings
        morpheme_counts = []
        for w in words:
            res = gunes_dil_v4.tokenize(w)
            if isinstance(res, dict):
                tokenlar = res.get("tokenlar")
                if tokenlar is not None:
                    morpheme_counts.append(max(1, len(tokenlar)))
                else:
                    ekler = res.get("ekler") or []
                    morpheme_counts.append(1 + len(ekler))
            elif isinstance(res, (list, tuple)):
                morpheme_counts.append(max(1, len(res)))
            else:
                morpheme_counts.append(1)
        avg_m = sum(morpheme_counts) / len(morpheme_counts)
        notes.append(f"Gunes Dili tokenizer (gunes_dil_v4): {len(words)} words, avg {avg_m:.2f} morphemes/word.")
    except Exception as exc:
        warnings.append(f"Could not run gunes_dil_v4 telemetry: {exc}")
    return notes, warnings


def lint_text(text: str, platform: str, use_gunes: bool = False) -> Tuple[List[str], List[str], List[str]]:
    errors: List[str] = []
    warnings: List[str] = []
    notes: List[str] = []

    # 1. Em-dash / en-dash check
    if "—" in text:
        errors.append("EM-DASH BAN: Found '—' (em-dash). Replace with comma, period, or parentheses.")
    if " – " in text:
        errors.append("EN-DASH BAN: Found spaced ' – '. Replace with comma or period.")

    # 2. Hype emojis
    found_emojis = [e for e in HYPE_EMOJIS if e in text]
    if found_emojis:
        errors.append(f"HYPE EMOJI BAN: Remove {', '.join(found_emojis)}.")

    # 3. AI clichés (EN & TR)
    for pat in AI_CLICHES_EN + AI_CLICHES_TR:
        m = re.search(pat, text, flags=re.IGNORECASE)
        if m:
            errors.append(f"AI CLICHE DETECTED: '{m.group(0)}' — rewrite in plain human phrasing.")

    # 3b. Founding Ethos Check: "Once Edep, Sonra Ilim"
    for pat in EDEP_VIOLATIONS:
        m = re.search(pat, text, flags=re.IGNORECASE)
        if m:
            errors.append(f"EDEP GATE VIOLATION ('Once edep, sonra ilim'): '{m.group(0)}' sounds boastful/arrogant — rewrite with humility and factual restraint.")

    # 4. Symmetrical 3-bullet bold lead-ins
    bold_bullets = re.findall(r"^\s*[-*]\s+\*\*[^*]+:\*\*", text, flags=re.MULTILINE)
    if len(bold_bullets) >= 3:
        errors.append(f"AI LISTICLE PATTERN: Found {len(bold_bullets)} bold-lead-in bullets ('- **X:**'). Convert to natural prose.")

    # 5. Deprecated WERR terminology
    for pat, advice in DEPRECATED_WERR_TERMS:
        m = re.search(pat, text, flags=re.IGNORECASE)
        if m:
            errors.append(f"DEPRECATED TERM '{m.group(0)}': {advice}")

    # 5b. Bilingual Naming Gate (WERR-STD-2026-REV4.2): Use 'Sun Language' (CS) / 'Sun-Language Theory' (historical) in English prose
    if platform in TECH_PLATFORMS and not detect_turkish(text):
        text_no_urls = re.sub(r"https?://\S+", "", text)
        m_gd = re.search(r"\bg[uü]ne[sş]\s+dili\b", text_no_urls, flags=re.IGNORECASE)
        if m_gd and not re.search(r"\bsun[- ]language\b", text_no_urls, flags=re.IGNORECASE):
            errors.append(
                f"ENGLISH NAMING GATE (WERR-STD-2026-REV4.2): Found '{m_gd.group(0)}' in English prose without 'Sun Language'. Use 'Sun Language' (CS/technical engine, short 'Sun-Lang') or 'Sun-Language Theory' (1935 historical/academic framework)."
            )

    # 6. Platform Gate: Hard ban cosmic/mystical words on technical platforms
    if platform in TECH_PLATFORMS:
        for pat in COSMIC_MYSTIC_TERMS:
            m = re.search(pat, text, flags=re.IGNORECASE)
            if m:
                errors.append(
                    f"PLATFORM GATE VIOLATION ({platform}): Cosmic/mystical term '{m.group(0)}' is banned on technical forums. Use Mode 1 (Plain Engineer)."
                )

    # 7. Zulip-specific brevity & anti-markdown-header guard
    word_count = len(text.split())
    if platform == "zulip":
        if word_count > 130:
            warnings.append(f"ZULIP BREVITY: {word_count} words is long for Zulip chat (aim for <=120 words).")
        if re.search(r"^#{1,3}\s+", text, flags=re.MULTILINE):
            errors.append("ZULIP FORMAT BAN: Remove markdown headings (# / ##) in Zulip messages; they look AI-generated.")

    # 8. Sentence burstiness (rhythm variance)
    sents = split_sentences(text)
    if len(sents) >= 4:
        lengths = [len(s.split()) for s in sents]
        stdev = statistics.pstdev(lengths)
        notes.append(f"Rhythm: {len(sents)} sentences, lengths={lengths}, burstiness(stdev)={stdev:.2f}.")
        if stdev < 2.0:
            warnings.append("LOW BURSTINESS: Sentence lengths are too uniform (LLM signature). Mix short punchy lines with longer ones.")
    else:
        notes.append(f"Length: {word_count} words across {len(sents)} sentence(s).")

    # 9. Optional Gunes Dili tokenizer telemetry
    if use_gunes:
        g_notes, g_warns = run_gunes_telemetry(text)
        notes.extend(g_notes)
        warnings.extend(g_warns)

    return errors, warnings, notes


def main() -> int:
    parser = argparse.ArgumentParser(description="Deterministic Anti-AI & Platform-Gate Linter")
    parser.add_argument("--platform", choices=sorted(ALL_PLATFORMS), help="Target platform (optional if --url is given)")
    parser.add_argument("--url", help="Target platform URL (auto-detects platform, e.g. lnkd.in, x.com, github.com, zulipchat.com)")
    parser.add_argument("--text", help="Draft text to lint")
    parser.add_argument("--file", help="Path to text file to lint")
    parser.add_argument("--gunes", action="store_true", help="Run Gunes Dili tokenizer (gunes_dil_v4) rhythm telemetry")
    args = parser.parse_args()

    if args.file:
        with open(args.file, "r", encoding="utf-8") as f:
            text = f.read()
    elif args.text is not None:
        text = args.text
    else:
        text = sys.stdin.read()

    if not text.strip():
        print("ERROR: Empty input text.", file=sys.stderr)
        return 1

    platform = args.platform
    if not platform and args.url:
        platform = detect_platform_from_url(args.url, text)
    if not platform:
        # Try extracting first URL from text itself
        m_url = re.search(r"https?://\S+", text)
        if m_url:
            platform = detect_platform_from_url(m_url.group(0), text)
    if not platform:
        print("ERROR: Could not auto-detect platform. Pass --platform or --url.", file=sys.stderr)
        return 1

    errors, warnings, notes = lint_text(text, platform, use_gunes=args.gunes)

    mode = "Mode 1 (Plain Engineer)" if platform in TECH_PLATFORMS else "Mode 2 (Gunes-Yunus)"
    src_note = f" (auto-detected from {args.url})" if (not args.platform and args.url) else ""
    print(f"[human_lint] Platform: {platform}{src_note} | {mode}")
    for n in notes:
        print(f"  INFO: {n}")
    for w in warnings:
        print(f"  WARN: {w}")
    for e in errors:
        print(f"  FAIL: {e}")

    if errors:
        print(f"RESULT: FAIL ({len(errors)} blocking issue(s))")
        return 1
    print("RESULT: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
