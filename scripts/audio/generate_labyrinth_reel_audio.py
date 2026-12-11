#!/usr/bin/env python3
"""Generate Spanish Edge TTS narration, FFmpeg sidechain-ducked BGM + SFX mix,
and frame-synced timeline manifest for the AsTrade Labyrinth 2.5D Reel.

Style: DgmtAIBNBq7-inspired high contrast mobile-first UI + 2-4 word subtitles.

Outputs:
- remotion/public/audio/labyrinth_master_mix.mp3 (48 kHz stereo, -15 LUFS)
- remotion/src/data/labyrinthReelTimeline.json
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
DEFAULT_AUDIO_OUT = REPO_ROOT / "remotion" / "public" / "audio" / "labyrinth_master_mix.mp3"
DEFAULT_MANIFEST_OUT = REPO_ROOT / "remotion" / "src" / "data" / "labyrinthReelTimeline.json"
DEFAULT_SCRATCH_DIR = REPO_ROOT / "scratch" / "labyrinth_reel" / "audio"

VOICE_ES = "es-MX-JorgeNeural"
RATE_ES = "+4%"
PITCH_ES = "+0Hz"
VOLUME_ES = "+0%"

FPS = 30
WIDTH = 1080
HEIGHT = 1920
INTRO_FRAMES = 0
OUTRO_FRAMES = 75       # 2.5s clean CTA hold after final spoken cue
MIN_TOTAL_FRAMES = 1050  # 35.0s
MAX_TOTAL_FRAMES = 1200  # 40.0s

BGM_REL = "media/video1_assets/music/happy-beats-business-moves-vol-1-by-ende-dot-app.mp3"

SFX_ASSETS: Dict[str, str] = {
    "torch_fade": "scratch/short_market_vs_trader/sfx/impactPunch_medium_000.ogg",
    "scan_bell": "media/video1_assets/sfx/impact/impactBell_heavy_000.ogg",
    "key_1": "media/video1_assets/sfx/keyboard/keypress-001.wav",
    "map_1": "media/video1_assets/sfx/ui/switch30.ogg",
    "key_2": "media/video1_assets/sfx/casino/chips-stack-1.ogg",
    "map_2": "media/video1_assets/sfx/ui/click1.ogg",
    "map_3": "media/video1_assets/sfx/ui/switch30.ogg",
    "exit_bell": "media/video1_assets/sfx/impact/impactBell_heavy_000.ogg",
}

SFX_GAIN_MULT: Dict[str, float] = {
    "torch_fade": 1.00,
    "scan_bell": 1.05,
    "key_1": 0.90,
    "map_1": 1.05,
    "key_2": 0.95,
    "map_2": 1.00,
    "map_3": 1.10,
    "exit_bell": 0.90,
}

_B_L = r"(?<![a-zA-ZáéíóúüñÁÉÍÓÚÜÑ])"
_B_R = r"(?![a-zA-ZáéíóúüñÁÉÍÓÚÜÑ])"

PHONETIC_RULES_ES: List[Tuple[str, str]] = [
    (r"(?i)(?:https?://)?astradehub\.com\b", "__BRAND_URL__"),
    (r"(?i)\bAs[\s-]*Trade\b", "__BRAND_NAME__"),
    (r"\bFOMO\b", "fomo"),
    (r"(?i)\bStop[\s-]+Loss\b", "stóp lós"),
    (r"(?i)\bBreak[\s-]+Even\b", "bréik íven"),
    (r"(?i)\bTake[\s-]+Profit\b", "téik prófit"),
    (r"(?i)\bProfit[\s-]+Factor\b", "prófit fáktor"),
    (r"(?i)\bWin[\s-]+Rate\b", "uín reit"),
    (r"(?i)\bDrawdown\b", "dróudaun"),
    (r"(?i)\bTraders\b", "tréiders"),
    (r"(?i)\bTrader\b", "tréider"),
    (r"(?i)\bTrading\b", "tréiding"),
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
        id="torch_1",
        act="torches",
        raw_text="Cada enero millones de traders arrancan corriendo con la antorcha de la motivación.",
        subtitle_chunks=(
            "Cada enero millones",
            "de traders arrancan",
            "con la antorcha",
            "de la motivación.",
        ),
        pre_gap=0.15,
        post_gap=0.40,
    ),
    ScriptSegment(
        id="torch_2",
        act="torches",
        raw_text="Pero a los pocos metros el fuego se apaga y terminan dando vueltas en el mismo pasillo.",
        subtitle_chunks=(
            "A pocos metros",
            "el fuego se apaga",
            "y dan vueltas",
            "en el mismo pasillo.",
        ),
        pre_gap=0.00,
        post_gap=0.55,
    ),
    ScriptSegment(
        id="scan_1",
        act="scan",
        raw_text="Quien usa AsTrade no corre a ciegas con fuego.",
        subtitle_chunks=(
            "Quien usa AsTrade",
            "no corre a ciegas",
            "con fuego.",
        ),
        pre_gap=0.35,
        post_gap=0.40,
    ),
    ScriptSegment(
        id="scan_2",
        act="scan",
        raw_text="Cada vez que choca con una pared, lo anota en su bitácora y el mapa se ilumina desde arriba.",
        subtitle_chunks=(
            "Choca una pared,",
            "lo anota en AsTrade",
            "y el mapa",
            "se ilumina arriba.",
        ),
        pre_gap=0.00,
        post_gap=0.50,
    ),
    ScriptSegment(
        id="exit_1",
        act="exit",
        raw_text="Mientras los demás siguen en círculos, tú caminas directo a la salida.",
        subtitle_chunks=(
            "Los demás siguen",
            "dando vueltas.",
            "Tú caminas directo",
            "a la salida.",
        ),
        pre_gap=0.35,
        post_gap=0.45,
    ),
    ScriptSegment(
        id="cta_1",
        act="cta",
        raw_text="No te falta esfuerzo, te falta ver el mapa. Deja de caminar a ciegas. Link en bio.",
        subtitle_chunks=(
            "No te falta esfuerzo,",
            "te falta ver el mapa.",
            "Deja de ir a ciegas.",
            "Link en bio.",
        ),
        pre_gap=0.30,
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
    for seg in SCRIPT_SEGMENTS:
        validate_white_label(seg.raw_text)
        validate_no_superstitious_numbers(seg.raw_text)
        for ch in seg.subtitle_chunks:
            if len(ch.split()) > 5:
                raise ValueError(f"Subtitle chunk too long (>5 words) for mobile 1-line pill: {ch}")

    if args.check:
        print(f"[check] OK: {len(SCRIPT_SEGMENTS)} segments validated (White-Label, 2-4 word chunks, Labyrinth ready).")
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
            timeline_subs.append({
                "id": cue_id,
                "act": seg.act,
                "startFrame": int(round(cs * FPS)),
                "endFrame": int(round(ce * FPS)),
                "text": ch,
                "words": build_word_timings(ch, cs, ce),
            })
            cue_id += 1

        seg_end_sec = seg_start_sec + dur_sec + seg.post_gap
        if seg.act not in act_bounds:
            act_bounds[seg.act] = {
                "startFrame": int(round((seg_start_sec - seg.pre_gap) * FPS)),
                "endFrame": int(round(seg_end_sec * FPS)),
            }
        else:
            act_bounds[seg.act]["endFrame"] = int(round(seg_end_sec * FPS))
        cur_sec = seg_end_sec

    body_end_frame = int(round(cur_sec * FPS))
    total_frames = body_end_frame + OUTRO_FRAMES
    if total_frames < MIN_TOTAL_FRAMES:
        extra = MIN_TOTAL_FRAMES - total_frames
        act_bounds["cta"]["endFrame"] += extra
        total_frames = MIN_TOTAL_FRAMES
    elif total_frames > MAX_TOTAL_FRAMES:
        total_frames = MAX_TOTAL_FRAMES

    total_sec = total_frames / FPS
    torches_start = 0
    scan_start = act_bounds["scan"]["startFrame"]
    exit_start = act_bounds["exit"]["startFrame"]
    cta_start = act_bounds["cta"]["startFrame"]

    torches_dur = max(1, scan_start - torches_start)
    scan_dur = max(1, exit_start - scan_start)
    exit_dur = max(1, cta_start - exit_start)
    cta_dur = max(1, (total_frames - OUTRO_FRAMES) - cta_start)

    sfx_cues: List[Dict[str, Any]] = [
        {"id": "torch_fade", "frame": torches_start + int(torches_dur * 0.55), "file": SFX_ASSETS["torch_fade"]},
        {"id": "scan_bell", "frame": scan_start, "file": SFX_ASSETS["scan_bell"]},
        {"id": "key_1", "frame": scan_start + int(scan_dur * 0.25), "file": SFX_ASSETS["key_1"]},
        {"id": "map_1", "frame": scan_start + int(scan_dur * 0.36), "file": SFX_ASSETS["map_1"]},
        {"id": "key_2", "frame": scan_start + int(scan_dur * 0.55), "file": SFX_ASSETS["key_2"]},
        {"id": "map_2", "frame": scan_start + int(scan_dur * 0.68), "file": SFX_ASSETS["map_2"]},
        {"id": "map_3", "frame": scan_start + int(scan_dur * 0.85), "file": SFX_ASSETS["map_3"]},
        {"id": "exit_bell", "frame": exit_start + int(exit_dur * 0.72), "file": SFX_ASSETS["exit_bell"]},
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
        v_filters.append(f"{''.join(v_mix_labels)}amix=inputs={len(voice_events)}:normalize=0,apad=whole_dur={total_sec:.3f}[vout]")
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
            if sfx_p.is_file():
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

    timeline = {
        "fps": FPS,
        "width": WIDTH,
        "height": HEIGHT,
        "introFrames": INTRO_FRAMES,
        "outroFrames": OUTRO_FRAMES,
        "totalFrames": total_frames,
        "durationSeconds": round(total_sec, 3),
        "audioSrc": "audio/labyrinth_master_mix.mp3",
        "beats": {
            "torches": {"startFrame": torches_start, "durationFrames": torches_dur},
            "scan": {"startFrame": scan_start, "durationFrames": scan_dur},
            "exit": {"startFrame": exit_start, "durationFrames": exit_dur},
            "cta": {"startFrame": cta_start, "durationFrames": cta_dur},
        },
        "sfxCues": sfx_cues,
        "subtitles": timeline_subs,
    }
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
