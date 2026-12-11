#!/usr/bin/env python3
"""Generate Spanish Edge TTS narration, FFmpeg sidechain-ducked BGM + SFX mix,
and frame-synced timeline manifest for the AsTrade New Year 2.5D Reel (no intro).

Outputs:
- remotion/public/audio/new_year_master_mix.mp3 (48 kHz stereo, -15 LUFS)
- remotion/src/data/newYearReelTimeline.json
"""

from __future__ import annotations

import argparse
import asyncio
from dataclasses import dataclass
import json
from pathlib import Path
import re
import subprocess
import tempfile
from typing import Any, Dict, List, Optional, Tuple

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_AUDIO_OUT = REPO_ROOT / "remotion" / "public" / "audio" / "new_year_master_mix.mp3"
DEFAULT_MANIFEST_OUT = REPO_ROOT / "remotion" / "src" / "data" / "newYearReelTimeline.json"
DEFAULT_SCRATCH_DIR = REPO_ROOT / "scratch" / "new_year_reel" / "audio"

VOICE_ES = "es-MX-JorgeNeural"
RATE_ES = "+10%"
PITCH_ES = "+0Hz"
VOLUME_ES = "+0%"

FPS = 30
WIDTH = 1080
HEIGHT = 1920
INTRO_FRAMES = 0
OUTRO_FRAMES = 120
MIN_TOTAL_FRAMES = 1350  # 45.0s
MAX_TOTAL_FRAMES = 1800  # 60.0s

MAX_SUBTITLE_WORDS = 10
MAX_SUBTITLE_CHARS = 52

BGM_REL = "media/video1_assets/music/happy-beats-business-moves-vol-1-by-ende-dot-app.mp3"

SFX_ASSETS: Dict[str, str] = {
    "typing_1": "media/video1_assets/sfx/keyboard/keypress-001.wav",
    "sl_error_impact": "scratch/short_market_vs_trader/sfx/impactPunch_heavy_000.ogg",
    "astrade_transition": "scratch/short_market_vs_trader/sfx/impactBell_heavy_000.ogg",
    "setups_calc": "media/video1_assets/sfx/ui/switch30.ogg",
    "copy_click": "media/video1_assets/sfx/ui/click1.ogg",
}

SFX_GAIN_MULT: Dict[str, float] = {
    "typing_1": 0.75,
    "sl_error_impact": 1.25,
    "astrade_transition": 1.15,
    "setups_calc": 1.10,
    "copy_click": 1.10,
}

_B_L = r"(?<![a-zA-ZáéíóúüñÁÉÍÓÚÜÑ])"
_B_R = r"(?![a-zA-ZáéíóúüñÁÉÍÓÚÜÑ])"

PHONETIC_RULES_ES: List[Tuple[str, str]] = [
    (r"(?i)(?:https?://)?astradehub\.com\b", "__BRAND_URL__"),
    (r"(?i)\bAs[\s-]*Trade\b", "__BRAND_NAME__"),
    (r"(?i)\bStop[\s-]+Loss\b", "stóp lós"),
    (r"(?i)\bBreak[\s-]+Even\b", "bréik íven"),
    (r"(?i)\bTake[\s-]+Profit\b", "téik prófit"),
    (r"(?i)\bProfit[\s-]+Factor\b", "prófit fáktor"),
    (r"(?i)\bWin[\s-]+Rate\b", "uín reit"),
    (r"(?i)\bDrawdown\b", "dróudaun"),
    (r"(?i)\bTraders\b", "tréiders"),
    (r"(?i)\bTrader\b", "tréider"),
    (r"(?i)\bTrading\b", "tréiding"),
    (r"(?i)\bTrades\b", "tréids"),
    (r"(?i)\bTrade\b", "tréid"),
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

BANNED_PROMO_PATTERNS: List[Tuple[str, str]] = [
    ("% OFF", r"%\s*off\b"),
    ("descuento", rf"{_B_L}descuentos?{_B_R}"),
    ("gratis", rf"{_B_L}gratis{_B_R}"),
    ("$0", r"\$\s*0\b"),
    ("black friday", r"black\s*friday"),
    ("oferta", rf"{_B_L}ofertas?{_B_R}"),
    ("promo", rf"{_B_L}promo(?:s|ci[oó]n|ciones)?{_B_R}"),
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
        id="ny_prob_1",
        act="problem",
        raw_text="Otro año que termina igual: promesas en enero y la misma frustración de volver a empezar.",
        subtitle_chunks=(
            "Otro año que termina igual:",
            "promesas en enero y la misma frustración.",
        ),
        pre_gap=0.10,
        post_gap=0.15,
    ),
    ScriptSegment(
        id="ny_prob_2",
        act="problem",
        raw_text="Operabas por impulso, sin bitácora de trading, repitiendo errores que ni siquiera veías venir.",
        subtitle_chunks=(
            "Operabas por impulso, sin bitácora de trading,",
            "repitiendo errores que ni siquiera veías.",
        ),
        pre_gap=0.00,
        post_gap=0.15,
    ),
    ScriptSegment(
        id="ny_prob_3",
        act="problem",
        raw_text="Un buen día te daba confianza, y al siguiente devolvías todo por falta de registro y control.",
        subtitle_chunks=(
            "Ganabas un día por confianza,",
            "y al siguiente devolvías todo sin control.",
        ),
        pre_gap=0.00,
        post_gap=0.25,
    ),
    ScriptSegment(
        id="ny_disc_1",
        act="discipline",
        raw_text="Este año nuevo no necesitas otra excusa. Deja atrás esa versión indisciplinada.",
        subtitle_chunks=(
            "Este año nuevo no necesitas otra excusa.",
            "Deja atrás esa versión indisciplinada.",
        ),
        pre_gap=0.15,
        post_gap=0.15,
    ),
    ScriptSegment(
        id="ny_disc_2",
        act="discipline",
        raw_text="Empieza el año con disciplina diaria: registra cada entrada en AsTrade, respeta tu plan y cumple tus metas.",
        subtitle_chunks=(
            "Empieza el año con disciplina diaria:",
            "registra cada trade en AsTrade y cumple tus metas.",
        ),
        pre_gap=0.00,
        post_gap=0.25,
    ),
    ScriptSegment(
        id="ny_show_1",
        act="showcase",
        raw_text="En una sola pantalla ves tu curva real, detectas tus mejores horarios y proteges tu drawdown antes de romper tus reglas.",
        subtitle_chunks=(
            "Ves tu curva real y mejores horarios,",
            "protegiendo tu drawdown antes de romper reglas.",
        ),
        pre_gap=0.15,
        post_gap=0.15,
    ),
    ScriptSegment(
        id="ny_show_2",
        act="showcase",
        raw_text="Cada nota en tu bitácora construye consistencia diaria hasta romper el ciclo para siempre.",
        subtitle_chunks=(
            "Cada nota construye consistencia diaria",
            "hasta romper el ciclo para siempre.",
        ),
        pre_gap=0.00,
        post_gap=0.15,
    ),
    ScriptSegment(
        id="ny_cta_1",
        act="showcase",
        raw_text="Haz que este año sí cuente. Empieza hoy tu bitácora en astradehub.com.",
        subtitle_chunks=(
            "Haz que este año sí cuente.",
            "Empieza hoy en astradehub.com.",
        ),
        pre_gap=0.05,
        post_gap=0.35,
    ),
)


def to_phonetic_spanish(text: str) -> str:
    res = text
    for pat, rep in PHONETIC_RULES_ES:
        res = re.sub(pat, rep, res)
    res = res.replace("__BRAND_URL__", "As Trade jób punto com")
    res = res.replace("__BRAND_NAME__", "As Trade")
    return re.sub(r"\s+", " ", res).strip()


def validate_white_label(text: str) -> None:
    for label, pat in BANNED_WHITE_LABEL_PATTERNS:
        if re.search(pat, text, flags=re.IGNORECASE):
            raise ValueError(f"White-label violation: {label}")


def validate_no_superstitious_numbers(text: str) -> None:
    for label, pat in SUPERSTITIOUS_NUMBER_PATTERNS:
        if re.search(pat, text):
            raise ValueError(f"Forbidden number: {label}")


def validate_no_promos(text: str) -> None:
    for label, pat in BANNED_PROMO_PATTERNS:
        if re.search(pat, text, flags=re.IGNORECASE):
            raise ValueError(f"Forbidden promo/discount term: {label}")


def validate_subtitle_chunk(chunk: str) -> None:
    words = [w for w in chunk.strip().split() if w]
    if not words:
        raise ValueError("Empty subtitle chunk.")
    if len(words) > MAX_SUBTITLE_WORDS:
        raise ValueError(f"Subtitle chunk exceeds {MAX_SUBTITLE_WORDS} words ({len(words)}): {chunk!r}")
    if len(chunk) > MAX_SUBTITLE_CHARS:
        raise ValueError(f"Subtitle chunk exceeds {MAX_SUBTITLE_CHARS} chars ({len(chunk)}): {chunk!r}")


def validate_assets_exist() -> None:
    bgm_path = REPO_ROOT / BGM_REL
    if not bgm_path.is_file():
        raise FileNotFoundError(f"Missing BGM asset: {bgm_path}")
    for cue_id, rel in SFX_ASSETS.items():
        sfx_path = REPO_ROOT / rel
        if not sfx_path.is_file():
            raise FileNotFoundError(f"Missing SFX asset ({cue_id}): {sfx_path}")


def validate_script_and_assets() -> None:
    for seg in SCRIPT_SEGMENTS:
        phonetic = to_phonetic_spanish(seg.raw_text)
        for sample in (seg.raw_text, phonetic, *seg.subtitle_chunks):
            validate_white_label(sample)
            validate_no_superstitious_numbers(sample)
            validate_no_promos(sample)
        for chunk in seg.subtitle_chunks:
            validate_subtitle_chunk(chunk)
    validate_assets_exist()


def validate_timeline_invariants(timeline: Dict[str, Any]) -> None:
    if timeline.get("fps") != FPS:
        raise ValueError(f"Invalid fps: {timeline.get('fps')}")
    if timeline.get("width") != WIDTH or timeline.get("height") != HEIGHT:
        raise ValueError(f"Invalid dimensions: {timeline.get('width')}x{timeline.get('height')}")
    if timeline.get("introFrames") != INTRO_FRAMES:
        raise ValueError(f"introFrames must be {INTRO_FRAMES}, got {timeline.get('introFrames')}")
    if timeline.get("outroFrames") != OUTRO_FRAMES:
        raise ValueError(f"outroFrames must be {OUTRO_FRAMES}, got {timeline.get('outroFrames')}")

    total_frames = int(timeline["totalFrames"])
    if not (MIN_TOTAL_FRAMES <= total_frames <= MAX_TOTAL_FRAMES):
        raise ValueError(
            f"totalFrames={total_frames} outside [{MIN_TOTAL_FRAMES}, {MAX_TOTAL_FRAMES}]"
        )
    duration_sec = float(timeline["durationSeconds"])
    if not (45.0 <= duration_sec <= 60.0):
        raise ValueError(f"durationSeconds={duration_sec} outside [45.0, 60.0]")

    acts = timeline["acts"]
    prob = acts["problem"]
    disc = acts["discipline"]
    show = acts["showcase"]

    if prob["startFrame"] != 0:
        raise ValueError(f"acts.problem.startFrame must be 0, got {prob['startFrame']}")
    if disc["startFrame"] != prob["durationFrames"]:
        raise ValueError(
            f"acts.discipline.startFrame ({disc['startFrame']}) != acts.problem.durationFrames ({prob['durationFrames']})"
        )
    if show["startFrame"] != disc["startFrame"] + disc["durationFrames"]:
        raise ValueError(
            f"acts.showcase.startFrame ({show['startFrame']}) != disc end ({disc['startFrame'] + disc['durationFrames']})"
        )
    if prob["durationFrames"] + disc["durationFrames"] + show["durationFrames"] + OUTRO_FRAMES != total_frames:
        raise ValueError("Sum of act durations + outroFrames does not equal totalFrames")

    subs = timeline.get("subtitles", [])
    if not subs:
        raise ValueError("subtitles list cannot be empty")
    body_end = total_frames - OUTRO_FRAMES
    prev_start = -1
    for sub in subs:
        validate_white_label(sub["text"])
        validate_no_superstitious_numbers(sub["text"])
        validate_no_promos(sub["text"])
        validate_subtitle_chunk(sub["text"])
        if sub["startFrame"] < 0 or sub["startFrame"] > sub["endFrame"]:
            raise ValueError(f"Invalid subtitle frame range in id={sub['id']}: {sub['startFrame']}..{sub['endFrame']}")
        if sub["startFrame"] < prev_start:
            raise ValueError(f"Subtitle startFrame went backwards at id={sub['id']}")
        prev_start = sub["startFrame"]
        words = sub.get("words", [])
        if not words:
            raise ValueError(f"Subtitle id={sub['id']} has empty words array")
        for w in words:
            if w["startFrame"] > w["endFrame"]:
                raise ValueError(f"Invalid word frame range in sub id={sub['id']}: {w}")
    if subs[-1]["endFrame"] > body_end:
        raise ValueError(
            f"Last subtitle endFrame ({subs[-1]['endFrame']}) exceeds body end ({body_end})"
        )


def get_audio_duration_ffprobe(file_path: Path) -> float:
    res = subprocess.run(
        [
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", str(file_path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return float(res.stdout.strip())


async def synthesize_segment_edge_tts(
    tts_text: str, out_mp3: Path, max_attempts: int = 4
) -> Tuple[float, List[Tuple[int, int]]]:
    import edge_tts

    last_err: Optional[Exception] = None
    for attempt in range(1, max_attempts + 1):
        try:
            communicate = edge_tts.Communicate(
                tts_text, VOICE_ES, rate=RATE_ES, volume=VOLUME_ES, pitch=PITCH_ES, boundary="WordBoundary"
            )
            audio_chunks = bytearray()
            word_spans_ms: List[Tuple[int, int]] = []
            async for chunk in communicate.stream():
                if chunk.get("type") == "audio":
                    audio_chunks.extend(chunk["data"])
                elif chunk.get("type") == "WordBoundary":
                    off_ms = int(chunk["offset"] / 10_000)
                    dur_ms = int(chunk["duration"] / 10_000)
                    word_spans_ms.append((off_ms, max(off_ms + 1, off_ms + dur_ms)))
            if not audio_chunks:
                raise RuntimeError("Empty Edge TTS stream.")
            out_mp3.parent.mkdir(parents=True, exist_ok=True)
            out_mp3.write_bytes(bytes(audio_chunks))
            return get_audio_duration_ffprobe(out_mp3), word_spans_ms
        except Exception as exc:
            last_err = exc
            await asyncio.sleep(1.0 * attempt)
    raise RuntimeError(f"TTS failed: {last_err}")


def build_word_timings(chunk_text: str, start_sec: float, end_sec: float) -> List[Dict[str, Any]]:
    words = [w for w in chunk_text.strip().split() if w]
    if not words:
        return []
    start_f = int(round(start_sec * FPS))
    end_f = max(start_f + len(words), int(round(end_sec * FPS)))
    total_f = max(1, end_f - start_f)
    out = []
    for idx, w in enumerate(words):
        wf_s = start_f + int(round((idx / len(words)) * total_f))
        wf_e = start_f + int(round(((idx + 1) / len(words)) * total_f)) - 1
        out.append({"text": w, "startFrame": wf_s, "endFrame": max(wf_s, wf_e)})
    return out


async def run_pipeline(args: argparse.Namespace) -> None:
    validate_script_and_assets()

    if args.check:
        manifest_path = Path(args.manifest_out)
        if manifest_path.is_file():
            manifest_data = json.loads(manifest_path.read_text(encoding="utf-8"))
            validate_timeline_invariants(manifest_data)
        print(
            f"[check] OK: {len(SCRIPT_SEGMENTS)} segments, BGM + {len(SFX_ASSETS)} SFX assets, "
            "and timeline invariants validated (White-Label, No-Promos, No-6.66/13, No-Intro)."
        )
        return

    scratch_dir = Path(args.scratch_dir)
    scratch_dir.mkdir(parents=True, exist_ok=True)

    cur_sec = INTRO_FRAMES / FPS
    timeline_subs: List[Dict[str, Any]] = []
    voice_events: List[Tuple[Path, float]] = []
    act_bounds: Dict[str, Dict[str, int]] = {}
    cue_id = 1

    for seg in SCRIPT_SEGMENTS:
        cur_sec += seg.pre_gap
        seg_start_sec = cur_sec
        seg_mp3 = scratch_dir / f"{seg.id}.mp3"
        tts_text = to_phonetic_spanish(seg.raw_text)
        dur_sec, _ = await synthesize_segment_edge_tts(tts_text, seg_mp3)
        voice_events.append((seg_mp3, seg_start_sec))

        chunks = seg.subtitle_chunks
        chunk_dur = dur_sec / len(chunks)
        for i, ch in enumerate(chunks):
            cs = seg_start_sec + i * chunk_dur
            ce = seg_start_sec + (i + 1) * chunk_dur
            start_f = int(round(cs * FPS))
            end_f = max(start_f + len([w for w in ch.strip().split() if w]), int(round(ce * FPS)))
            timeline_subs.append({
                "id": cue_id,
                "act": seg.act,
                "startFrame": start_f,
                "endFrame": end_f,
                "text": ch,
                "words": build_word_timings(ch, cs, ce),
            })
            cue_id += 1
            if cue_id == 13:
                cue_id = 14

        seg_end_sec = seg_start_sec + dur_sec + seg.post_gap
        if seg.act not in act_bounds:
            act_bounds[seg.act] = {
                "startFrame": int(round(seg_start_sec * FPS)),
                "endFrame": int(round(seg_end_sec * FPS)),
            }
        else:
            act_bounds[seg.act]["endFrame"] = int(round(seg_end_sec * FPS))
        cur_sec = seg_end_sec

    body_end_frame = int(round(cur_sec * FPS))
    total_frames = body_end_frame + OUTRO_FRAMES
    if total_frames < MIN_TOTAL_FRAMES or total_frames > MAX_TOTAL_FRAMES:
        raise RuntimeError(
            f"Generated totalFrames={total_frames} ({total_frames / FPS:.2f}s) is outside "
            f"[{MIN_TOTAL_FRAMES}, {MAX_TOTAL_FRAMES}] frames (45.0s–60.0s). "
            "Silent clamping/truncation is forbidden; adjust script pacing or RATE_ES."
        )

    total_sec = total_frames / FPS
    prob_start = INTRO_FRAMES
    disc_start = act_bounds["discipline"]["startFrame"]
    show_start = act_bounds["showcase"]["startFrame"]
    prob_dur = disc_start - prob_start
    disc_dur = show_start - disc_start
    show_dur = (total_frames - OUTRO_FRAMES) - show_start

    error_local_frame = int(prob_dur * 0.54)
    unlock_local_frame = int(disc_dur * 0.52)

    sfx_cues = [
        {"id": "typing_1", "frame": prob_start + 15, "file": SFX_ASSETS["typing_1"]},
        {"id": "sl_error_impact", "frame": prob_start + error_local_frame, "file": SFX_ASSETS["sl_error_impact"]},
        {"id": "astrade_transition", "frame": disc_start, "file": SFX_ASSETS["astrade_transition"]},
        {"id": "setups_calc", "frame": disc_start + unlock_local_frame, "file": SFX_ASSETS["setups_calc"]},
        {"id": "copy_click", "frame": show_start + int(show_dur * 0.36), "file": SFX_ASSETS["copy_click"]},
    ]

    audio_out = Path(args.audio_out)
    audio_out.parent.mkdir(parents=True, exist_ok=True)
    bgm_path = REPO_ROOT / BGM_REL

    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        voice_track = tmp_path / "voice_full.wav"

        v_cmd = ["ffmpeg", "-y"]
        v_filters = []
        v_mix_labels = []
        for idx, (mp3_p, at_sec) in enumerate(voice_events):
            v_cmd.extend(["-i", str(mp3_p)])
            delay_ms = int(round(at_sec * 1000))
            v_filters.append(f"[{idx}:a]adelay={delay_ms}|{delay_ms},volume=1.0[v{idx}]")
            v_mix_labels.append(f"[v{idx}]")
        v_filters.append(
            f"{''.join(v_mix_labels)}amix=inputs={len(voice_events)}:normalize=0,apad=whole_dur={total_sec:.3f}[vout]"
        )
        v_cmd.extend(["-filter_complex", ";".join(v_filters), "-map", "[vout]", "-ar", "48000", "-ac", "2", str(voice_track)])
        subprocess.run(v_cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        m_cmd = ["ffmpeg", "-y", "-i", str(voice_track), "-stream_loop", "-1", "-i", str(bgm_path)]
        m_filters = [
            "[0:a]asplit=2[v_sc][v_main]",
            f"[1:a]atrim=0:{total_sec:.3f},volume=0.22[bgm_base]",
            "[bgm_base][v_sc]sidechaincompress=threshold=0.02:ratio=6:attack=25:release=350[bgm_ducked]",
        ]
        mix_inputs = ["[v_main]", "[bgm_ducked]"]
        in_idx = 2
        for cue in sfx_cues:
            sfx_p = REPO_ROOT / cue["file"]
            if not sfx_p.is_file():
                raise FileNotFoundError(f"Missing SFX asset at mix time: {sfx_p}")
            m_cmd.extend(["-i", str(sfx_p)])
            d_ms = int(round((cue["frame"] / FPS) * 1000))
            gain = SFX_GAIN_MULT.get(cue["id"], 1.0)
            m_filters.append(f"[{in_idx}:a]volume={gain:.2f},adelay={d_ms}|{d_ms}[sfx{in_idx}]")
            mix_inputs.append(f"[sfx{in_idx}]")
            in_idx += 1

        m_filters.append(
            f"{''.join(mix_inputs)}amix=inputs={len(mix_inputs)}:normalize=0,loudnorm=I=-15:LRA=7:TP=-1.5[master]"
        )
        m_cmd.extend([
            "-filter_complex", ";".join(m_filters),
            "-map", "[master]", "-t", f"{total_sec:.3f}",
            "-ar", "48000", "-ac", "2", "-c:a", "libmp3lame", "-b:a", "256k",
            str(audio_out),
        ])
        subprocess.run(m_cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    timeline: Dict[str, Any] = {
        "fps": FPS,
        "width": WIDTH,
        "height": HEIGHT,
        "introFrames": INTRO_FRAMES,
        "outroFrames": OUTRO_FRAMES,
        "totalFrames": total_frames,
        "durationSeconds": round(total_sec, 3),
        "audioSrc": "audio/new_year_master_mix.mp3",
        "acts": {
            "problem": {"startFrame": prob_start, "durationFrames": prob_dur, "errorLocalFrame": error_local_frame},
            "discipline": {"startFrame": disc_start, "durationFrames": disc_dur, "unlockLocalFrame": unlock_local_frame},
            "showcase": {"startFrame": show_start, "durationFrames": show_dur},
        },
        "sfxCues": sfx_cues,
        "subtitles": timeline_subs,
    }
    validate_timeline_invariants(timeline)

    manifest_out = Path(args.manifest_out)
    manifest_out.parent.mkdir(parents=True, exist_ok=True)
    manifest_out.write_text(json.dumps(timeline, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[audio] Generated {audio_out.name} ({total_sec:.2f}s / {total_frames} frames) & {manifest_out.name}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--audio-out", default=str(DEFAULT_AUDIO_OUT))
    parser.add_argument("--manifest-out", default=str(DEFAULT_MANIFEST_OUT))
    parser.add_argument("--scratch-dir", default=str(DEFAULT_SCRATCH_DIR))
    args = parser.parse_args()
    asyncio.run(run_pipeline(args))


if __name__ == "__main__":
    main()
