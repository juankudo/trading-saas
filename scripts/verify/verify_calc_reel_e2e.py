#!/usr/bin/env python3
"""Opaque-box E2E verification suite for AsTradeCalcReel (Tiers 1-4).

Supports:
  - --mode static : Pre-render structural, compliance, timeline, safe-zone, and
                    cross-feature manifest/asset checks (Python 3 stdlib only).
  - --mode full   : All static checks + read-only ffprobe validation of
                    master_mix.mp3 and AsTrade_IG_CalcReel_ES.mp4, PNG IHDR
                    checks on fresh @2x screenshots and/or QA audit stills,
                    M3 cloud script checks, and CHANGELOG.md validation.

Strictly Python 3 stdlib only (no Pillow, Playwright, ffmpeg encoding, npm, or git push).
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass, field
from fractions import Fraction
import io
import json
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import tokenize
from typing import Any


# ---------------------------------------------------------------------------
# Diagnostic Model & Constants
# ---------------------------------------------------------------------------


@dataclass
class CheckResult:
    tier: int
    name: str
    passed: bool
    code: str
    message: str
    details: list[str] = field(default_factory=list)


# 12-brand canonical white-label blocklist (longest-first; MFF alias included)
PROHIBITED_BRANDS: tuple[str, ...] = tuple(
    sorted(
        (
            "The Funded Trader",
            "TheFundedTrader",
            "Funded Next",
            "FundedNext",
            "My Forex Funds",
            "MyForexFunds",
            "Top Step",
            "Topstep",
            "FTMO",
            "Apex",
            "Funding Pips",
            "E8 Funding",
            "MFF",
        ),
        key=len,
        reverse=True,
    )
)

_BL = r"(?<![A-Za-z0-9_áéíóúüñÁÉÍÓÚÜÑ])"
_BR = r"(?![A-Za-z0-9_áéíóúüñÁÉÍÓÚÜÑ])"

WHITE_LABEL_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    (
        brand,
        re.compile(
            _BL + re.escape(brand).replace(r"\ ", r"\s+") + _BR,
            re.IGNORECASE,
        ),
    )
    for brand in PROHIBITED_BRANDS
]

# Phonetic tokens that must NEVER appear in clean display copy or subtitles
PHONETIC_DISPLAY_LEAK_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("tréider", re.compile(_BL + r"tréiders?" + _BR, re.IGNORECASE)),
    ("tréiding", re.compile(_BL + r"tréiding" + _BR, re.IGNORECASE)),
    ("dróudaun", re.compile(_BL + r"dróudauns?" + _BR, re.IGNORECASE)),
    ("stóp-los", re.compile(_BL + r"(?:stóp[\s-]*los|estóp[\s-]*los)" + _BR, re.IGNORECASE)),
    ("téik-prófit", re.compile(_BL + r"(?:téik[\s-]*pr[oó]fit|take[\s-]*prófit)" + _BR, re.IGNORECASE)),
    ("bák-tésting", re.compile(_BL + r"(?:bák[\s-]*t[eé]sting|back[\s-]*tésting)" + _BR, re.IGNORECASE)),
    ("prófit-split", re.compile(_BL + r"prófit[\s-]*split" + _BR, re.IGNORECASE)),
    ("péiaut", re.compile(_BL + r"péiauts?" + _BR, re.IGNORECASE)),
    ("dáshbord", re.compile(_BL + r"dáshbords?" + _BR, re.IGNORECASE)),
    ("uín reit", re.compile(_BL + r"u[ií]n\s+reit" + _BR, re.IGNORECASE)),
    ("prófit fáktor", re.compile(_BL + r"(?:prófit\s+factor|prófit\s+fáktor|profit\s+fáktor)" + _BR, re.IGNORECASE)),
    ("sétap/sétaps", re.compile(_BL + r"sétaps?" + _BR, re.IGNORECASE)),
    ("jób", re.compile(_BL + r"jób" + _BR, re.IGNORECASE)),
    ("As-Treid", re.compile(_BL + r"as[\s-]+treid" + _BR, re.IGNORECASE)),
    ("As Tréid", re.compile(_BL + r"as[\s-]+tréid" + _BR, re.IGNORECASE)),
    ("As Trade (two words)", re.compile(_BL + r"as\s+trade" + _BR, re.IGNORECASE)),
]

# Raw unadapted English tokens forbidden inside Spanish TTS input payloads
TTS_UNADAPTED_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("trader(s)", re.compile(_BL + r"traders?" + _BR, re.IGNORECASE)),
    ("stop loss", re.compile(_BL + r"stop[\s-]+loss?" + _BR, re.IGNORECASE)),
    ("AsTrade (unspaced)", re.compile(_BL + r"astrade" + _BR, re.IGNORECASE)),
    ("As Tréid collision", re.compile(_BL + r"as[\s-]+tréid" + _BR, re.IGNORECASE)),
    ("As-Treid collision", re.compile(_BL + r"as[\s-]+treid" + _BR, re.IGNORECASE)),
]

# Banned numbers
BANNED_666_RE = re.compile(r"(?<![0-9.])6\.66(?![0-9])")
BANNED_13_TRADING_RE = re.compile(
    r"(?i)(?:"
    r"\$\s*13(?:\.0+)?(?![0-9])|"
    r"(?<![A-Za-z0-9_.])13(?:\.0+)?\s*[Kk]\b|"
    r"(?<![A-Za-z0-9_.])13(?:\.0+)?\s*%|"
    r"(?<![A-Za-z0-9_.])13(?:\.0+)?\s*(?:pips?|puntos?|lotes?|lots?|cuentas?|accounts?|d[ií]as?|days?|meses?|months?|usd|eur|gbp|riesgo|risk|sl|tp)\b"
    r")"
)
BANNED_13_STANDALONE_RE = re.compile(
    r"(?<![A-Za-z0-9_.#$\-])13(?:\.0+)?(?![A-Za-z0-9_%\-])"
)
BANNED_13_VAR_RE = re.compile(
    r"(?i)\b(?:balance|capital|risk|riesgo|sl|stop_?loss|pips?|puntos?|lots?|lotes|days?|dias|accounts?|cuentas|amount|preset_[a-z0-9_]*)\b\s*[:=]\s*['\"]?\$?\s*13(?:,?000)?(?:\.0+)?[Kk%]?['\"]?"
)

# Zero-Blur patterns (run on comment-stripped text)
CSS_BLUR_RE = re.compile(
    r"""(?i)(?:backdropFilter|backdrop-filter|-webkit-backdrop-filter|WebkitBackdropFilter|filter)\s*:\s*(?:['"`])?[^;\n}'"`]*\bblur\s*\("""
)
SVG_BLUR_RE = re.compile(r"<\s*feGaussianBlur\b", re.IGNORECASE)
TAILWIND_BLUR_ATTR_RE = re.compile(
    r"""\b(?:class|className)\s*=\s*(?:\{\s*)?(["'`])([\s\S]*?)\1""",
    re.IGNORECASE,
)
TAILWIND_BLUR_CLASS_RE = re.compile(
    r"(?<![A-Za-z0-9_-])(?:backdrop-)?blur(?!-none\b)(?:-[A-Za-z0-9\[\]]+)?(?![A-Za-z0-9_-])",
    re.IGNORECASE,
)
STANDALONE_TAILWIND_BLUR_RE = re.compile(
    r"(?<![A-Za-z0-9_-])(?:backdrop-)?blur-(?!none\b)(?:xs|sm|md|lg|xl|2xl|3xl|\[[^\]]+\])(?![A-Za-z0-9_-])",
    re.IGNORECASE,
)

# Paths relative to repo root
REQUIRED_STATIC_FILES: tuple[str, ...] = (
    "remotion/src/Root.tsx",
    "remotion/src/theme.ts",
    "remotion/src/compositions/AsTradeCalcReel.tsx",
    "remotion/src/compositions/IntroAnimada.tsx",
    "remotion/src/compositions/OutroAnimada.tsx",
    "remotion/src/components/SceneProblem25D.tsx",
    "remotion/src/components/SceneSolutionSetups25D.tsx",
    "remotion/src/components/SceneRealAppShowcase.tsx",
    "remotion/src/components/SubtitleOverlay.tsx",
    "remotion/src/data/calcReelTimeline.json",
    "scripts/audio/generate_calc_reel_audio.py",
    "scripts/render/capture_calc_reel_screenshots.py",
    "media/video1_assets/music/happy-beats-business-moves-vol-1-by-ende-dot-app.mp3",
)

REQUIRED_CLOUD_FILES: tuple[str, ...] = (
    "scripts/cloud/package_calc_reel_bundle.py",
    "scripts/cloud/remote_runner_calc_reel.py",
    "scripts/cloud/run_colab_render_calc_reel.py",
)

REQUIRED_SCREENSHOTS: tuple[str, ...] = (
    "calc_vertical_stack.png",
    "calc_setups_calculated.png",
    "calc_setups_copied.png",
)

GUARD_VAR_NAME_RE = re.compile(
    r"(?i)^(?:banned|forbidden|prohibited|superstitious|blocklist|blacklist|white_label|phonetic_display_leak.*|leak_.*|guard_.*|validator_.*|.*_leak_patterns?|.*_blocklist|.*_blacklist|.*_banned)$"
)
PHONETIC_RULE_VAR_RE = re.compile(r"(?i)^phonetic_rules.*")


# ---------------------------------------------------------------------------
# Comment-Stripping, Tokenizing & Parsing Helpers (Stdlib Only)
# ---------------------------------------------------------------------------


def strip_ts_comments(text: str) -> str:
    """Strip JS/TS/JSX/CSS comments while preserving strings and line structure."""
    out: list[str] = []
    n = len(text)
    i = 0
    quote: str | None = None

    while i < n:
        ch = text[i]
        nxt = text[i + 1] if i + 1 < n else ""

        if quote is not None:
            out.append(ch)
            if ch == "\\" and i + 1 < n:
                out.append(text[i + 1])
                i += 2
                continue
            if ch == quote:
                quote = None
            i += 1
            continue

        if ch in ("'", '"', "`"):
            quote = ch
            out.append(ch)
            i += 1
            continue

        if ch == "/" and nxt == "*":
            out.append("  ")
            i += 2
            while i < n:
                if text[i] == "*" and i + 1 < n and text[i + 1] == "/":
                    out.append("  ")
                    i += 2
                    break
                out.append("\n" if text[i] == "\n" else " ")
                i += 1
            continue

        if ch == "/" and nxt == "/":
            while i < n and text[i] != "\n":
                out.append(" ")
                i += 1
            continue

        out.append(ch)
        i += 1

    return "".join(out)


def extract_ts_string_literals(stripped_text: str) -> list[tuple[int, str]]:
    """Extract (1-based line, content) for string/template literals in TS/TSX."""
    literals: list[tuple[int, str]] = []
    n = len(stripped_text)
    i = 0
    line = 1
    while i < n:
        ch = stripped_text[i]
        if ch == "\n":
            line += 1
            i += 1
            continue
        if ch in ("'", '"', "`"):
            quote = ch
            start_line = line
            i += 1
            buf: list[str] = []
            while i < n:
                c = stripped_text[i]
                if c == "\n":
                    line += 1
                if c == "\\" and i + 1 < n:
                    buf.append(c)
                    buf.append(stripped_text[i + 1])
                    if stripped_text[i + 1] == "\n":
                        line += 1
                    i += 2
                    continue
                if c == quote:
                    i += 1
                    break
                buf.append(c)
                i += 1
            literals.append((start_line, "".join(buf)))
            continue
        i += 1
    return literals


def extract_jsx_text_nodes(stripped_text: str) -> list[tuple[int, str]]:
    """Extract literal JSX text nodes (>...<) outside attribute quotes."""
    nodes: list[tuple[int, str]] = []
    # Match >text< where text does not contain < or { or }
    for m in re.finditer(r">([^<>{}]+)<", stripped_text):
        txt = m.group(1).strip()
        if txt:
            line = stripped_text.count("\n", 0, m.start()) + 1
            nodes.append((line, txt))
    return nodes


def _unquote_py_string(raw: str) -> str:
    """Extract inner string value from a Python string token."""
    idx = 0
    while idx < len(raw) and raw[idx] in "fFrRuUbB":
        idx += 1
    body = raw[idx:]
    for q in ('"""', "'''", '"', "'"):
        if body.startswith(q) and body.endswith(q) and len(body) >= 2 * len(q):
            return body[len(q) : -len(q)]
    return body


@dataclass
class PyTokenInfo:
    non_comment_code: str
    non_guard_code: str
    non_guard_strings: list[tuple[int, str, str | None]]  # (line, value, context_key)
    phonetic_rule_replacements: list[tuple[int, str]]
    all_non_comment_strings: list[tuple[int, str]]
    string_lists: list[tuple[int, list[str], bool]]  # (line, list_items, is_guard)


def analyze_python_file(text: str) -> PyTokenInfo:
    """Tokenize Python source using stdlib tokenize to separate comments, docstrings, guards, and strings."""
    tokens: list[tokenize.TokenInfo] = []
    try:
        for tok in tokenize.generate_tokens(io.StringIO(text).readline):
            tokens.append(tok)
    except tokenize.TokenError:
        pass

    code_parts: list[str] = []
    non_guard_code_parts: list[str] = []
    non_guard_strings: list[tuple[int, str, str | None]] = []
    phonetic_rule_replacements: list[tuple[int, str]] = []
    all_non_comment_strings: list[tuple[int, str]] = []
    string_lists: list[tuple[int, list[str], bool]] = []

    paren_depth = 0
    guard_assign_depth: int | None = None
    phonetic_rule_depth: int | None = None
    re_call_depth: int | None = None
    bracket_stack: list[tuple[int, list[str], bool]] = []
    current_func_is_validator = False
    validator_func_indent = 0
    current_indent = 0

    fstring_buf: list[str] = []
    fstring_start_line = 1
    fstring_in_guard = False
    fstring_key: str | None = None

    fstring_start_tok = getattr(tokenize, "FSTRING_START", -1)
    fstring_mid_tok = getattr(tokenize, "FSTRING_MIDDLE", -1)
    fstring_end_tok = getattr(tokenize, "FSTRING_END", -1)

    sig_tokens = [
        t
        for t in tokens
        if t.type not in (tokenize.COMMENT, tokenize.NL, tokenize.ENCODING, tokenize.ENDMARKER)
    ]

    for idx, tok in enumerate(sig_tokens):
        ttype = tok.type
        tstr = tok.string

        if ttype == tokenize.INDENT:
            current_indent += 1
        elif ttype == tokenize.DEDENT:
            current_indent = max(0, current_indent - 1)
            if current_func_is_validator and current_indent <= validator_func_indent:
                current_func_is_validator = False

        if ttype not in (tokenize.NEWLINE, tokenize.INDENT, tokenize.DEDENT):
            code_parts.append(tstr)

        prev_tok = sig_tokens[idx - 1] if idx > 0 else None
        prev2_tok = sig_tokens[idx - 2] if idx > 1 else None
        next_tok = sig_tokens[idx + 1] if idx + 1 < len(sig_tokens) else None

        # Track def validate_* / verify_* / check_*
        if (
            ttype == tokenize.NAME
            and tstr == "def"
            and next_tok
            and next_tok.type == tokenize.NAME
            and re.match(r"^(?:validate_|verify_|check_|assert_)", next_tok.string)
        ):
            current_func_is_validator = True
            validator_func_indent = current_indent

        # Detect guard assignment: BANNED_... = ... OR BANNED_...: Type = ...
        if (
            ttype == tokenize.NAME
            and paren_depth == 0
            and next_tok
            and next_tok.string in ("=", ":")
        ):
            if PHONETIC_RULE_VAR_RE.match(tstr):
                phonetic_rule_depth = 0
            elif GUARD_VAR_NAME_RE.match(tstr) or re.search(r"(?i)(?:forbidden|banned|prohibited|superstitious|white_label|leak)", tstr):
                guard_assign_depth = 0

        # Detect re.compile / re.search / re.match / re.sub
        if (
            ttype == tokenize.OP
            and tstr == "("
            and prev_tok
            and prev_tok.type == tokenize.NAME
            and prev_tok.string in ("compile", "search", "match", "fullmatch", "findall", "sub")
            and prev2_tok
            and prev2_tok.string == "."
        ):
            prev3_tok = sig_tokens[idx - 3] if idx > 2 else None
            if prev3_tok and prev3_tok.string == "re":
                re_call_depth = paren_depth

        if ttype == tokenize.OP and tstr in ("(", "[", "{"):
            paren_depth += 1
            if tstr in ("[", "("):
                bracket_stack.append((tok.start[0], [], guard_assign_depth is not None))
        elif ttype == tokenize.OP and tstr in (")", "]", "}"):
            if tstr in ("]", ")") and bracket_stack:
                sline, items, is_g = bracket_stack.pop()
                if len(items) >= 2:
                    string_lists.append((sline, items, is_g))
            paren_depth = max(0, paren_depth - 1)
            if re_call_depth is not None and paren_depth <= re_call_depth:
                re_call_depth = None
        elif ttype == tokenize.NEWLINE and paren_depth == 0:
            guard_assign_depth = None
            phonetic_rule_depth = None

        in_guard = (guard_assign_depth is not None) or (phonetic_rule_depth is not None) or (re_call_depth is not None)

        ctx_key: str | None = None
        if prev_tok and prev_tok.string in (":", "=") and prev2_tok:
            if prev2_tok.type == tokenize.STRING:
                ctx_key = _unquote_py_string(prev2_tok.string)
            elif prev2_tok.type == tokenize.NAME:
                ctx_key = prev2_tok.string
        elif prev_tok and prev_tok.string == "(" and prev2_tok and prev2_tok.type == tokenize.NAME:
            ctx_key = prev2_tok.string

        is_docstring = (
            ttype == tokenize.STRING
            and (prev_tok is None or prev_tok.type in (tokenize.NEWLINE, tokenize.INDENT, tokenize.DEDENT))
            and (next_tok is None or next_tok.type in (tokenize.NEWLINE, tokenize.DEDENT))
        )
        is_validator_msg = current_func_is_validator and ctx_key in (
            "ValueError",
            "RuntimeError",
            "AssertionError",
        )

        skip_from_non_guard = (
            in_guard
            or is_docstring
            or is_validator_msg
            or (ttype in (fstring_mid_tok, fstring_end_tok) and fstring_in_guard)
        )
        if not skip_from_non_guard and ttype not in (tokenize.NEWLINE, tokenize.INDENT, tokenize.DEDENT):
            non_guard_code_parts.append(tstr)

        if ttype == tokenize.STRING:
            val = _unquote_py_string(tstr)
            all_non_comment_strings.append((tok.start[0], val))
            if bracket_stack:
                bracket_stack[-1][1].append(val)
            if phonetic_rule_depth is not None and prev_tok and prev_tok.string == ",":
                phonetic_rule_replacements.append((tok.start[0], val))
            if not in_guard and not is_docstring and not is_validator_msg:
                non_guard_strings.append((tok.start[0], val, ctx_key))
        elif ttype == fstring_start_tok:
            fstring_buf = []
            fstring_start_line = tok.start[0]
            fstring_in_guard = in_guard or is_validator_msg
            fstring_key = ctx_key
        elif ttype == fstring_mid_tok:
            fstring_buf.append(tstr)
        elif ttype == fstring_end_tok:
            val = "".join(fstring_buf)
            all_non_comment_strings.append((fstring_start_line, val))
            if not fstring_in_guard:
                non_guard_strings.append((fstring_start_line, val, fstring_key))
            fstring_buf = []

    return PyTokenInfo(
        non_comment_code=" ".join(code_parts),
        non_guard_code=" ".join(non_guard_code_parts),
        non_guard_strings=non_guard_strings,
        phonetic_rule_replacements=phonetic_rule_replacements,
        all_non_comment_strings=all_non_comment_strings,
        string_lists=string_lists,
    )


def extract_jsx_tags(stripped_text: str, tag_name: str) -> list[str]:
    """Extract balanced `<TagName ... />` or `<TagName ...>` openings respecting quotes and `{...}`."""
    results: list[str] = []
    pattern = re.compile(rf"<{re.escape(tag_name)}\b")
    n = len(stripped_text)
    pos = 0
    while True:
        m = pattern.search(stripped_text, pos)
        if not m:
            break
        i = m.start()
        brace_depth = 0
        quote: str | None = None
        while i < n:
            ch = stripped_text[i]
            if quote is not None:
                if ch == "\\" and i + 1 < n:
                    i += 2
                    continue
                if ch == quote:
                    quote = None
                i += 1
                continue
            if ch in ("'", '"', "`"):
                quote = ch
                i += 1
                continue
            if ch == "{":
                brace_depth += 1
                i += 1
                continue
            if ch == "}":
                brace_depth = max(0, brace_depth - 1)
                i += 1
                continue
            if ch == ">" and brace_depth == 0:
                results.append(stripped_text[m.start() : i + 1])
                i += 1
                break
            i += 1
        pos = i
    return results


def parse_png_header(path: Path) -> tuple[int, int]:
    """Read PNG signature and IHDR width/height using stdlib struct only."""
    with path.open("rb") as fh:
        hdr = fh.read(24)
    if len(hdr) < 24:
        raise ValueError(f"File too small for PNG header ({len(hdr)} bytes)")
    if hdr[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("Invalid PNG magic signature")
    if hdr[12:16] != b"IHDR":
        raise ValueError(f"Missing IHDR chunk (got {hdr[12:16]!r})")
    width, height = struct.unpack(">II", hdr[16:24])
    return width, height


def run_ffprobe(path: Path) -> dict[str, Any]:
    """Run read-only ffprobe JSON inspection."""
    ffprobe_exe = shutil.which("ffprobe")
    if not ffprobe_exe:
        raise FileNotFoundError("ffprobe executable not found in PATH")
    cmd = [
        ffprobe_exe,
        "-v",
        "error",
        "-show_streams",
        "-show_format",
        "-of",
        "json",
        str(path),
    ]
    res = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=30,
    )
    if res.returncode != 0:
        raise RuntimeError(f"ffprobe exited {res.returncode}: {res.stderr.strip()}")
    return json.loads(res.stdout)


def parse_fps(rate_str: str | None) -> float:
    if not rate_str:
        return 0.0
    try:
        return float(Fraction(rate_str))
    except (ValueError, ZeroDivisionError):
        return 0.0


# ---------------------------------------------------------------------------
# Shared Compliance Scanners
# ---------------------------------------------------------------------------


def find_white_label_hits(text: str) -> list[str]:
    normalized = re.sub(r"\s+", " ", text)
    hits: list[str] = []
    for brand, pat in WHITE_LABEL_PATTERNS:
        if pat.search(text) or pat.search(normalized):
            hits.append(brand)
    return hits


def find_phonetic_display_leaks(text: str) -> list[str]:
    normalized = re.sub(r"\s+", " ", text)
    leaks: list[str] = []
    for label, pat in PHONETIC_DISPLAY_LEAK_PATTERNS:
        m = pat.search(text) or pat.search(normalized)
        if m:
            leaks.append(f"{label} ({m.group(0)!r})")
    return leaks


def find_blur_violations(stripped_text: str) -> list[str]:
    hits: list[str] = []
    for m in CSS_BLUR_RE.finditer(stripped_text):
        line = stripped_text.count("\n", 0, m.start()) + 1
        hits.append(f"L{line}: CSS/style blur ({m.group(0).strip()!r})")
    for m in SVG_BLUR_RE.finditer(stripped_text):
        line = stripped_text.count("\n", 0, m.start()) + 1
        hits.append(f"L{line}: SVG <feGaussianBlur>")
    for m in TAILWIND_BLUR_ATTR_RE.finditer(stripped_text):
        cls_val = m.group(2)
        for cm in TAILWIND_BLUR_CLASS_RE.finditer(cls_val):
            line = stripped_text.count("\n", 0, m.start()) + 1
            hits.append(f"L{line}: Tailwind blur class {cm.group(0)!r}")
    for m in STANDALONE_TAILWIND_BLUR_RE.finditer(stripped_text):
        line = stripped_text.count("\n", 0, m.start()) + 1
        hits.append(f"L{line}: Tailwind blur utility {m.group(0)!r}")
    return hits


def _is_non_display_string(val: str) -> bool:
    """Filter out SVG paths, URLs, CSS gradients/units, ISO dates, and hex colors."""
    s = val.strip()
    if not s:
        return True
    if re.match(r"^(?:https?://|audio/|screenshots/|media/|scratch/)", s, re.IGNORECASE):
        return True
    if re.match(r"^#[0-9A-Fa-f]{3,8}$", s):
        return True
    if re.match(r"^[MLHVCSQTAZmlhvcsqtaz0-9.,\s\-]+$", s) and any(c in s for c in "MLHVCSQTAZmlhvcsqtaz"):
        return True
    if re.match(r"^\d{4}-\d{2}-\d{2}(?:[T\s]\d{2}:\d{2}(?::\d{2})?Z?)?$", s):
        return True
    if re.match(r"^(?:linear-gradient|radial-gradient|cubic-bezier|rgba?|hsla?|perspective|rotate|translate|scale)\(", s, re.IGNORECASE):
        return True
    if re.match(r"^\d+(?:\.\d+)?(?:px|rem|em|vh|vw|deg|ms|s|fr)$", s, re.IGNORECASE):
        return True
    return False


def find_banned_numbers_in_ts(stripped_text: str) -> list[str]:
    hits: list[str] = []
    for m in BANNED_666_RE.finditer(stripped_text):
        line = stripped_text.count("\n", 0, m.start()) + 1
        hits.append(f"L{line}: banned '6.66'")

    for m in BANNED_13_TRADING_RE.finditer(stripped_text):
        line = stripped_text.count("\n", 0, m.start()) + 1
        hits.append(f"L{line}: banned trading '13' ({m.group(0)!r})")

    for m in BANNED_13_VAR_RE.finditer(stripped_text):
        line = stripped_text.count("\n", 0, m.start()) + 1
        hits.append(f"L{line}: banned trading variable '13' ({m.group(0)!r})")

    for line, lit in extract_ts_string_literals(stripped_text):
        if _is_non_display_string(lit):
            continue
        # Strip benign CSS units / deg / dates / hex colors inside composite template strings
        cleaned = re.sub(r"#[0-9A-Fa-f]{3,8}", " ", lit)
        cleaned = re.sub(r"\b\d+(?:\.\d+)?(?:px|rem|em|vh|vw|deg|ms)\b", " ", cleaned, flags=re.IGNORECASE)
        cleaned = re.sub(r"\b\d{4}-\d{2}-\d{2}\b", " ", cleaned)
        if BANNED_13_STANDALONE_RE.search(cleaned):
            hits.append(f"L{line}: banned '13' in string literal {lit!r}")

    for line, txt in extract_jsx_text_nodes(stripped_text):
        if BANNED_13_STANDALONE_RE.search(txt):
            hits.append(f"L{line}: banned '13' in JSX text {txt!r}")

    return hits


def find_banned_numbers_in_py(py_info: PyTokenInfo) -> list[str]:
    hits: list[str] = []
    for line, val, _ctx in py_info.non_guard_strings:
        # Allow explicit rule-label mentions like "no 6.66/13" in CLI status logs
        if re.search(r"\bno[\s-]+6\.66\s*/\s*13\b", val, re.IGNORECASE):
            continue
        if BANNED_666_RE.search(val):
            hits.append(f"L{line}: banned '6.66' in {val!r}")
        if _is_non_display_string(val):
            continue
        cleaned = re.sub(r"#[0-9A-Fa-f]{3,8}", " ", val)
        cleaned = re.sub(r"\b\d+(?:\.\d+)?(?:px|rem|em|vh|vw|deg|ms)\b", " ", cleaned, flags=re.IGNORECASE)
        cleaned = re.sub(r"\b\d{4}-\d{2}-\d{2}\b", " ", cleaned)
        if BANNED_13_TRADING_RE.search(val) or BANNED_13_STANDALONE_RE.search(cleaned):
            hits.append(f"L{line}: banned '13' in {val!r}")

    for m in BANNED_666_RE.finditer(py_info.non_guard_code):
        # Ignore the rule-label log mention "no 6.66/13" already filtered above
        ctx_slice = py_info.non_guard_code[max(0, m.start() - 12) : m.end() + 12]
        if re.search(r"\bno[\s-]+6\.66\s*/\s*13\b", ctx_slice, re.IGNORECASE):
            continue
        hits.append(f"code: banned '6.66' ({m.group(0)!r})")
    for m in BANNED_13_VAR_RE.finditer(py_info.non_guard_code):
        hits.append(f"code: banned trading '13' ({m.group(0)!r})")
    return hits


def find_git_push_in_py(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8", errors="replace")
    info = analyze_python_file(text)
    hits: list[str] = []
    for line, val, _ctx in info.non_guard_strings:
        if re.search(r"\bgit\s+push\b", val, re.IGNORECASE):
            hits.append(f"L{line}: 'git push' in string {val!r}")
    for line, items, is_guard in info.string_lists:
        if is_guard:
            continue
        lowered = [x.strip().lower() for x in items]
        for idx in range(len(lowered) - 1):
            if lowered[idx] == "git" and lowered[idx + 1] == "push":
                hits.append(f"L{line}: ['git', 'push'] command list")
    return hits


# ---------------------------------------------------------------------------
# Backing Definitions Readers
# ---------------------------------------------------------------------------


def parse_theme_tokens(theme_path: Path) -> dict[str, int | str]:
    """Read ASTRADE_THEME tokens from remotion/src/theme.ts (comments stripped)."""
    if not theme_path.is_file():
        return {}
    stripped = strip_ts_comments(theme_path.read_text(encoding="utf-8", errors="replace"))
    tokens: dict[str, int | str] = {}
    for key in ("width", "height", "fps", "introDurationFrames", "outroDurationFrames", "safeTop", "safeBottom", "safeSides"):
        m = re.search(rf"\b{key}\s*:\s*(\d+)\b", stripped)
        if m:
            tokens[key] = int(m.group(1))
    for color_key in ("rose", "emerald", "emeraldLight", "emeraldDark", "cyan"):
        m = re.search(rf"\b{color_key}\s*:\s*['\"](#[0-9A-Fa-f]+)['\"]", stripped)
        if m:
            tokens[color_key] = m.group(1).lower()
    return tokens


def load_timeline_json(timeline_path: Path) -> tuple[dict[str, Any] | None, str | None]:
    if not timeline_path.is_file():
        return None, f"Missing file: {timeline_path}"
    try:
        data = json.loads(timeline_path.read_text(encoding="utf-8", errors="replace"))
    except Exception as exc:
        return None, f"Invalid JSON in {timeline_path}: {exc}"
    if not isinstance(data, dict):
        return None, f"{timeline_path} root must be a JSON object"
    return data, None


def resolve_sfx_path(root: Path, sfx_file: str) -> Path | None:
    """Resolve an SFX path relative to root or canonical SFX directories."""
    direct = root / sfx_file
    if direct.is_file() and direct.stat().st_size > 0:
        return direct
    basename = Path(sfx_file).name
    for base_dir in (root / "media/video1_assets/sfx", root / "scratch/short_market_vs_trader/sfx"):
        if base_dir.is_dir():
            for candidate in base_dir.rglob(basename):
                if candidate.is_file() and candidate.stat().st_size > 0:
                    return candidate
    return None


# ---------------------------------------------------------------------------
# Tier 1 Checks (Feature Coverage — --mode static)
# ---------------------------------------------------------------------------


def run_tier1_checks(root: Path) -> list[CheckResult]:
    results: list[CheckResult] = []

    # 1. Required files exist
    missing_files: list[str] = []
    for rel in REQUIRED_STATIC_FILES:
        p = root / rel
        if not p.is_file() or p.stat().st_size <= 0:
            missing_files.append(rel)
    results.append(
        CheckResult(
            tier=1,
            name="Required M1/M2 & base files exist",
            passed=not missing_files,
            code="PASS" if not missing_files else "MISSING_DELIVERABLE",
            message=(
                f"All {len(REQUIRED_STATIC_FILES)} required static files present"
                if not missing_files
                else f"Missing or empty files ({len(missing_files)}): {', '.join(missing_files)}"
            ),
            details=missing_files,
        )
    )

    theme_tokens = parse_theme_tokens(root / "remotion/src/theme.ts")
    timeline, timeline_err = load_timeline_json(root / "remotion/src/data/calcReelTimeline.json")

    # 2. Root.tsx composition registration
    root_tsx = root / "remotion/src/Root.tsx"
    if not root_tsx.is_file():
        results.append(
            CheckResult(1, "Root.tsx composition registration", False, "MISSING_DELIVERABLE", "remotion/src/Root.tsx missing")
        )
    else:
        stripped_root = strip_ts_comments(root_tsx.read_text(encoding="utf-8", errors="replace"))
        comp_blocks = extract_jsx_tags(stripped_root, "Composition")
        by_id: dict[str, str] = {}
        for blk in comp_blocks:
            id_m = re.search(r"""\bid\s*=\s*(?:\{\s*)?['"]([A-Za-z0-9_]+)['"]""", blk)
            if id_m:
                by_id[id_m.group(1)] = blk

        issues: list[str] = []
        for req_id in ("AsTradeIntro", "AsTradeOutro", "AsTradeCalcReel"):
            if req_id not in by_id:
                issues.append(f"Missing <Composition id=\"{req_id}\" />")

        if "AsTradeCalcReel" in by_id:
            calc_blk = by_id["AsTradeCalcReel"]
            if not re.search(r"\bcomponent\s*=\s*\{\s*AsTradeCalcReel\s*\}", calc_blk):
                issues.append("AsTradeCalcReel composition must bind component={AsTradeCalcReel}")

            def _check_dim(prop: str, expected_val: int, theme_key: str, tl_key: str) -> None:
                m = re.search(rf"\b{prop}\s*=\s*\{{?\s*([^}}\s]+)\s*\}}?", calc_blk)
                if not m:
                    issues.append(f"AsTradeCalcReel missing {prop} prop")
                    return
                expr = m.group(1).strip()
                if expr == str(expected_val):
                    return
                if expr in (f"ASTRADE_THEME.video.{theme_key}",):
                    if theme_tokens.get(theme_key) != expected_val:
                        issues.append(f"{expr} backing value in theme.ts is {theme_tokens.get(theme_key)!r}, expected {expected_val}")
                    return
                if expr.endswith(f".{tl_key}"):
                    if not timeline or timeline.get(tl_key) != expected_val:
                        issues.append(f"{expr} backing value in calcReelTimeline.json is {timeline.get(tl_key) if timeline else None!r}, expected {expected_val}")
                    return
                issues.append(f"AsTradeCalcReel {prop}={expr!r} does not resolve to {expected_val}")

            _check_dim("width", 1080, "width", "width")
            _check_dim("height", 1920, "height", "height")
            _check_dim("fps", 30, "fps", "fps")

            dur_m = re.search(r"\bdurationInFrames\s*=\s*\{?\s*([^}\s]+)\s*\}?", calc_blk)
            if not dur_m:
                issues.append("AsTradeCalcReel missing durationInFrames prop")
            else:
                d_expr = dur_m.group(1).strip()
                if d_expr.isdigit():
                    if not (1500 <= int(d_expr) <= 1800):
                        issues.append(f"AsTradeCalcReel durationInFrames={d_expr} outside 1500..1800")
                elif d_expr.endswith(".totalFrames") or d_expr == "totalFrames":
                    if not timeline or not isinstance(timeline.get("totalFrames"), int):
                        issues.append("AsTradeCalcReel durationInFrames references totalFrames, but calcReelTimeline.json totalFrames is missing/invalid")
                else:
                    issues.append(f"Unrecognized durationInFrames expression: {d_expr!r}")

        results.append(
            CheckResult(
                tier=1,
                name="Root.tsx registers AsTradeCalcReel, AsTradeIntro, AsTradeOutro",
                passed=not issues,
                code="PASS" if not issues else "CONTRACT_VIOLATION",
                message="Root.tsx registrations valid (1080x1920, 30fps)" if not issues else "; ".join(issues),
                details=issues,
            )
        )

    # 3. AsTradeCalcReel.tsx composition structure
    reel_tsx = root / "remotion/src/compositions/AsTradeCalcReel.tsx"
    if not reel_tsx.is_file():
        results.append(CheckResult(1, "AsTradeCalcReel.tsx composition contract", False, "MISSING_DELIVERABLE", "AsTradeCalcReel.tsx missing"))
    else:
        stripped = strip_ts_comments(reel_tsx.read_text(encoding="utf-8", errors="replace"))
        issues = []
        series_m = re.search(r"<Series\b[\s\S]*?</Series>", stripped)
        if not series_m:
            issues.append("Must use <Series>...</Series> for continuous act sequencing")
        else:
            series_body = series_m.group(0)
            req_order = [
                "<IntroAnimada",
                "<SceneProblem25D",
                "<SceneSolutionSetups25D",
                "<SceneRealAppShowcase",
                "<OutroAnimada",
            ]
            positions: list[tuple[str, int]] = []
            for tag in req_order:
                idx = series_body.find(tag)
                if idx == -1:
                    issues.append(f"Missing {tag} inside <Series>")
                else:
                    positions.append((tag, idx))
            if len(positions) == len(req_order):
                if [p[0] for p in sorted(positions, key=lambda x: x[1])] != req_order:
                    issues.append("Scene order inside <Series> must be IntroAnimada -> SceneProblem25D -> SceneSolutionSetups25D -> SceneRealAppShowcase -> OutroAnimada")

            seq_tags = extract_jsx_tags(series_body, "Series.Sequence")
            if seq_tags:
                first_seq = seq_tags[0]
                last_seq = seq_tags[-1]
                if not re.search(r"durationInFrames\s*=\s*\{?\s*(?:120|[\w.]*introFrames|[\w.]*introDurationFrames)\s*\}?", first_seq):
                    issues.append(f"First <Series.Sequence> must specify 120f / introFrames (got: {first_seq[:120]})")
                if not re.search(r"durationInFrames\s*=\s*\{?\s*(?:180|[\w.]*outroFrames|[\w.]*outroDurationFrames)\s*\}?", last_seq):
                    issues.append(f"Last <Series.Sequence> must specify 180f / outroFrames (got: {last_seq[:120]})")
            else:
                issues.append("Missing <Series.Sequence> blocks inside <Series>")

        if "<SubtitleOverlay" not in stripped:
            issues.append("Missing <SubtitleOverlay /> layer")
        audio_tags = extract_jsx_tags(stripped, "Audio")
        if not audio_tags:
            issues.append("Missing <Audio ... /> layer")
        else:
            audio_ok = any(
                "audio/master_mix.mp3" in tag
                or ("audioSrc" in tag and timeline and timeline.get("audioSrc") == "audio/master_mix.mp3")
                for tag in audio_tags
            )
            if not audio_ok:
                issues.append("<Audio> must reference audio/master_mix.mp3 (or timeline.audioSrc backed by it)")

        results.append(
            CheckResult(
                tier=1,
                name="AsTradeCalcReel.tsx <Series>, acts, SubtitleOverlay & Audio",
                passed=not issues,
                code="PASS" if not issues else "CONTRACT_VIOLATION",
                message="AsTradeCalcReel.tsx contract verified" if not issues else "; ".join(issues),
                details=issues,
            )
        )

    # 4. SceneProblem25D.tsx contract
    prob_tsx = root / "remotion/src/components/SceneProblem25D.tsx"
    if not prob_tsx.is_file():
        results.append(CheckResult(1, "SceneProblem25D.tsx 2.5D & red SL error contract", False, "MISSING_DELIVERABLE", "SceneProblem25D.tsx missing"))
    else:
        stripped = strip_ts_comments(prob_tsx.read_text(encoding="utf-8", errors="replace"))
        issues = []
        if "perspective" not in stripped.lower():
            issues.append("Missing CSS-3D perspective")
        if not re.search(r"\b(?:rotateX|rotateY|translateZ|preserve-3d)\b", stripped):
            issues.append("Missing 3D transform (rotateX/rotateY/translateZ/preserve-3d)")
        if not re.search(r"<\s*svg\b", stripped, re.IGNORECASE):
            issues.append("Missing inline SVG artwork (<svg>)")
        has_rose = bool(re.search(r"#f43f5e", stripped, re.IGNORECASE)) or (
            "ASTRADE_THEME.colors.rose" in stripped and theme_tokens.get("rose") == "#f43f5e"
        )
        if not has_rose:
            issues.append("Missing #f43f5e (or ASTRADE_THEME.colors.rose) red SL error state")
        results.append(
            CheckResult(
                tier=1,
                name="SceneProblem25D.tsx CSS-3D, SVG & #f43f5e SL error",
                passed=not issues,
                code="PASS" if not issues else "CONTRACT_VIOLATION",
                message="SceneProblem25D.tsx contract verified" if not issues else "; ".join(issues),
                details=issues,
            )
        )

    # 5. SceneSolutionSetups25D.tsx contract
    sol_tsx = root / "remotion/src/components/SceneSolutionSetups25D.tsx"
    if not sol_tsx.is_file():
        results.append(CheckResult(1, "SceneSolutionSetups25D.tsx contract", False, "MISSING_DELIVERABLE", "SceneSolutionSetups25D.tsx missing"))
    else:
        stripped = strip_ts_comments(sol_tsx.read_text(encoding="utf-8", errors="replace"))
        issues = []
        has_emerald = bool(re.search(r"#10b981", stripped, re.IGNORECASE)) or (
            "ASTRADE_THEME.colors.emerald" in stripped and theme_tokens.get("emerald") == "#10b981"
        )
        has_cyan = bool(re.search(r"#06b6d4", stripped, re.IGNORECASE)) or (
            "ASTRADE_THEME.colors.cyan" in stripped and theme_tokens.get("cyan") == "#06b6d4"
        )
        if not (has_emerald and has_cyan):
            issues.append("Must use emerald (#10b981) and cyan (#06b6d4) palette")

        balances = {
            m.group(1).upper().replace(",", "")
            for m in re.finditer(r"(?:\$\s*|balance\s*[:=]\s*['\"]?\$?\s*)((?:10|15|25|50|100|200)(?:,\d{3}|000|[Kk]))\b", stripped)
        }
        if len(balances) < 2:
            issues.append(f"Expected multiple realistic account balances ($10K..$200K), found: {sorted(balances)}")

        for grp_label, grp_pat in (
            ("Forex Majors", r"Forex\s+Majors"),
            ("Forex Crosses", r"Forex\s+Crosses"),
            ("Metales", r"Metales"),
            ("Índices", r"[ÍI]ndices"),
        ):
            if not re.search(grp_pat, stripped, re.IGNORECASE):
                issues.append(f"Missing real asset group '{grp_label}'")

        results.append(
            CheckResult(
                tier=1,
                name="SceneSolutionSetups25D.tsx palette, balances & asset groups",
                passed=not issues,
                code="PASS" if not issues else "CONTRACT_VIOLATION",
                message="SceneSolutionSetups25D.tsx contract verified" if not issues else "; ".join(issues),
                details=issues,
            )
        )

    # 6. SceneRealAppShowcase.tsx contract
    show_tsx = root / "remotion/src/components/SceneRealAppShowcase.tsx"
    if not show_tsx.is_file():
        results.append(CheckResult(1, "SceneRealAppShowcase.tsx contract", False, "MISSING_DELIVERABLE", "SceneRealAppShowcase.tsx missing"))
    else:
        stripped = strip_ts_comments(show_tsx.read_text(encoding="utf-8", errors="replace"))
        missing_refs = [png for png in REQUIRED_SCREENSHOTS if png not in stripped]
        results.append(
            CheckResult(
                tier=1,
                name="SceneRealAppShowcase.tsx references all 3 screenshots",
                passed=not missing_refs,
                code="PASS" if not missing_refs else "CONTRACT_VIOLATION",
                message=(
                    "All 3 contract screenshot paths referenced"
                    if not missing_refs
                    else f"Missing screenshot references: {', '.join(missing_refs)}"
                ),
                details=missing_refs,
            )
        )

    # 7. generate_calc_reel_audio.py contract
    audio_py = root / "scripts/audio/generate_calc_reel_audio.py"
    if not audio_py.is_file():
        results.append(CheckResult(1, "generate_calc_reel_audio.py contract", False, "MISSING_DELIVERABLE", "generate_calc_reel_audio.py missing"))
    else:
        audio_info = analyze_python_file(audio_py.read_text(encoding="utf-8", errors="replace"))
        nc_text = audio_info.non_comment_code
        issues = []
        if "es-MX-JorgeNeural" not in nc_text:
            issues.append("Missing voice 'es-MX-JorgeNeural'")
        if "sidechaincompress" not in nc_text:
            issues.append("Missing 'sidechaincompress' BGM ducking filter")
        if "happy-beats-business-moves-vol-1-by-ende-dot-app.mp3" not in nc_text:
            issues.append("Missing BGM 'happy-beats-business-moves-vol-1-by-ende-dot-app.mp3'")
        if "loudnorm" not in nc_text or not re.search(r"-15(?:\.0)?\b", nc_text):
            issues.append("Missing -15 LUFS / loudnorm target")

        results.append(
            CheckResult(
                tier=1,
                name="generate_calc_reel_audio.py voice, ducking, BGM & -15 LUFS",
                passed=not issues,
                code="PASS" if not issues else "CONTRACT_VIOLATION",
                message="generate_calc_reel_audio.py contract verified" if not issues else "; ".join(issues),
                details=issues,
            )
        )

    # 8. capture_calc_reel_screenshots.py contract
    cap_py = root / "scripts/render/capture_calc_reel_screenshots.py"
    if not cap_py.is_file():
        results.append(CheckResult(1, "capture_calc_reel_screenshots.py contract", False, "MISSING_DELIVERABLE", "capture_calc_reel_screenshots.py missing"))
    else:
        cap_info = analyze_python_file(cap_py.read_text(encoding="utf-8", errors="replace"))
        nc_text = cap_info.non_comment_code
        issues = []
        for png in REQUIRED_SCREENSHOTS:
            if png not in nc_text:
                issues.append(f"Missing screenshot target {png}")
        if "#saveSetupModal" not in nc_text or "#goldPipsModal" not in nc_text:
            issues.append("Must explicitly hide #saveSetupModal and #goldPipsModal")
        if not re.search(r"backdrop-filter\s*:\s*none", nc_text, re.IGNORECASE):
            issues.append("Must disable backdrop-filter (backdrop-filter: none)")
        if "open.er-api.com" not in nc_text:
            issues.append("Must mock open.er-api.com exchange rates for offline determinism")
        if "calcTheme" not in nc_text or not re.search(r"""['"]dark['"]""", nc_text):
            issues.append("Must configure dark theme (calcTheme = 'dark')")
        results.append(
            CheckResult(
                tier=1,
                name="capture_calc_reel_screenshots.py captures, modal hiding, no-blur & mock FX",
                passed=not issues,
                code="PASS" if not issues else "CONTRACT_VIOLATION",
                message="capture_calc_reel_screenshots.py contract verified" if not issues else "; ".join(issues),
                details=issues,
            )
        )

    # 9. Zero-Blur compliance scan across remotion/src/ and capture_calc_reel_screenshots.py
    blur_violations: list[str] = []
    remotion_src = root / "remotion/src"
    if remotion_src.is_dir():
        for fpath in sorted(remotion_src.rglob("*")):
            if fpath.is_file() and fpath.suffix in (".ts", ".tsx", ".css"):
                stripped = strip_ts_comments(fpath.read_text(encoding="utf-8", errors="replace"))
                for hit in find_blur_violations(stripped):
                    blur_violations.append(f"{fpath.relative_to(root).as_posix()}: {hit}")
    if cap_py.is_file():
        cap_info = analyze_python_file(cap_py.read_text(encoding="utf-8", errors="replace"))
        for line, val, _ctx in cap_info.non_guard_strings:
            for hit in find_blur_violations(val):
                blur_violations.append(f"scripts/render/capture_calc_reel_screenshots.py:L{line}: {hit}")
    results.append(
        CheckResult(
            tier=1,
            name="Zero-Blur standard (comment-stripped remotion/src & capture script)",
            passed=not blur_violations,
            code="PASS" if not blur_violations else "ZERO_BLUR_VIOLATION",
            message="Zero-Blur verified across all scoped files" if not blur_violations else "; ".join(blur_violations),
            details=blur_violations,
        )
    )

    # 10. Strict Marca Blanca (12-brand check)
    wl_violations: list[str] = []
    if remotion_src.is_dir():
        for fpath in sorted(remotion_src.rglob("*")):
            if fpath.is_file() and fpath.suffix in (".ts", ".tsx", ".css", ".json"):
                raw = fpath.read_text(encoding="utf-8", errors="replace")
                scan_txt = strip_ts_comments(raw) if fpath.suffix != ".json" else raw
                hits = find_white_label_hits(scan_txt)
                if hits:
                    wl_violations.append(f"{fpath.relative_to(root).as_posix()}: {', '.join(hits)}")
    for py_path in (audio_py, cap_py):
        if py_path.is_file():
            info = analyze_python_file(py_path.read_text(encoding="utf-8", errors="replace"))
            for line, val, _ctx in info.non_guard_strings:
                hits = find_white_label_hits(val)
                if hits:
                    wl_violations.append(f"{py_path.relative_to(root).as_posix()}:L{line}: {', '.join(hits)}")
    results.append(
        CheckResult(
            tier=1,
            name="Strict Marca Blanca (12-brand white-label guard)",
            passed=not wl_violations,
            code="PASS" if not wl_violations else "WHITE_LABEL_VIOLATION",
            message="White-label clean across remotion/src, timeline & M1 copy" if not wl_violations else "; ".join(wl_violations),
            details=wl_violations,
        )
    )

    # 11. Dual-Phonetic TTS vs Clean Display separation
    phonetic_issues: list[str] = []
    if timeline is not None:
        subs = timeline.get("subtitles")
        if isinstance(subs, list):
            for idx, cue in enumerate(subs):
                if not isinstance(cue, dict):
                    continue
                txt = str(cue.get("text") or "")
                leaks = find_phonetic_display_leaks(txt)
                if leaks:
                    phonetic_issues.append(f"calcReelTimeline.json subtitles[{idx}].text: {', '.join(leaks)}")
                words = cue.get("words")
                if isinstance(words, list):
                    for w_idx, w in enumerate(words):
                        if isinstance(w, dict):
                            wtxt = str(w.get("text") or "")
                            wleaks = find_phonetic_display_leaks(wtxt)
                            if wleaks:
                                phonetic_issues.append(
                                    f"calcReelTimeline.json subtitles[{idx}].words[{w_idx}]: {', '.join(wleaks)}"
                                )
    if remotion_src.is_dir():
        for fpath in sorted(remotion_src.rglob("*.tsx")):
            stripped = strip_ts_comments(fpath.read_text(encoding="utf-8", errors="replace"))
            for line, lit in extract_ts_string_literals(stripped):
                leaks = find_phonetic_display_leaks(lit)
                if leaks:
                    phonetic_issues.append(f"{fpath.relative_to(root).as_posix()}:L{line}: {', '.join(leaks)}")
            for line, jtxt in extract_jsx_text_nodes(stripped):
                leaks = find_phonetic_display_leaks(jtxt)
                if leaks:
                    phonetic_issues.append(f"{fpath.relative_to(root).as_posix()}:L{line} JSX: {', '.join(leaks)}")

    if audio_py.is_file():
        audio_info = analyze_python_file(audio_py.read_text(encoding="utf-8", errors="replace"))
        tts_corpus_parts: list[str] = [val for _ln, val in audio_info.phonetic_rule_replacements]
        tts_payload_keys = {"tts", "tts_text", "tts_input", "tts_input_text", "voice_text", "narration_tts", "phonetic_text", "Communicate"}
        for line, val, ctx_key in audio_info.non_guard_strings:
            tts_corpus_parts.append(val)
            # Reject collision spellings anywhere in non-guard strings
            if re.search(_BL + r"as[\s-]+tréid" + _BR, val, re.IGNORECASE):
                phonetic_issues.append(f"generate_calc_reel_audio.py:L{line}: forbidden 'As Tréid' collision in {val!r}")
            # If explicitly tagged as TTS payload string, ensure no unadapted raw English leaks
            if ctx_key in tts_payload_keys and "{" not in val:
                for label, pat in TTS_UNADAPTED_PATTERNS:
                    m = pat.search(val)
                    if m:
                        phonetic_issues.append(
                            f"generate_calc_reel_audio.py:L{line} ({ctx_key}): unadapted {label} ({m.group(0)!r}) in TTS payload"
                        )
        joined_audio_strings = " ".join(tts_corpus_parts)
        for req_tok in ("tréider", "stóp-los", "As Trade"):
            if not re.search(_BL + re.escape(req_tok).replace(r"\ ", r"\s+") + _BR, joined_audio_strings):
                phonetic_issues.append(f"generate_calc_reel_audio.py missing R2 phonetic token {req_tok!r} in TTS strings")

    results.append(
        CheckResult(
            tier=1,
            name="Dual-Phonetic TTS vs Clean Display orthography",
            passed=not phonetic_issues,
            code="PASS" if not phonetic_issues else "PHONETIC_VIOLATION",
            message="Clean display & R2 TTS phonetics verified" if not phonetic_issues else "; ".join(phonetic_issues),
            details=phonetic_issues,
        )
    )

    # 12. Banned numbers (6.66, 13)
    num_issues: list[str] = []
    if remotion_src.is_dir():
        for fpath in sorted(remotion_src.rglob("*")):
            if fpath.is_file() and fpath.suffix in (".ts", ".tsx", ".css"):
                stripped = strip_ts_comments(fpath.read_text(encoding="utf-8", errors="replace"))
                for hit in find_banned_numbers_in_ts(stripped):
                    num_issues.append(f"{fpath.relative_to(root).as_posix()}: {hit}")
    if timeline is not None:
        raw_tl = json.dumps(timeline, ensure_ascii=False)
        if BANNED_666_RE.search(raw_tl):
            num_issues.append("calcReelTimeline.json: banned '6.66'")
        for idx, cue in enumerate(timeline.get("subtitles") or []):
            if isinstance(cue, dict):
                txt = str(cue.get("text") or "")
                if BANNED_13_STANDALONE_RE.search(txt) or BANNED_13_TRADING_RE.search(txt):
                    num_issues.append(f"calcReelTimeline.json subtitles[{idx}].text: banned '13' in {txt!r}")
                for w_idx, w in enumerate(cue.get("words") or []):
                    if isinstance(w, dict):
                        wtxt = str(w.get("text") or "")
                        if BANNED_13_STANDALONE_RE.search(wtxt):
                            num_issues.append(f"calcReelTimeline.json subtitles[{idx}].words[{w_idx}]: banned '13' in {wtxt!r}")
    for py_path in (audio_py, cap_py):
        if py_path.is_file():
            info = analyze_python_file(py_path.read_text(encoding="utf-8", errors="replace"))
            for hit in find_banned_numbers_in_py(info):
                num_issues.append(f"{py_path.relative_to(root).as_posix()}: {hit}")

    results.append(
        CheckResult(
            tier=1,
            name="Banned numbers guard (zero '6.66' or trading/display '13')",
            passed=not num_issues,
            code="PASS" if not num_issues else "BANNED_NUMBER_VIOLATION",
            message="No banned numbers (6.66 / 13) found" if not num_issues else "; ".join(num_issues),
            details=num_issues,
        )
    )

    return results


# ---------------------------------------------------------------------------
# Tier 2 Checks (Boundary & Corner Cases — static + full)
# ---------------------------------------------------------------------------


def run_tier2_checks(root: Path, mode: str) -> list[CheckResult]:
    results: list[CheckResult] = []
    timeline_path = root / "remotion/src/data/calcReelTimeline.json"
    timeline, timeline_err = load_timeline_json(timeline_path)

    # 1. calcReelTimeline.json schema, timing bounds & non-overlapping subtitles
    if timeline is None:
        results.append(
            CheckResult(
                tier=2,
                name="calcReelTimeline.json schema & timing bounds",
                passed=False,
                code="MISSING_DELIVERABLE" if not timeline_path.is_file() else "TIMING_INVARIANT",
                message=timeline_err or "Cannot load calcReelTimeline.json",
            )
        )
    else:
        issues: list[str] = []
        if timeline.get("fps") != 30:
            issues.append(f"fps={timeline.get('fps')!r} != 30")
        if timeline.get("width") != 1080 or timeline.get("height") != 1920:
            issues.append(f"dimensions={timeline.get('width')}x{timeline.get('height')} != 1080x1920")
        if timeline.get("introFrames") != 120:
            issues.append(f"introFrames={timeline.get('introFrames')!r} != 120")
        if timeline.get("outroFrames") != 180:
            issues.append(f"outroFrames={timeline.get('outroFrames')!r} != 180")
        if timeline.get("audioSrc") != "audio/master_mix.mp3":
            issues.append(f"audioSrc={timeline.get('audioSrc')!r} != 'audio/master_mix.mp3'")

        total_frames = timeline.get("totalFrames")
        dur_sec = timeline.get("durationSeconds")
        if not isinstance(total_frames, int) or not (1500 <= total_frames <= 1800):
            issues.append(f"totalFrames={total_frames!r} outside [1500, 1800]")
        if not isinstance(dur_sec, (int, float)) or not (50.0 <= float(dur_sec) <= 60.0):
            issues.append(f"durationSeconds={dur_sec!r} outside [50.0, 60.0]")
        if isinstance(total_frames, int) and isinstance(dur_sec, (int, float)):
            if abs(float(dur_sec) - total_frames / 30.0) > 0.05:
                issues.append(f"durationSeconds={dur_sec} != totalFrames/30 ({total_frames / 30.0:.3f})")

        acts = timeline.get("acts")
        if not isinstance(acts, dict):
            issues.append("acts must be an object")
        else:
            prob = acts.get("problem")
            sol = acts.get("solution")
            show = acts.get("showcase")
            if not (isinstance(prob, dict) and isinstance(sol, dict) and isinstance(show, dict)):
                issues.append("acts must define 'problem', 'solution', and 'showcase'")
            else:
                p_start = prob.get("startFrame")
                p_dur = prob.get("durationFrames")
                p_err = prob.get("errorLocalFrame")
                s_start = sol.get("startFrame")
                s_dur = sol.get("durationFrames")
                s_calc = sol.get("calcLocalFrame")
                sh_start = show.get("startFrame")
                sh_dur = show.get("durationFrames")

                if p_start != 120:
                    issues.append(f"acts.problem.startFrame={p_start!r} != 120")
                if not isinstance(p_dur, int) or p_dur <= 0:
                    issues.append(f"acts.problem.durationFrames={p_dur!r} must be > 0")
                elif not isinstance(p_err, int) or not (0 < p_err < p_dur):
                    issues.append(f"acts.problem.errorLocalFrame={p_err!r} not in (0, {p_dur})")

                if isinstance(p_start, int) and isinstance(p_dur, int) and s_start != p_start + p_dur:
                    issues.append(f"acts.solution.startFrame={s_start!r} != {p_start + p_dur}")
                if not isinstance(s_dur, int) or s_dur <= 0:
                    issues.append(f"acts.solution.durationFrames={s_dur!r} must be > 0")
                elif not isinstance(s_calc, int) or not (0 < s_calc < s_dur):
                    issues.append(f"acts.solution.calcLocalFrame={s_calc!r} not in (0, {s_dur})")

                if isinstance(s_start, int) and isinstance(s_dur, int) and sh_start != s_start + s_dur:
                    issues.append(f"acts.showcase.startFrame={sh_start!r} != {s_start + s_dur}")
                if not isinstance(sh_dur, int) or sh_dur <= 0:
                    issues.append(f"acts.showcase.durationFrames={sh_dur!r} must be > 0")
                if (
                    isinstance(sh_start, int)
                    and isinstance(sh_dur, int)
                    and isinstance(total_frames, int)
                    and sh_start + sh_dur + 180 != total_frames
                ):
                    issues.append(
                        f"acts.showcase end ({sh_start + sh_dur}) + 180 != totalFrames ({total_frames})"
                    )

        subs = timeline.get("subtitles")
        if not isinstance(subs, list) or not subs:
            issues.append("subtitles must be a non-empty array")
        elif isinstance(total_frames, int):
            body_end = total_frames - 180
            prev_end = 120
            for idx, cue in enumerate(subs):
                if not isinstance(cue, dict):
                    issues.append(f"subtitles[{idx}] must be an object")
                    continue
                cs = cue.get("startFrame")
                ce = cue.get("endFrame")
                txt = cue.get("text")
                if not isinstance(txt, str) or not txt.strip():
                    issues.append(f"subtitles[{idx}] empty text")
                if not isinstance(cs, int) or not isinstance(ce, int):
                    issues.append(f"subtitles[{idx}] startFrame/endFrame must be ints")
                    continue
                if not (120 <= cs < ce <= body_end):
                    issues.append(f"subtitles[{idx}] [{cs}, {ce}] out of body bounds [120, {body_end}]")
                if cs < prev_end:
                    issues.append(f"subtitles[{idx}] startFrame={cs} overlaps previous endFrame={prev_end}")
                prev_end = ce

        results.append(
            CheckResult(
                tier=2,
                name="calcReelTimeline.json schema, contiguous acts & subtitle bounds",
                passed=not issues,
                code="PASS" if not issues else "TIMING_INVARIANT",
                message="Timeline schema and frame bounds verified" if not issues else "; ".join(issues),
                details=issues,
            )
        )

    # 2. Safe-zone constants in theme.ts and placement in SubtitleOverlay.tsx
    theme_tokens = parse_theme_tokens(root / "remotion/src/theme.ts")
    sub_tsx = root / "remotion/src/components/SubtitleOverlay.tsx"
    sz_issues: list[str] = []

    for key, floor in (("safeTop", 285), ("safeBottom", 400), ("safeSides", 90)):
        val = theme_tokens.get(key)
        if not isinstance(val, int) or val < floor:
            sz_issues.append(f"theme.ts {key}={val!r} < {floor}")

    if not sub_tsx.is_file():
        sz_issues.append("SubtitleOverlay.tsx missing")
    else:
        stripped = strip_ts_comments(sub_tsx.read_text(encoding="utf-8", errors="replace"))
        # Vertical safe-zone check
        bottom_vals = [int(m.group(1)) for m in re.finditer(r"\bbottom\s*:\s*(\d+)\b", stripped)]
        top_vals = [int(m.group(1)) for m in re.finditer(r"\btop\s*:\s*(\d+)\b", stripped)]
        uses_theme_bottom = bool(re.search(r"safeBottom", stripped))
        for b in bottom_vals:
            if b < 400:
                sz_issues.append(f"SubtitleOverlay.tsx bottom={b} violates safeBottom >= 400")
        for t in top_vals:
            if t < 285 or t > 1520:
                sz_issues.append(f"SubtitleOverlay.tsx top={t} outside IG safe band [285, 1520]")
        if not (uses_theme_bottom or any(b >= 400 for b in bottom_vals) or any(1280 <= t <= 1520 for t in top_vals)):
            sz_issues.append("SubtitleOverlay.tsx lacks explicit IG Reels safe-zone vertical placement (bottom >= 400 / y: 1280..1520)")

        # Horizontal safe-zone check
        uses_theme_sides = bool(re.search(r"safeSides", stripped))
        side_vals = [
            int(m.group(1))
            for m in re.finditer(r"\b(?:left|right|paddingLeft|paddingRight|paddingHorizontal)\s*:\s*(\d+)\b", stripped)
        ]
        width_vals = [int(m.group(1)) for m in re.finditer(r"\b(?:maxWidth|width)\s*:\s*(\d+)\b", stripped)]
        for sv in side_vals:
            if sv < 90:
                sz_issues.append(f"SubtitleOverlay.tsx horizontal margin/padding {sv} < 90")
        for wv in width_vals:
            if wv > 900:
                sz_issues.append(f"SubtitleOverlay.tsx width/maxWidth {wv} > 900 (violates safeSides >= 90)")
        if not (uses_theme_sides or any(sv >= 90 for sv in side_vals) or any(0 < wv <= 900 for wv in width_vals)):
            sz_issues.append("SubtitleOverlay.tsx lacks horizontal safe-zone constraint (safeSides >= 90 or maxWidth <= 900)")

    results.append(
        CheckResult(
            tier=2,
            name="IG Reels safe-zone constants & SubtitleOverlay placement",
            passed=not sz_issues,
            code="PASS" if not sz_issues else "SAFE_ZONE_VIOLATION",
            message="IG Reels safe-zone bounds (285/400/90) verified" if not sz_issues else "; ".join(sz_issues),
            details=sz_issues,
        )
    )

    # 3. --mode full: ffprobe on final MP4
    if mode == "full":
        mp4_path = root / "content/deliverables/videos/AsTrade_IG_CalcReel_ES.mp4"
        if not mp4_path.is_file():
            results.append(
                CheckResult(2, "Final MP4 stream specs (ffprobe)", False, "MISSING_DELIVERABLE", f"Missing MP4: {mp4_path}")
            )
        else:
            try:
                info = run_ffprobe(mp4_path)
                streams = info.get("streams", [])
                fmt = info.get("format", {})
                v_stream = next((s for s in streams if s.get("codec_type") == "video"), None)
                a_stream = next((s for s in streams if s.get("codec_type") == "audio"), None)
                mp4_issues: list[str] = []

                if not v_stream:
                    mp4_issues.append("Missing video stream")
                else:
                    if v_stream.get("width") != 1080 or v_stream.get("height") != 1920:
                        mp4_issues.append(f"Resolution {v_stream.get('width')}x{v_stream.get('height')} != 1080x1920")
                    fps = parse_fps(v_stream.get("r_frame_rate") or v_stream.get("avg_frame_rate"))
                    if not (29.5 <= fps <= 30.5):
                        mp4_issues.append(f"FPS={fps:.3f} outside 29.5..30.5")
                    if v_stream.get("codec_name") != "h264":
                        mp4_issues.append(f"Video codec={v_stream.get('codec_name')!r} != 'h264'")
                    if v_stream.get("pix_fmt") != "yuv420p":
                        mp4_issues.append(f"pix_fmt={v_stream.get('pix_fmt')!r} != 'yuv420p'")

                if not a_stream:
                    mp4_issues.append("Missing audio stream")
                else:
                    if a_stream.get("codec_name") != "aac":
                        mp4_issues.append(f"Audio codec={a_stream.get('codec_name')!r} != 'aac'")
                    if a_stream.get("channels") != 2:
                        mp4_issues.append(f"Audio channels={a_stream.get('channels')!r} != 2")
                    sr = int(a_stream.get("sample_rate") or 0)
                    if sr != 48000:
                        mp4_issues.append(f"Audio sample_rate={sr} != 48000")

                dur = float(fmt.get("duration") or 0.0)
                if not (50.0 <= dur <= 60.0):
                    mp4_issues.append(f"MP4 duration={dur:.3f}s outside [50.0, 60.0]")
                if timeline and isinstance(timeline.get("totalFrames"), int):
                    expected_dur = timeline["totalFrames"] / 30.0
                    if abs(dur - expected_dur) > 0.25:
                        mp4_issues.append(f"MP4 duration={dur:.3f}s differs from timeline {expected_dur:.3f}s by >0.25s")

                results.append(
                    CheckResult(
                        tier=2,
                        name="Final MP4 stream & duration specs (ffprobe)",
                        passed=not mp4_issues,
                        code="PASS" if not mp4_issues else "INVALID_MEDIA",
                        message=(
                            f"MP4 1080x1920 30fps h264/yuv420p + aac 48kHz stereo ({dur:.2f}s) verified"
                            if not mp4_issues
                            else "; ".join(mp4_issues)
                        ),
                        details=mp4_issues,
                    )
                )
            except FileNotFoundError as exc:
                results.append(CheckResult(2, "Final MP4 stream specs (ffprobe)", False, "MISSING_DELIVERABLE", str(exc)))
            except Exception as exc:
                results.append(CheckResult(2, "Final MP4 stream specs (ffprobe)", False, "INVALID_MEDIA", str(exc)))

    return results


# ---------------------------------------------------------------------------
# Tier 3 Checks (Cross-Feature Combinations — static + full)
# ---------------------------------------------------------------------------


def run_tier3_checks(root: Path, mode: str) -> list[CheckResult]:
    results: list[CheckResult] = []
    timeline, timeline_err = load_timeline_json(root / "remotion/src/data/calcReelTimeline.json")

    # 1. Word-level subtitle monotonicity & reconstruction
    if timeline is None:
        results.append(
            CheckResult(3, "Subtitle word-level sync & reconstruction", False, "TIMING_INVARIANT", timeline_err or "Missing calcReelTimeline.json")
        )
    else:
        w_issues: list[str] = []
        subs = timeline.get("subtitles")
        if not isinstance(subs, list) or not subs:
            w_issues.append("subtitles array missing or empty")
        else:
            for idx, cue in enumerate(subs):
                if not isinstance(cue, dict):
                    continue
                cs = cue.get("startFrame")
                ce = cue.get("endFrame")
                text = str(cue.get("text") or "")
                words = cue.get("words")
                if not isinstance(words, list) or not words:
                    w_issues.append(f"subtitles[{idx}] missing non-empty words array")
                    continue
                if not isinstance(cs, int) or not isinstance(ce, int):
                    continue
                prev_w_end = cs
                joined: list[str] = []
                for w_idx, w in enumerate(words):
                    if not isinstance(w, dict):
                        w_issues.append(f"subtitles[{idx}].words[{w_idx}] not object")
                        continue
                    wt = w.get("text")
                    ws = w.get("startFrame")
                    we = w.get("endFrame")
                    if not isinstance(wt, str) or not wt.strip():
                        w_issues.append(f"subtitles[{idx}].words[{w_idx}] empty text")
                        continue
                    joined.append(wt.strip())
                    if not isinstance(ws, int) or not isinstance(we, int):
                        w_issues.append(f"subtitles[{idx}].words[{w_idx}] non-int startFrame/endFrame")
                        continue
                    if not (cs <= ws < we <= ce):
                        w_issues.append(
                            f"subtitles[{idx}].words[{w_idx}] [{ws}, {we}] outside cue [{cs}, {ce}]"
                        )
                    if ws < prev_w_end:
                        w_issues.append(
                            f"subtitles[{idx}].words[{w_idx}] startFrame={ws} overlaps previous endFrame={prev_w_end}"
                        )
                    prev_w_end = we
                if " ".join(joined) != " ".join(text.split()):
                    w_issues.append(
                        f"subtitles[{idx}] words join {' '.join(joined)!r} != cue.text {' '.join(text.split())!r}"
                    )

        results.append(
            CheckResult(
                tier=3,
                name="Subtitle words monotonic, bounded & reconstruct cue.text",
                passed=not w_issues,
                code="PASS" if not w_issues else "SYNC_VIOLATION",
                message="Word-level subtitle synchronization verified" if not w_issues else "; ".join(w_issues),
                details=w_issues,
            )
        )

    # 2. SFX cues exist on disk & align with visual act/event frames
    if timeline is None:
        results.append(CheckResult(3, "SFX asset existence & event cue sync", False, "SYNC_VIOLATION", timeline_err or "Missing calcReelTimeline.json"))
    else:
        sfx_issues: list[str] = []
        sfx_cues = timeline.get("sfxCues")
        total_frames = timeline.get("totalFrames")
        acts = timeline.get("acts")
        if not isinstance(sfx_cues, list) or not sfx_cues:
            sfx_issues.append("sfxCues must be a non-empty array")
        elif isinstance(total_frames, int):
            body_end = total_frames - 180
            by_id: dict[str, int] = {}
            for idx, sc in enumerate(sfx_cues):
                if not isinstance(sc, dict):
                    sfx_issues.append(f"sfxCues[{idx}] must be an object")
                    continue
                sid = sc.get("id")
                sframe = sc.get("frame")
                sfile = sc.get("file")
                if not isinstance(sid, str) or not sid.strip():
                    sfx_issues.append(f"sfxCues[{idx}] missing id")
                if not isinstance(sframe, int) or not (120 <= sframe < body_end):
                    sfx_issues.append(f"sfxCues[{idx}] ({sid}) frame={sframe!r} outside [120, {body_end})")
                elif isinstance(sid, str):
                    by_id[sid] = sframe
                if not isinstance(sfile, str) or not sfile.strip():
                    sfx_issues.append(f"sfxCues[{idx}] ({sid}) missing file")
                elif resolve_sfx_path(root, sfile) is None:
                    sfx_issues.append(f"sfxCues[{idx}] ({sid}) SFX file not found on disk: {sfile}")

            if isinstance(acts, dict):
                prob = acts.get("problem") or {}
                sol = acts.get("solution") or {}
                if isinstance(prob.get("startFrame"), int) and isinstance(prob.get("errorLocalFrame"), int):
                    expected_err = prob["startFrame"] + prob["errorLocalFrame"]
                    if "sl_error_impact" not in by_id:
                        sfx_issues.append("Missing required sfxCues entry 'sl_error_impact'")
                    elif abs(by_id["sl_error_impact"] - expected_err) > 15:
                        sfx_issues.append(
                            f"sl_error_impact frame={by_id['sl_error_impact']} misaligned (>15f) with error frame {expected_err}"
                        )
                if isinstance(sol.get("startFrame"), int):
                    expected_trans = sol["startFrame"]
                    if "astrade_transition" not in by_id:
                        sfx_issues.append("Missing required sfxCues entry 'astrade_transition'")
                    elif abs(by_id["astrade_transition"] - expected_trans) > 15:
                        sfx_issues.append(
                            f"astrade_transition frame={by_id['astrade_transition']} misaligned (>15f) with solution start {expected_trans}"
                        )
                if isinstance(sol.get("startFrame"), int) and isinstance(sol.get("calcLocalFrame"), int):
                    expected_calc = sol["startFrame"] + sol["calcLocalFrame"]
                    if "setups_calc" not in by_id:
                        sfx_issues.append("Missing required sfxCues entry 'setups_calc'")
                    elif abs(by_id["setups_calc"] - expected_calc) > 15:
                        sfx_issues.append(
                            f"setups_calc frame={by_id['setups_calc']} misaligned (>15f) with calc frame {expected_calc}"
                        )

        results.append(
            CheckResult(
                tier=3,
                name="SFX cues exist on disk & align with visual events (<=15f)",
                passed=not sfx_issues,
                code="PASS" if not sfx_issues else "SYNC_VIOLATION",
                message="SFX assets and event alignments verified" if not sfx_issues else "; ".join(sfx_issues),
                details=sfx_issues,
            )
        )

    # 3. Zero git push across scripts/{audio,render,cloud}/*calc_reel*.py
    git_hits: list[str] = []
    for sub in ("scripts/audio", "scripts/render", "scripts/cloud"):
        sdir = root / sub
        if sdir.is_dir():
            for p in sorted(sdir.glob("*calc_reel*.py")):
                for hit in find_git_push_in_py(p):
                    git_hits.append(f"{p.relative_to(root).as_posix()}: {hit}")
    results.append(
        CheckResult(
            tier=3,
            name="Zero 'git push' invocations in calc_reel pipeline scripts",
            passed=not git_hits,
            code="PASS" if not git_hits else "GIT_SAFETY_VIOLATION",
            message="Zero git push invocations found" if not git_hits else "; ".join(git_hits),
            details=git_hits,
        )
    )

    # 4. --mode full: master_mix.mp3 ffprobe + duration sync
    if mode == "full":
        mix_path = root / "remotion/public/audio/master_mix.mp3"
        if not mix_path.is_file():
            results.append(CheckResult(3, "master_mix.mp3 ffprobe & timeline sync", False, "MISSING_DELIVERABLE", f"Missing audio mix: {mix_path}"))
        else:
            try:
                info = run_ffprobe(mix_path)
                streams = info.get("streams", [])
                fmt = info.get("format", {})
                a_stream = next((s for s in streams if s.get("codec_type") == "audio"), None)
                mix_issues: list[str] = []
                if not a_stream:
                    mix_issues.append("No audio stream in master_mix.mp3")
                else:
                    if a_stream.get("codec_name") != "mp3":
                        mix_issues.append(f"codec={a_stream.get('codec_name')!r} != 'mp3'")
                    if a_stream.get("channels") != 2:
                        mix_issues.append(f"channels={a_stream.get('channels')!r} != 2")
                    sr = int(a_stream.get("sample_rate") or 0)
                    if sr != 48000:
                        mix_issues.append(f"sample_rate={sr} != 48000")
                mp3_dur = float(fmt.get("duration") or 0.0)
                if timeline and isinstance(timeline.get("totalFrames"), int):
                    expected = timeline["totalFrames"] / 30.0
                    if abs(mp3_dur - expected) > 0.2:
                        mix_issues.append(f"master_mix.mp3 duration={mp3_dur:.3f}s differs from {expected:.3f}s by >0.2s")

                results.append(
                    CheckResult(
                        tier=3,
                        name="master_mix.mp3 stereo 48kHz & duration sync (<=0.2s)",
                        passed=not mix_issues,
                        code="PASS" if not mix_issues else "SYNC_VIOLATION",
                        message=f"master_mix.mp3 ({mp3_dur:.2f}s, mp3 stereo 48kHz) verified" if not mix_issues else "; ".join(mix_issues),
                        details=mix_issues,
                    )
                )
            except FileNotFoundError as exc:
                results.append(CheckResult(3, "master_mix.mp3 ffprobe & timeline sync", False, "MISSING_DELIVERABLE", str(exc)))
            except Exception as exc:
                results.append(CheckResult(3, "master_mix.mp3 ffprobe & timeline sync", False, "INVALID_MEDIA", str(exc)))

    return results


# ---------------------------------------------------------------------------
# Tier 4 Checks (Real-World Deliverable Validation — --mode full)
# ---------------------------------------------------------------------------


def run_tier4_checks(
    root: Path,
    min_still_bytes: int,
    min_screenshot_bytes: int,
    min_audio_bytes: int,
    min_mp4_bytes: int,
) -> list[CheckResult]:
    results: list[CheckResult] = []

    # 1. M3 cloud pipeline scripts exist & zero git push
    missing_cloud = [rel for rel in REQUIRED_CLOUD_FILES if not (root / rel).is_file() or (root / rel).stat().st_size <= 0]
    cloud_git_hits: list[str] = []
    for rel in REQUIRED_CLOUD_FILES:
        p = root / rel
        if p.is_file():
            for hit in find_git_push_in_py(p):
                cloud_git_hits.append(f"{rel}: {hit}")
    results.append(
        CheckResult(
            tier=4,
            name="M3 Colab cloud pipeline scripts exist (zero git push)",
            passed=not missing_cloud and not cloud_git_hits,
            code=(
                "PASS"
                if (not missing_cloud and not cloud_git_hits)
                else ("MISSING_DELIVERABLE" if missing_cloud else "GIT_SAFETY_VIOLATION")
            ),
            message=(
                "All 3 M3 Colab scripts present and git-safe"
                if (not missing_cloud and not cloud_git_hits)
                else "; ".join(missing_cloud + cloud_git_hits)
            ),
            details=missing_cloud + cloud_git_hits,
        )
    )

    # 2. Fresh master_mix.mp3 & MP4 byte-size thresholds
    mix_path = root / "remotion/public/audio/master_mix.mp3"
    mp4_path = root / "content/deliverables/videos/AsTrade_IG_CalcReel_ES.mp4"
    size_issues: list[str] = []
    if not mix_path.is_file():
        size_issues.append("Missing remotion/public/audio/master_mix.mp3")
    elif mix_path.stat().st_size < min_audio_bytes:
        size_issues.append(f"master_mix.mp3 size {mix_path.stat().st_size} < {min_audio_bytes}")

    if not mp4_path.is_file():
        size_issues.append("Missing content/deliverables/videos/AsTrade_IG_CalcReel_ES.mp4")
    elif mp4_path.stat().st_size < min_mp4_bytes:
        size_issues.append(f"AsTrade_IG_CalcReel_ES.mp4 size {mp4_path.stat().st_size} < {min_mp4_bytes}")

    results.append(
        CheckResult(
            tier=4,
            name="Deliverable audio & MP4 size thresholds",
            passed=not size_issues,
            code="PASS" if not size_issues else ("MISSING_DELIVERABLE" if any("Missing" in s for s in size_issues) else "INVALID_MEDIA"),
            message="Audio mix and final MP4 meet minimum byte thresholds" if not size_issues else "; ".join(size_issues),
            details=size_issues,
        )
    )

    # 3. Fresh @2x screenshots AND/OR downloaded QA audit stills
    screenshots_dir = root / "remotion/public/screenshots"
    stills_dir = root / "content/deliverables/videos/audit_frames_calc_reel"
    has_ss_dir = screenshots_dir.is_dir()
    has_stills_dir = stills_dir.is_dir()
    visual_issues: list[str] = []

    if not has_ss_dir and not has_stills_dir:
        visual_issues.append(
            "Neither remotion/public/screenshots/ nor content/deliverables/videos/audit_frames_calc_reel/ exists"
        )
    else:
        if has_ss_dir:
            for name in REQUIRED_SCREENSHOTS:
                p = screenshots_dir / name
                if not p.is_file():
                    visual_issues.append(f"Missing screenshot remotion/public/screenshots/{name}")
                    continue
                sz = p.stat().st_size
                if sz < min_screenshot_bytes:
                    visual_issues.append(f"{name} size {sz} < {min_screenshot_bytes}")
                try:
                    w, h = parse_png_header(p)
                    if w < 1000 or h < 600:
                        visual_issues.append(f"{name} @2x dimensions {w}x{h} below 1000x600")
                except ValueError as exc:
                    visual_issues.append(f"{name} invalid PNG: {exc}")

        if has_stills_dir:
            pngs = sorted(stills_dir.glob("*.png"))
            if len(pngs) < 5:
                visual_issues.append(
                    f"audit_frames_calc_reel/ has {len(pngs)} PNG(s); require >= 5 covering all acts"
                )
            for p in pngs:
                sz = p.stat().st_size
                if sz < min_still_bytes:
                    visual_issues.append(f"{p.name} size {sz} < {min_still_bytes}")
                try:
                    w, h = parse_png_header(p)
                    if (w, h) != (1080, 1920):
                        visual_issues.append(f"{p.name} dimensions {w}x{h} != 1080x1920")
                except ValueError as exc:
                    visual_issues.append(f"{p.name} invalid PNG: {exc}")

    results.append(
        CheckResult(
            tier=4,
            name="Fresh @2x screenshots & QA audit stills (PNG IHDR)",
            passed=not visual_issues,
            code="PASS" if not visual_issues else ("MISSING_DELIVERABLE" if not has_ss_dir and not has_stills_dir else "INVALID_MEDIA"),
            message="Screenshots and/or QA audit stills PNG IHDR verified" if not visual_issues else "; ".join(visual_issues),
            details=visual_issues,
        )
    )

    # 4. CHANGELOG.md top entry & white-label compliance
    changelog_path = root / "CHANGELOG.md"
    cl_issues: list[str] = []
    cl_code = "PASS"
    if not changelog_path.is_file():
        cl_issues.append("CHANGELOG.md missing")
        cl_code = "CHANGELOG_MISSING"
    else:
        cl_text = changelog_path.read_text(encoding="utf-8", errors="replace")
        headings = list(re.finditer(r"(?m)^##\s+\[[^\]]+\].*$", cl_text))
        if not headings:
            cl_issues.append("CHANGELOG.md has no version entry headings")
            cl_code = "CHANGELOG_MISSING"
        else:
            start = headings[0].start()
            end = headings[1].start() if len(headings) > 1 else len(cl_text)
            top_section = cl_text[start:end]
            has_version = bool(re.search(r"\bv3\.9\.3[2-9]\b|\bv3\.9\.[4-9]\d\b|\bv[4-9]\.", top_section))
            has_reel_ref = ("AsTradeCalcReel" in top_section) or ("AsTrade_IG_CalcReel_ES.mp4" in top_section)
            if not (has_version or has_reel_ref):
                cl_issues.append(
                    f"Top CHANGELOG.md heading ({headings[0].group(0).strip()!r}) does not document v3.9.32+ or AsTradeCalcReel"
                )
                cl_code = "CHANGELOG_MISSING"
            wl_hits = find_white_label_hits(top_section)
            if wl_hits:
                cl_issues.append(f"Top CHANGELOG.md section has white-label violations: {', '.join(wl_hits)}")
                cl_code = "WHITE_LABEL_VIOLATION"

    results.append(
        CheckResult(
            tier=4,
            name="CHANGELOG.md top version entry & white-label compliance",
            passed=not cl_issues,
            code=cl_code,
            message="CHANGELOG.md top entry verified" if not cl_issues else "; ".join(cl_issues),
            details=cl_issues,
        )
    )

    return results


# ---------------------------------------------------------------------------
# Runner & CLI
# ---------------------------------------------------------------------------


def run_suite(
    root: Path,
    mode: str,
    min_still_bytes: int,
    min_screenshot_bytes: int,
    min_audio_bytes: int,
    min_mp4_bytes: int,
) -> list[CheckResult]:
    results: list[CheckResult] = []
    results.extend(run_tier1_checks(root))
    results.extend(run_tier2_checks(root, mode))
    results.extend(run_tier3_checks(root, mode))
    if mode == "full":
        results.extend(
            run_tier4_checks(
                root=root,
                min_still_bytes=min_still_bytes,
                min_screenshot_bytes=min_screenshot_bytes,
                min_audio_bytes=min_audio_bytes,
                min_mp4_bytes=min_mp4_bytes,
            )
        )
    return results


def build_arg_parser() -> argparse.ArgumentParser:
    default_root = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(
        description="Opaque-box E2E verification suite for AsTradeCalcReel (Tiers 1-4)."
    )
    parser.add_argument(
        "--mode",
        choices=("static", "full"),
        required=True,
        help="Verification depth: 'static' (pre-render source/manifest) or 'full' (post-Colab media/deliverables).",
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=default_root,
        help=f"Workspace root directory (default: {default_root})",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit machine-readable JSON report.",
    )
    parser.add_argument(
        "--min-still-bytes",
        type=int,
        default=20_000,
        help="Minimum byte size per QA audit still PNG in --mode full (default: 20000).",
    )
    parser.add_argument(
        "--min-screenshot-bytes",
        type=int,
        default=20_000,
        help="Minimum byte size per @2x calculator screenshot PNG in --mode full (default: 20000).",
    )
    parser.add_argument(
        "--min-audio-bytes",
        type=int,
        default=50_000,
        help="Minimum byte size for master_mix.mp3 in --mode full (default: 50000).",
    )
    parser.add_argument(
        "--min-mp4-bytes",
        type=int,
        default=500_000,
        help="Minimum byte size for AsTrade_IG_CalcReel_ES.mp4 in --mode full (default: 500000).",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")

    args = build_arg_parser().parse_args(argv)
    root = args.root.resolve()
    results = run_suite(
        root=root,
        mode=args.mode,
        min_still_bytes=args.min_still_bytes,
        min_screenshot_bytes=args.min_screenshot_bytes,
        min_audio_bytes=args.min_audio_bytes,
        min_mp4_bytes=args.min_mp4_bytes,
    )

    passed_count = sum(1 for r in results if r.passed)
    failed_count = len(results) - passed_count
    all_passed = failed_count == 0

    if args.json:
        payload = {
            "mode": args.mode,
            "root": str(root),
            "passed": all_passed,
            "summary": {
                "total": len(results),
                "passed": passed_count,
                "failed": failed_count,
            },
            "checks": [
                {
                    "tier": r.tier,
                    "name": r.name,
                    "passed": r.passed,
                    "code": r.code,
                    "message": r.message,
                    "details": r.details,
                }
                for r in results
            ],
        }
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    else:
        print("=" * 72)
        print(f"AsTradeCalcReel E2E Verification (--mode {args.mode}) | root: {root}")
        print("=" * 72)
        current_tier = None
        for r in results:
            if r.tier != current_tier:
                current_tier = r.tier
                print(f"\n--- Tier {current_tier} ---")
            tag = "[PASS]" if r.passed else f"[FAIL:{r.code}]"
            print(f"  {tag} {r.name}: {r.message}")
        print("\n" + "-" * 72)
        print(f"Summary: {passed_count}/{len(results)} passed, {failed_count} failed")
        print("-" * 72)

    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
