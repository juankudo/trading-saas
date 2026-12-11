#!/usr/bin/env python3
"""Generate Spanish Edge TTS narration, FFmpeg sidechain-ducked BGM + SFX mix,
and frame-synced timeline manifest for the AsTrade Calculator 2.5D Instagram Reel.

Outputs (when executed without --check / --dry-run-manifest):
- remotion/public/audio/master_mix.mp3 (48 kHz stereo, -15 LUFS)
- remotion/src/data/calcReelTimeline.json

Safe local verification modes (zero edge-tts / ffmpeg / ffprobe calls):
- python scripts/audio/generate_calc_reel_audio.py --check
- python scripts/audio/generate_calc_reel_audio.py --dry-run-manifest --manifest-out /tmp/calcReelTimeline.json
"""

from __future__ import annotations

import argparse
import asyncio
from dataclasses import dataclass
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from typing import Any, Dict, List, Optional, Sequence, Tuple

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_AUDIO_OUT = REPO_ROOT / "remotion" / "public" / "audio" / "master_mix.mp3"
DEFAULT_MANIFEST_OUT = REPO_ROOT / "remotion" / "src" / "data" / "calcReelTimeline.json"
DEFAULT_SCRATCH_DIR = REPO_ROOT / "scratch" / "calc_reel" / "audio"

VOICE_ES = "es-MX-JorgeNeural"
RATE_ES = "+10%"
PITCH_ES = "+0Hz"
VOLUME_ES = "+0%"

FPS = 30
WIDTH = 1080
HEIGHT = 1920
INTRO_FRAMES = 120   # 4.0s (AsTradeIntro)
OUTRO_FRAMES = 180   # 6.0s (AsTradeOutro)
MIN_TOTAL_FRAMES = 1500  # 50.0s
MAX_TOTAL_FRAMES = 1800  # 60.0s
MIN_BODY_SECONDS = (MIN_TOTAL_FRAMES - INTRO_FRAMES - OUTRO_FRAMES) / FPS  # 40.0s
MAX_BODY_SECONDS = (MAX_TOTAL_FRAMES - INTRO_FRAMES - OUTRO_FRAMES) / FPS  # 50.0s

BGM_REL = "media/video1_assets/music/happy-beats-business-moves-vol-1-by-ende-dot-app.mp3"

SFX_ASSETS: Dict[str, str] = {
    "typing_1": "media/video1_assets/sfx/keyboard/keypress-001.wav",
    "sl_error_impact": "scratch/short_market_vs_trader/sfx/impactPunch_heavy_000.ogg",
    "astrade_transition": "scratch/short_market_vs_trader/sfx/impactBell_heavy_000.ogg",
    "setups_calc": "media/video1_assets/sfx/ui/switch30.ogg",
    "copy_click": "media/video1_assets/sfx/ui/click1.ogg",
}

SFX_GAIN_MULT: Dict[str, float] = {
    "typing_1": 0.80,
    "sl_error_impact": 1.35,
    "astrade_transition": 1.15,
    "setups_calc": 1.10,
    "copy_click": 1.10,
}

# Spanish-aware letter boundaries
_B_L = r"(?<![a-zA-ZáéíóúüñÁÉÍÓÚÜÑ])"
_B_R = r"(?![a-zA-ZáéíóúüñÁÉÍÓÚÜÑ])"

PHONETIC_RULES_ES: List[Tuple[str, str]] = [
    # 1. Domain & Brand protection first
    (r"(?i)(?:https?://)?astradehub\.com\b", "__BRAND_URL__"),
    (r"(?i)\bastradehub\s+punto\s+com\b", "__BRAND_URL__"),
    (r"(?i)\bAs\s+Trade\s+j[oó]b\s+punto\s+com\b", "__BRAND_URL__"),
    (r"(?i)\bAs[\s-]*Trade\b", "__BRAND_NAME__"),
    (r"(?i)\bAs[\s-]*Tr[eé]id\b", "__BRAND_NAME__"),

    # 2. Realistic account balance tokens ($10K..$200K)
    (r"(?i)\$10K\b", "diez mil dólares"),
    (r"(?i)\$15K\b", "quince mil dólares"),
    (r"(?i)\$25K\b", "veinticinco mil dólares"),
    (r"(?i)\$50K\b", "cincuenta mil dólares"),
    (r"(?i)\$100K\b", "cien mil dólares"),
    (r"(?i)\$200K\b", "doscientos mil dólares"),

    # 3. Asset groups & compound technical trading terms
    (r"(?i)\bForex[\s-]+Majors\b", "Fórex Méiyors"),
    (r"(?i)\bForex[\s-]+Crosses\b", "Fórex Cróses"),
    (r"(?i)\bStop[\s-]+Loss\b", "stóp-los"),
    (r"(?i)\bSt[oó]p\s+Los\b", "stóp-los"),
    (r"(?i)\bEst[oó]p[\s-]+Los\b", "stóp-los"),
    (r"(?i)\bTake[\s-]+Profit\b", "téik-prófit"),
    (r"(?i)\bT[eé]ik\s+Pr[oó]fit\b", "téik-prófit"),
    (r"(?i)\bDrawdown\b", "dróudaun"),
    (r"(?i)\bProp[\s-]+Firms\b", "próp firms"),
    (r"(?i)\bProp[\s-]+Firm\b", "próp firm"),

    # 4. Single-word trading terms (plurals BEFORE singulars)
    (r"(?i)\bTraders\b", "tréiders"),
    (r"(?i)\bTrader\b", "tréider"),
    (r"(?i)\bTrading\b", "tréiding"),
    (r"(?i)\bSetups\b", "sétaps"),
    (r"(?i)\bSetup\b", "sétap"),
    (r"(?i)\bTrades\b", "tréids"),
    (r"(?i)\bTrade\b", "tréid"),

    # 5. Acronyms
    (r"(?i)\bFull[\s-]+TP\b", "Full Té Pé"),
    (r"\bTP\b", "Té Pé"),
    (r"\bSL\b", "Ese Ele"),
    (r"\bBE\b", "Bé E"),
]

FORBIDDEN_ES_TTS_PATTERNS: List[Tuple[str, str]] = [
    ("trader/traders", rf"{_B_L}traders?{_B_R}"),
    ("trading/overtrading", rf"{_B_L}(?:over)?trading{_B_R}"),
    ("drawdown", rf"{_B_L}drawdown{_B_R}"),
    ("stop loss (unadapted)", rf"{_B_L}stop[\s-]*loss?{_B_R}"),
    (
        "stóp los / estóp los (missing hyphen or wrong prefix)",
        rf"{_B_L}(?:st[oó]p\s+loss?|est[oó]p[\s-]*loss?){_B_R}",
    ),
    (
        "take profit / téik prófit (unadapted or missing hyphen)",
        rf"{_B_L}(?:take[\s-]*profit|t[eé]ik\s+pr[oó]fit){_B_R}",
    ),
    ("setup/setups (unadapted)", rf"{_B_L}setups?{_B_R}"),
    ("As Tréid (forbidden brand pronunciation)", rf"{_B_L}as[\s-]*tréid{_B_R}"),
    ("AsTrade (unadapted brand)", rf"{_B_L}astrade{_B_R}"),
    ("astradehub.com (unadapted URL)", r"astradehub\.com"),
    ("Forex Majors/Crosses (unadapted)", rf"{_B_L}forex[\s-]+(?:majors|crosses){_B_R}"),
    ("prop firm/firms (unadapted)", rf"{_B_L}prop[\s-]*firms?{_B_R}"),
    ("unadapted trade/trades (not As Trade)", rf"(?<!\bas\s){_B_L}trades?{_B_R}"),
    ("raw $XK balance token", r"\$(?:10|15|25|50|100|200)K\b"),
]

PHONETIC_DISPLAY_LEAK_PATTERNS: List[Tuple[str, str]] = [
    ("tréider/tréiders", rf"{_B_L}tréiders?{_B_R}"),
    ("tréiding", rf"{_B_L}tréiding{_B_R}"),
    ("dróudaun", rf"{_B_L}dróudaun{_B_R}"),
    ("stóp-los", rf"{_B_L}(?:stóp[\s-]*los|stóp[\s-]+loss?|estóp[\s-]*los){_B_R}"),
    ("téik-prófit", rf"{_B_L}(?:téik[\s-]*pr[oó]fit|take[\s-]*prófit){_B_R}"),
    ("sétap/sétaps", rf"{_B_L}sétaps?{_B_R}"),
    ("jób", rf"{_B_L}jób{_B_R}"),
    ("As-Treid", rf"{_B_L}as[\s-]*treid{_B_R}"),
    ("As Trade (spaced phonetic brand)", rf"{_B_L}As\s+Trade{_B_R}"),
    ("Fórex", rf"{_B_L}fórex{_B_R}"),
    ("Méiyors", rf"{_B_L}méiyors{_B_R}"),
    ("Cróses", rf"{_B_L}cróses{_B_R}"),
    ("próp firm", rf"{_B_L}pr[oó]p[\s-]*firms?{_B_R}"),
    ("Ese Ele", rf"{_B_L}Ese\s+Ele{_B_R}"),
    ("Té Pé", rf"{_B_L}Té\s+Pé{_B_R}"),
]

BANNED_WHITE_LABEL_PATTERNS: List[Tuple[str, str]] = [
    ("FTMO", rf"{_B_L}ftmo{_B_R}"),
    ("FundedNext", r"funded\s*next"),
    ("MyForexFunds", r"my\s*forex\s*funds"),
    ("The Funded Trader", r"the\s*funded\s*trader"),
    ("Topstep", r"top\s*step"),
    ("Apex", rf"{_B_L}apex{_B_R}"),
    ("Funding Pips", r"funding\s*pips"),
    ("E8 Funding", r"e8\s*funding"),
    ("MFF", rf"{_B_L}mff{_B_R}"),
]

SUPERSTITIOUS_NUMBER_PATTERNS: List[Tuple[str, str]] = [
    ("6.66", r"(?<!\d)6[.,]66(?!\d)"),
    ("13", r"(?<!\d)13(?!\d)"),
]


@dataclass(frozen=True)
class ScriptSegment:
    id: str
    act: str
    raw_text: str
    subtitle_chunks: Tuple[str, ...]
    pre_gap: float
    post_gap: float


SCRIPT_SEGMENTS: Tuple[ScriptSegment, ...] = (
    ScriptSegment(
        id="prob_1",
        act="problem",
        raw_text="Calcular lotaje a mano en páginas externas con varias cuentas te hace perder dinero.",
        subtitle_chunks=(
            "Calcular lotaje a mano en páginas externas",
            "con varias cuentas te hace perder dinero.",
        ),
        pre_gap=0.20,
        post_gap=0.20,
    ),
    ScriptSegment(
        id="prob_2",
        act="problem",
        raw_text="Cambiar entre diez mil, cincuenta mil y cien mil dólares bajo presión dispara fallos.",
        subtitle_chunks=(
            "Cambiar entre diez mil, cincuenta mil",
            "y cien mil dólares bajo presión dispara fallos.",
        ),
        pre_gap=0.00,
        post_gap=0.20,
    ),
    ScriptSegment(
        id="prob_3",
        act="problem",
        raw_text="Un dígito mal en tu Stop Loss pone la pantalla en rojo y arriesga tu cuenta.",
        subtitle_chunks=(
            "Un dígito mal en tu Stop Loss",
            "pone la pantalla en rojo y arriesga tu cuenta.",
        ),
        pre_gap=0.00,
        post_gap=0.65,
    ),
    ScriptSegment(
        id="sol_1",
        act="solution",
        raw_text="Con los setups de la calculadora de AsTrade, olvídate del cálculo manual para siempre.",
        subtitle_chunks=(
            "Con los setups de la calculadora de AsTrade,",
            "olvídate del cálculo manual para siempre.",
        ),
        pre_gap=0.25,
        post_gap=0.20,
    ),
    ScriptSegment(
        id="sol_2",
        act="solution",
        raw_text="Guarda cuentas de $10K a $200K por grupo: Forex Majors, Forex Crosses, Metales e Índices.",
        subtitle_chunks=(
            "Guarda cuentas de $10K a $200K por grupo:",
            "Forex Majors, Forex Crosses, Metales e Índices.",
        ),
        pre_gap=0.00,
        post_gap=0.20,
    ),
    ScriptSegment(
        id="sol_3",
        act="solution",
        raw_text="Ingresas tu Stop Loss una sola vez y calculas todos tus lotes al instante.",
        subtitle_chunks=(
            "Ingresas tu Stop Loss una sola vez",
            "y calculas todos tus lotes al instante.",
        ),
        pre_gap=0.00,
        post_gap=0.45,
    ),
    ScriptSegment(
        id="show_1",
        act="showcase",
        raw_text="Así se ve la calculadora real de AsTrade: cada balance y par con precisión exacta.",
        subtitle_chunks=(
            "Así se ve la calculadora real de AsTrade:",
            "cada balance y par con precisión exacta.",
        ),
        pre_gap=0.25,
        post_gap=0.20,
    ),
    ScriptSegment(
        id="show_2",
        act="showcase",
        raw_text="Copia tu lotaje en un clic y pruébala gratis en astradehub.com.",
        subtitle_chunks=(
            "Copia tu lotaje en un clic",
            "y pruébala gratis en astradehub.com.",
        ),
        pre_gap=0.00,
        post_gap=0.55,
    ),
)


def to_phonetic_spanish(text: str) -> str:
    """Normalize clean Spanish+English trading copy into phonetic Spanish for es-MX-JorgeNeural."""
    if not text:
        return ""
    res = text
    for pat, rep in PHONETIC_RULES_ES:
        res = re.sub(pat, rep, res)
    res = res.replace("__BRAND_URL__", "As Trade jób punto com")
    res = res.replace("__BRAND_NAME__", "As Trade")
    return re.sub(r"\s+", " ", res).strip()


def validate_white_label(text: str) -> None:
    """Raise ValueError if any banned third-party prop firm name appears in text."""
    if not text:
        return
    violations: List[str] = []
    for label, pat in BANNED_WHITE_LABEL_PATTERNS:
        m = re.search(pat, text, flags=re.IGNORECASE)
        if m:
            violations.append(f"{label} ({m.group(0)!r})")
    if violations:
        raise ValueError("White-label violation detected: " + "; ".join(violations))


def validate_no_superstitious_numbers(text: str) -> None:
    """Raise ValueError if forbidden numbers (6.66 or 13) appear in text."""
    if not text:
        return
    hits: List[str] = []
    for label, pat in SUPERSTITIOUS_NUMBER_PATTERNS:
        m = re.search(pat, text)
        if m:
            hits.append(f"{label} ({m.group(0)!r})")
    if hits:
        raise ValueError("Forbidden number detected (6.66 / 13): " + "; ".join(hits))


def validate_es_tts_phonetics(text: str) -> None:
    """Validate normalized TTS input text: zero unadapted English terms, white-label, or 6.66/13."""
    if not text or not text.strip():
        raise ValueError("Empty TTS text is not allowed.")
    leaks: List[str] = []
    for label, pat in FORBIDDEN_ES_TTS_PATTERNS:
        m = re.search(pat, text, flags=re.IGNORECASE)
        if m:
            leaks.append(f"{label}: {m.group(0)!r}")
    if leaks:
        raise ValueError("ES TTS phonetic leak detected: " + "; ".join(leaks))
    validate_white_label(text)
    validate_no_superstitious_numbers(text)


def validate_clean_display_text(text: str) -> None:
    """Validate on-screen subtitle text: clean orthography, zero phonetic leaks, white-label, no 6.66/13."""
    if not text or not text.strip():
        raise ValueError("Empty display text is not allowed.")
    leaks: List[str] = []
    for label, pat in PHONETIC_DISPLAY_LEAK_PATTERNS:
        m = re.search(pat, text, flags=re.IGNORECASE)
        if m:
            leaks.append(f"{label}: {m.group(0)!r}")
    if leaks:
        raise ValueError(
            "Phonetic token leaked into clean display subtitle text: " + "; ".join(leaks)
        )
    validate_white_label(text)
    validate_no_superstitious_numbers(text)


def verify_required_assets(repo_root: Path) -> None:
    """Verify BGM and all 5 SFX assets exist on disk and are non-empty."""
    required = [BGM_REL, *SFX_ASSETS.values()]
    missing: List[str] = []
    for rel in required:
        p = repo_root / rel
        if not p.is_file() or p.stat().st_size <= 0:
            missing.append(str(p))
    if missing:
        raise FileNotFoundError("Missing or empty required audio asset(s): " + ", ".join(missing))


def validate_script_definitions() -> List[Dict[str, Any]]:
    """Validate all 4-act script segments for alignment, phonetics, display orthography, white-label, and numbers."""
    validated: List[Dict[str, Any]] = []
    for seg in SCRIPT_SEGMENTS:
        joined_chunks = " ".join(seg.subtitle_chunks).strip()
        if joined_chunks != seg.raw_text.strip():
            raise ValueError(
                f"Segment {seg.id}: subtitle_chunks do not reconstruct raw_text: "
                f"{joined_chunks!r} != {seg.raw_text!r}"
            )
        validate_clean_display_text(seg.raw_text)
        for chunk in seg.subtitle_chunks:
            validate_clean_display_text(chunk)

        tts_text = to_phonetic_spanish(seg.raw_text)
        validate_es_tts_phonetics(tts_text)

        validated.append(
            {
                "id": seg.id,
                "act": seg.act,
                "raw_text": seg.raw_text,
                "subtitle_chunks": list(seg.subtitle_chunks),
                "tts_text": tts_text,
                "pre_gap": seg.pre_gap,
                "post_gap": seg.post_gap,
            }
        )
    return validated


def estimate_segment_duration_sec(tts_text: str) -> float:
    """Deterministic speech duration estimate for --dry-run-manifest (no network/ffprobe)."""
    return round(max(2.2, len(tts_text) / 16.0), 3)


def get_audio_duration_ffprobe(file_path: Path) -> float:
    """Measure exact audio duration in seconds via ffprobe."""
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        "format=duration",
        "-of",
        "default=noprint_wrappers=1:nokey=1",
        str(file_path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return float(res.stdout.strip())


async def synthesize_segment_edge_tts(
    tts_text: str,
    out_mp3: Path,
    max_attempts: int = 4,
) -> Tuple[float, List[Tuple[int, int]]]:
    """Synthesize a single segment with es-MX-JorgeNeural + WordBoundary events and ffprobe duration."""
    import edge_tts  # Lazy import so --check and --dry-run-manifest run without edge-tts

    last_err: Optional[Exception] = None
    for attempt in range(1, max_attempts + 1):
        try:
            communicate = edge_tts.Communicate(
                tts_text,
                VOICE_ES,
                rate=RATE_ES,
                volume=VOLUME_ES,
                pitch=PITCH_ES,
                boundary="WordBoundary",
            )
            audio_chunks = bytearray()
            word_spans_ms: List[Tuple[int, int]] = []
            async for chunk in communicate.stream():
                ctype = chunk.get("type")
                if ctype == "audio":
                    audio_chunks.extend(chunk["data"])
                elif ctype == "WordBoundary":
                    off_ms = int(chunk["offset"] / 10_000)
                    dur_ms = int(chunk["duration"] / 10_000)
                    word_spans_ms.append((off_ms, max(off_ms + 1, off_ms + dur_ms)))

            if not audio_chunks:
                raise RuntimeError("Edge TTS returned empty audio stream.")

            out_mp3.parent.mkdir(parents=True, exist_ok=True)
            out_mp3.write_bytes(bytes(audio_chunks))
            dur_sec = get_audio_duration_ffprobe(out_mp3)
            if dur_sec <= 0:
                raise RuntimeError(f"Invalid measured duration {dur_sec} for {out_mp3}")
            return dur_sec, word_spans_ms
        except Exception as exc:
            last_err = exc
            if attempt < max_attempts:
                await asyncio.sleep(1.2 * attempt)
    raise RuntimeError(f"Edge TTS failed after {max_attempts} attempts: {last_err}")


def apply_duration_guard(
    seg_records: List[Dict[str, Any]],
) -> None:
    """Adjust inter-act/inter-segment gaps if body duration falls outside [40.0s, 50.0s]."""
    def calc_body() -> float:
        return sum(r["pre_gap"] + r["speech_sec"] + r["post_gap"] for r in seg_records)

    body = calc_body()
    if body < MIN_BODY_SECONDS:
        deficit = MIN_BODY_SECONDS - body + 0.30  # small safety margin above 50.0s
        act_end_ids = ("prob_3", "sol_3", "show_2")
        add_each = deficit / len(act_end_ids)
        for rec in seg_records:
            if rec["id"] in act_end_ids:
                rec["post_gap"] = round(rec["post_gap"] + add_each, 3)

    body = calc_body()
    if body > MAX_BODY_SECONDS:
        # Compress non-essential gaps down to 0.10s first
        for rec in seg_records:
            if rec["post_gap"] > 0.10:
                rec["post_gap"] = 0.10
            if rec["pre_gap"] > 0.10:
                rec["pre_gap"] = 0.10
        body = calc_body()
        if body > MAX_BODY_SECONDS:
            raise RuntimeError(
                f"Narrated body duration {body:.2f}s exceeds maximum {MAX_BODY_SECONDS:.2f}s "
                f"(total would exceed {MAX_TOTAL_FRAMES} frames)."
            )


def _allocate_words_in_frame_range(
    words: Sequence[str],
    start_frame: int,
    end_frame: int,
) -> List[Dict[str, Any]]:
    """Distribute words monotonically inside [start_frame, end_frame] weighted by punctuation & chars."""
    if not words:
        raise ValueError("Subtitle cue must have at least one word.")
    span = end_frame - start_frame
    if span < len(words):
        raise ValueError(
            f"Not enough frames ({span}) to fit {len(words)} words monotonically."
        )

    weights = [
        len(w) + (1.5 if w.endswith((",", ".", ":", "?", "!")) else 0.0)
        for w in words
    ]
    total_weight = sum(weights) or float(len(words))

    # Allocate integer frame durations >= 1 summing to exact span
    raw_allocs = [max(1.0, (w / total_weight) * span) for w in weights]
    int_allocs = [max(1, int(round(a))) for a in raw_allocs]
    diff = span - sum(int_allocs)

    # Adjust diff greedily on longest words while keeping each >= 1
    order = sorted(range(len(words)), key=lambda i: weights[i], reverse=True)
    idx_ptr = 0
    while diff != 0:
        i = order[idx_ptr % len(order)]
        if diff > 0:
            int_allocs[i] += 1
            diff -= 1
        elif int_allocs[i] > 1:
            int_allocs[i] -= 1
            diff += 1
        idx_ptr += 1

    cues: List[Dict[str, Any]] = []
    cur = start_frame
    for w, dur_f in zip(words, int_allocs):
        cues.append({"text": w, "startFrame": cur, "endFrame": cur + dur_f})
        cur += dur_f
    return cues


def build_timeline_manifest(
    seg_records: List[Dict[str, Any]],
) -> Dict[str, Any]:
    """Build frame-exact calcReelTimeline.json manifest from measured/estimated segment durations."""
    apply_duration_guard(seg_records)

    intro_sec = INTRO_FRAMES / FPS
    outro_sec = OUTRO_FRAMES / FPS
    cursor_sec = intro_sec

    act_bounds_sec: Dict[str, List[float]] = {}
    for rec in seg_records:
        act = rec["act"]
        if act not in act_bounds_sec:
            act_bounds_sec[act] = [cursor_sec, cursor_sec]
        rec_start_sec = cursor_sec
        speech_start_sec = rec_start_sec + rec["pre_gap"]
        speech_end_sec = speech_start_sec + rec["speech_sec"]
        rec_end_sec = speech_end_sec + rec["post_gap"]
        rec["slot_start_sec"] = rec_start_sec
        rec["speech_start_sec"] = speech_start_sec
        rec["speech_end_sec"] = speech_end_sec
        rec["slot_end_sec"] = rec_end_sec
        act_bounds_sec[act][1] = rec_end_sec
        cursor_sec = rec_end_sec

    total_sec = cursor_sec + outro_sec
    total_frames = int(round(total_sec * FPS))
    total_frames = max(MIN_TOTAL_FRAMES, min(MAX_TOTAL_FRAMES, total_frames))

    problem_start = INTRO_FRAMES
    solution_start = int(round(act_bounds_sec["solution"][0] * FPS))
    showcase_start = int(round(act_bounds_sec["showcase"][0] * FPS))
    outro_start = total_frames - OUTRO_FRAMES

    problem_dur = solution_start - problem_start
    solution_dur = showcase_start - solution_start
    showcase_dur = outro_start - showcase_start

    act_frame_ranges = {
        "problem": (problem_start, solution_start),
        "solution": (solution_start, showcase_start),
        "showcase": (showcase_start, outro_start),
    }

    # Resolve segment speech frame spans & subtitle cues
    seg_by_id: Dict[str, Dict[str, Any]] = {}
    subtitles: List[Dict[str, Any]] = []
    sub_id = 1
    prev_sub_end_frame = INTRO_FRAMES

    for rec in seg_records:
        act = rec["act"]
        act_start_f, act_end_f = act_frame_ranges[act]

        seg_dur_ms = max(1, int(round(rec["speech_sec"] * 1000)))
        word_spans = rec.get("word_spans_ms") or []
        if word_spans:
            inner_start_ms = max(0, min(word_spans[0][0], seg_dur_ms - 100))
            inner_end_ms = min(seg_dur_ms, max(inner_start_ms + 100, word_spans[-1][1]))
        else:
            inner_start_ms = 0
            inner_end_ms = seg_dur_ms

        abs_speech_start_sec = rec["speech_start_sec"] + (inner_start_ms / 1000.0)
        abs_speech_end_sec = rec["speech_start_sec"] + (inner_end_ms / 1000.0)

        speech_start_f = max(act_start_f, prev_sub_end_frame, int(round(abs_speech_start_sec * FPS)))
        speech_end_f = min(act_end_f, int(round(abs_speech_end_sec * FPS)))

        chunks: List[str] = rec["subtitle_chunks"]
        total_words = sum(len(c.split()) for c in chunks)
        if speech_end_f - speech_start_f < total_words:
            speech_end_f = min(act_end_f, speech_start_f + total_words)

        rec["speech_start_frame"] = speech_start_f
        rec["speech_end_frame"] = speech_end_f
        seg_by_id[rec["id"]] = rec

        # Split [speech_start_f, speech_end_f] across the 2 chunks proportionally by weight
        chunk_weights = [
            sum(len(w) + (1.5 if w.endswith((",", ".", ":", "?", "!")) else 0.0) for w in c.split())
            for c in chunks
        ]
        total_cw = sum(chunk_weights) or 1.0
        total_span_f = speech_end_f - speech_start_f

        chunk_cursor = speech_start_f
        for c_idx, chunk_text in enumerate(chunks):
            c_words = chunk_text.split()
            if c_idx == len(chunks) - 1:
                c_end = speech_end_f
            else:
                remaining_words_after = sum(len(chunks[j].split()) for j in range(c_idx + 1, len(chunks)))
                prop = int(round((chunk_weights[c_idx] / total_cw) * total_span_f))
                prop = max(len(c_words), min(prop, (speech_end_f - chunk_cursor) - remaining_words_after))
                c_end = chunk_cursor + prop

            word_cues = _allocate_words_in_frame_range(c_words, chunk_cursor, c_end)
            subtitles.append(
                {
                    "id": sub_id,
                    "act": act,
                    "startFrame": chunk_cursor,
                    "endFrame": c_end,
                    "text": chunk_text,
                    "words": word_cues,
                }
            )
            sub_id += 1
            chunk_cursor = c_end
            prev_sub_end_frame = c_end

    # Frame-aligned SFX cues & local event markers
    prob_2 = seg_by_id["prob_2"]
    prob_3 = seg_by_id["prob_3"]
    sol_3 = seg_by_id["sol_3"]
    show_2 = seg_by_id["show_2"]

    typing_frame = prob_2["speech_start_frame"] + round(
        0.35 * (prob_2["speech_end_frame"] - prob_2["speech_start_frame"])
    )
    error_local_frame = (prob_3["speech_start_frame"] - problem_start) + round(
        0.45 * (prob_3["speech_end_frame"] - prob_3["speech_start_frame"])
    )
    error_local_frame = max(0, min(problem_dur - 1, error_local_frame))
    sl_error_frame = problem_start + error_local_frame

    astrade_transition_frame = solution_start

    calc_local_frame = (sol_3["speech_start_frame"] - solution_start) + round(
        0.30 * (sol_3["speech_end_frame"] - sol_3["speech_start_frame"])
    )
    calc_local_frame = max(0, min(solution_dur - 1, calc_local_frame))
    setups_calc_frame = solution_start + calc_local_frame

    copy_click_frame = show_2["speech_start_frame"] + round(
        0.25 * (show_2["speech_end_frame"] - show_2["speech_start_frame"])
    )

    sfx_cues = [
        {"id": "typing_1", "frame": typing_frame, "file": Path(SFX_ASSETS["typing_1"]).name},
        {"id": "sl_error_impact", "frame": sl_error_frame, "file": Path(SFX_ASSETS["sl_error_impact"]).name},
        {"id": "astrade_transition", "frame": astrade_transition_frame, "file": Path(SFX_ASSETS["astrade_transition"]).name},
        {"id": "setups_calc", "frame": setups_calc_frame, "file": Path(SFX_ASSETS["setups_calc"]).name},
        {"id": "copy_click", "frame": copy_click_frame, "file": Path(SFX_ASSETS["copy_click"]).name},
    ]

    return {
        "fps": FPS,
        "width": WIDTH,
        "height": HEIGHT,
        "introFrames": INTRO_FRAMES,
        "outroFrames": OUTRO_FRAMES,
        "totalFrames": total_frames,
        "durationSeconds": round(total_frames / FPS, 3),
        "audioSrc": "audio/master_mix.mp3",
        "acts": {
            "problem": {
                "startFrame": problem_start,
                "durationFrames": problem_dur,
                "errorLocalFrame": error_local_frame,
            },
            "solution": {
                "startFrame": solution_start,
                "durationFrames": solution_dur,
                "calcLocalFrame": calc_local_frame,
            },
            "showcase": {
                "startFrame": showcase_start,
                "durationFrames": showcase_dur,
            },
        },
        "sfxCues": sfx_cues,
        "subtitles": subtitles,
    }


def validate_timeline_manifest(manifest: Dict[str, Any], repo_root: Path) -> None:
    """Validate calcReelTimeline.json against PROJECT.md § Interface Contracts #2."""
    if not isinstance(manifest, dict):
        raise ValueError("Timeline manifest must be a JSON object.")

    for key in (
        "fps",
        "width",
        "height",
        "introFrames",
        "outroFrames",
        "totalFrames",
        "durationSeconds",
        "audioSrc",
        "acts",
        "sfxCues",
        "subtitles",
    ):
        if key not in manifest:
            raise ValueError(f"Manifest missing required key '{key}'.")

    if manifest["fps"] != FPS or manifest["width"] != WIDTH or manifest["height"] != HEIGHT:
        raise ValueError("Manifest resolution/fps must be 1080x1920 @ 30fps.")
    if manifest["introFrames"] != INTRO_FRAMES:
        raise ValueError(f"introFrames must be {INTRO_FRAMES}, got {manifest['introFrames']}.")
    if manifest["outroFrames"] != OUTRO_FRAMES:
        raise ValueError(f"outroFrames must be {OUTRO_FRAMES}, got {manifest['outroFrames']}.")

    total_frames = manifest["totalFrames"]
    if not isinstance(total_frames, int) or not (MIN_TOTAL_FRAMES <= total_frames <= MAX_TOTAL_FRAMES):
        raise ValueError(
            f"totalFrames={total_frames} must be an integer in [{MIN_TOTAL_FRAMES}, {MAX_TOTAL_FRAMES}]."
        )

    dur_sec = manifest["durationSeconds"]
    if not isinstance(dur_sec, (int, float)) or abs(float(dur_sec) - (total_frames / FPS)) > 0.002:
        raise ValueError(f"durationSeconds={dur_sec} inconsistent with totalFrames={total_frames}.")
    if not (50.0 <= float(dur_sec) <= 60.0):
        raise ValueError(f"durationSeconds={dur_sec} out of [50.0, 60.0].")

    acts = manifest["acts"]
    for act_name in ("problem", "solution", "showcase"):
        if act_name not in acts or not isinstance(acts[act_name], dict):
            raise ValueError(f"Manifest missing acts.{act_name}.")

    prob = acts["problem"]
    sol = acts["solution"]
    show = acts["showcase"]

    if prob["startFrame"] != INTRO_FRAMES:
        raise ValueError(f"acts.problem.startFrame must be {INTRO_FRAMES}, got {prob['startFrame']}.")
    if prob["durationFrames"] <= 0 or sol["durationFrames"] <= 0 or show["durationFrames"] <= 0:
        raise ValueError("All act durationFrames must be positive.")
    if sol["startFrame"] != prob["startFrame"] + prob["durationFrames"]:
        raise ValueError("acts.solution.startFrame is not contiguous with acts.problem.")
    if show["startFrame"] != sol["startFrame"] + sol["durationFrames"]:
        raise ValueError("acts.showcase.startFrame is not contiguous with acts.solution.")
    if show["startFrame"] + show["durationFrames"] + OUTRO_FRAMES != total_frames:
        raise ValueError("acts.showcase end + outroFrames != totalFrames.")

    if not (0 <= prob["errorLocalFrame"] < prob["durationFrames"]):
        raise ValueError("acts.problem.errorLocalFrame out of bounds.")
    if not (0 <= sol["calcLocalFrame"] < sol["durationFrames"]):
        raise ValueError("acts.solution.calcLocalFrame out of bounds.")

    sfx_cues = manifest["sfxCues"]
    if not isinstance(sfx_cues, list) or len(sfx_cues) != len(SFX_ASSETS):
        raise ValueError(f"Expected {len(SFX_ASSETS)} sfxCues.")
    seen_sfx_ids = set()
    for cue in sfx_cues:
        cid = cue.get("id")
        if cid not in SFX_ASSETS or cid in seen_sfx_ids:
            raise ValueError(f"Unexpected or duplicate SFX cue id: {cid!r}")
        seen_sfx_ids.add(cid)
        expected_fname = Path(SFX_ASSETS[cid]).name
        if cue.get("file") != expected_fname:
            raise ValueError(f"SFX cue {cid} file {cue.get('file')!r} != {expected_fname!r}")
        cframe = cue.get("frame")
        if not isinstance(cframe, int) or not (INTRO_FRAMES <= cframe < total_frames - OUTRO_FRAMES):
            raise ValueError(f"SFX cue {cid} frame={cframe} out of body range.")
        if not (repo_root / SFX_ASSETS[cid]).is_file():
            raise ValueError(f"Missing SFX asset on disk: {SFX_ASSETS[cid]}")

    subtitles = manifest["subtitles"]
    if not isinstance(subtitles, list) or not subtitles:
        raise ValueError("subtitles must be a non-empty list.")

    outro_start = total_frames - OUTRO_FRAMES
    prev_end = INTRO_FRAMES
    for sub in subtitles:
        if sub.get("act") not in ("problem", "solution", "showcase"):
            raise ValueError(f"Invalid subtitle act: {sub.get('act')!r}")
        sf = sub.get("startFrame")
        ef = sub.get("endFrame")
        if not isinstance(sf, int) or not isinstance(ef, int) or sf >= ef:
            raise ValueError(f"Subtitle {sub.get('id')} invalid frame span {sf}..{ef}.")
        if sf < INTRO_FRAMES or ef > outro_start:
            raise ValueError(
                f"Subtitle {sub.get('id')} ({sf}..{ef}) overlaps Intro/Outro [{INTRO_FRAMES}, {outro_start}]."
            )
        if sf < prev_end:
            raise ValueError(f"Subtitle {sub.get('id')} overlaps previous subtitle ({sf} < {prev_end}).")
        prev_end = ef

        text = sub.get("text", "")
        validate_clean_display_text(text)

        words = sub.get("words")
        if not isinstance(words, list) or not words:
            raise ValueError(f"Subtitle {sub.get('id')} must have non-empty words array.")
        w_prev = sf
        joined_words: List[str] = []
        for w in words:
            ws = w.get("startFrame")
            we = w.get("endFrame")
            wt = w.get("text", "")
            if not isinstance(ws, int) or not isinstance(we, int) or not (sf <= ws < we <= ef):
                raise ValueError(f"Subtitle {sub.get('id')} word {wt!r} out of bounds ({ws}..{we}).")
            if ws < w_prev:
                raise ValueError(f"Subtitle {sub.get('id')} word {wt!r} non-monotonic ({ws} < {w_prev}).")
            w_prev = we
            joined_words.append(wt)
        if " ".join(joined_words) != " ".join(text.split()):
            raise ValueError(
                f"Subtitle {sub.get('id')} words do not reconstruct text: "
                f"{' '.join(joined_words)!r} != {text!r}"
            )


def _create_silence_wav(out_wav: Path, duration_sec: float) -> None:
    cmd = [
        "ffmpeg",
        "-y",
        "-f",
        "lavfi",
        "-i",
        "anullsrc=r=48000:cl=stereo",
        "-t",
        f"{duration_sec:.6f}",
        "-c:a",
        "pcm_s16le",
        str(out_wav),
    ]
    subprocess.run(cmd, capture_output=True, check=True)


def _decode_mp3_to_pcm_wav(src_mp3: Path, out_wav: Path) -> None:
    cmd = [
        "ffmpeg",
        "-y",
        "-i",
        str(src_mp3),
        "-ar",
        "48000",
        "-ac",
        "2",
        "-c:a",
        "pcm_s16le",
        str(out_wav),
    ]
    subprocess.run(cmd, capture_output=True, check=True)


def build_voice_master_and_mix(
    seg_records: List[Dict[str, Any]],
    manifest: Dict[str, Any],
    scratch_dir: Path,
    audio_out: Path,
) -> None:
    """Assemble sample-accurate voice_master.wav and run FFmpeg sidechain ducking + SFX + loudnorm mix."""
    scratch_dir.mkdir(parents=True, exist_ok=True)
    audio_out.parent.mkdir(parents=True, exist_ok=True)

    total_frames = manifest["totalFrames"]
    total_sec = total_frames / FPS
    intro_sec = INTRO_FRAMES / FPS

    concat_wavs: List[Path] = []
    intro_wav = scratch_dir / "00_intro_silence.wav"
    _create_silence_wav(intro_wav, intro_sec)
    concat_wavs.append(intro_wav)

    body_end_sec = intro_sec
    for idx, rec in enumerate(seg_records):
        if rec["pre_gap"] > 0:
            pre_wav = scratch_dir / f"{idx:02d}_{rec['id']}_pre.wav"
            _create_silence_wav(pre_wav, rec["pre_gap"])
            concat_wavs.append(pre_wav)
            body_end_sec += rec["pre_gap"]

        seg_wav = scratch_dir / f"{idx:02d}_{rec['id']}_voice.wav"
        _decode_mp3_to_pcm_wav(rec["mp3_path"], seg_wav)
        concat_wavs.append(seg_wav)
        body_end_sec += rec["speech_sec"]

        if rec["post_gap"] > 0:
            post_wav = scratch_dir / f"{idx:02d}_{rec['id']}_post.wav"
            _create_silence_wav(post_wav, rec["post_gap"])
            concat_wavs.append(post_wav)
            body_end_sec += rec["post_gap"]

    trailing_sec = max(0.10, total_sec - body_end_sec)
    outro_wav = scratch_dir / "99_outro_silence.wav"
    _create_silence_wav(outro_wav, trailing_sec)
    concat_wavs.append(outro_wav)

    concat_list = scratch_dir / "voice_concat.txt"
    with open(concat_list, "w", encoding="utf-8") as f:
        for wav in concat_wavs:
            safe_name = wav.name.replace("'", "'\\''")
            f.write(f"file '{safe_name}'\n")

    voice_master = scratch_dir / "voice_master.wav"
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(concat_list),
            "-c",
            "copy",
            str(voice_master),
        ],
        capture_output=True,
        check=True,
    )

    bgm_path = REPO_ROOT / BGM_REL
    fade_out_start = max(0.0, total_sec - 1.2)

    cmd: List[str] = [
        "ffmpeg",
        "-y",
        "-i",
        str(voice_master),
        "-stream_loop",
        "-1",
        "-i",
        str(bgm_path),
    ]
    for cue in manifest["sfxCues"]:
        cmd.extend(["-i", str(REPO_ROOT / SFX_ASSETS[cue["id"]])])

    filter_parts: List[str] = [
        "[0:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,asplit=2[voice_mix][voice_sc]",
        (
            f"[1:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,"
            f"atrim=0:{total_sec:.4f},asetpts=PTS-STARTPTS,"
            f"volume=0.22,afade=t=in:st=0:d=0.6,afade=t=out:st={fade_out_start:.4f}:d=1.2[bgm_pre]"
        ),
        "[bgm_pre][voice_sc]sidechaincompress=threshold=0.015:ratio=6:attack=35:release=320:makeup=1:knee=4[bgm_ducked]",
    ]

    sfx_labels: List[str] = []
    for idx, cue in enumerate(manifest["sfxCues"]):
        in_idx = 2 + idx
        ms = int(round((cue["frame"] / FPS) * 1000))
        vol = SFX_GAIN_MULT[cue["id"]]
        lbl = f"sfx_{idx}"
        filter_parts.append(
            f"[{in_idx}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,"
            f"volume={vol:.2f},adelay={ms}|{ms}[{lbl}]"
        )
        sfx_labels.append(f"[{lbl}]")

    mix_inputs = ["[voice_mix]", "[bgm_ducked]", *sfx_labels]
    filter_parts.append(
        f"{''.join(mix_inputs)}amix=inputs={len(mix_inputs)}:duration=first:normalize=0,"
        f"loudnorm=I=-15:LRA=7:TP=-1.5,aresample=48000,apad=whole_dur={total_sec:.4f},"
        f"atrim=0:{total_sec:.4f}[aout]"
    )

    cmd.extend(
        [
            "-filter_complex",
            ";".join(filter_parts),
            "-map",
            "[aout]",
            "-c:a",
            "libmp3lame",
            "-ar",
            "48000",
            "-ac",
            "2",
            "-b:a",
            "192k",
            str(audio_out),
        ]
    )
    subprocess.run(cmd, capture_output=True, text=True, check=True)


async def run_pipeline(args: argparse.Namespace) -> None:
    manifest_out = Path(args.manifest_out) if args.manifest_out else None
    audio_out = Path(args.audio_out)
    scratch_dir = Path(args.scratch_dir)

    seg_records = validate_script_definitions()
    verify_required_assets(REPO_ROOT)

    if args.check:
        if manifest_out and manifest_out.is_file():
            existing = json.loads(manifest_out.read_text(encoding="utf-8"))
            validate_timeline_manifest(existing, REPO_ROOT)
            print(f"[check] Existing manifest validated: {manifest_out}")
        print(
            f"[check] OK: {len(seg_records)} segments validated "
            f"(phonetics, clean display, white-label, no 6.66/13) and all 6 BGM/SFX assets verified."
        )
        return

    if args.dry_run_manifest:
        for rec in seg_records:
            rec["speech_sec"] = estimate_segment_duration_sec(rec["tts_text"])
            rec["word_spans_ms"] = []
        manifest = build_timeline_manifest(seg_records)
        validate_timeline_manifest(manifest, REPO_ROOT)

        if manifest_out is None:
            dry_path = Path(tempfile.gettempdir()) / "calcReelTimeline.dry_run.json"
        else:
            dry_path = manifest_out
        dry_path.parent.mkdir(parents=True, exist_ok=True)
        dry_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(
            f"[dry-run-manifest] OK: {manifest['totalFrames']} frames "
            f"({manifest['durationSeconds']:.3f}s), {len(manifest['subtitles'])} subtitles -> {dry_path}"
        )
        return

    # Full synthesis + FFmpeg mix mode (intended for Google Colab T4)
    target_manifest = manifest_out or DEFAULT_MANIFEST_OUT
    scratch_dir.mkdir(parents=True, exist_ok=True)

    print(f"[audio] Synthesizing {len(seg_records)} segments with {VOICE_ES} ({RATE_ES})...")
    for idx, rec in enumerate(seg_records):
        mp3_path = scratch_dir / f"{idx:02d}_{rec['id']}.mp3"
        dur_sec, word_spans = await synthesize_segment_edge_tts(rec["tts_text"], mp3_path)
        rec["mp3_path"] = mp3_path
        rec["speech_sec"] = dur_sec
        rec["word_spans_ms"] = word_spans
        print(f"  - {rec['id']} ({rec['act']}): {dur_sec:.3f}s | {len(word_spans)} WordBoundary events")

    manifest = build_timeline_manifest(seg_records)
    validate_timeline_manifest(manifest, REPO_ROOT)

    print(f"[audio] Mixing voice + sidechain-ducked BGM + 5 SFX -> {audio_out}")
    build_voice_master_and_mix(seg_records, manifest, scratch_dir, audio_out)

    final_dur = get_audio_duration_ffprobe(audio_out)
    print(f"[audio] Master mix duration: {final_dur:.3f}s (target {manifest['durationSeconds']:.3f}s)")

    target_manifest.parent.mkdir(parents=True, exist_ok=True)
    target_manifest.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"[audio] Timeline manifest written & validated -> {target_manifest}")


def parse_args(argv: Optional[Sequence[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate AsTrade Calculator 2.5D Reel TTS narration, ducked BGM+SFX mix, and timeline JSON."
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Validate script, phonetics, clean display text, white-label, numbers, and BGM/SFX assets (zero writes).",
    )
    parser.add_argument(
        "--dry-run-manifest",
        action="store_true",
        help="Estimate durations deterministically, validate manifest, and write only to --manifest-out or temp dir.",
    )
    parser.add_argument(
        "--manifest-out",
        type=str,
        default=None,
        help=f"Manifest output path (default in full run: {DEFAULT_MANIFEST_OUT}; in dry-run: system temp dir).",
    )
    parser.add_argument(
        "--audio-out",
        type=str,
        default=str(DEFAULT_AUDIO_OUT),
        help=f"Master MP3 output path (default: {DEFAULT_AUDIO_OUT}).",
    )
    parser.add_argument(
        "--scratch-dir",
        type=str,
        default=str(DEFAULT_SCRATCH_DIR),
        help=f"Scratch directory for intermediate TTS/WAV files (default: {DEFAULT_SCRATCH_DIR}).",
    )
    return parser.parse_args(argv)


def main() -> None:
    args = parse_args()
    asyncio.run(run_pipeline(args))


if __name__ == "__main__":
    main()
