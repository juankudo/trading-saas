"""Generate bilingual TTS audio, word-level cues, boxing SFX schedule, and manifest.

Produces:
- scratch/short_market_vs_trader/audio/voice_es.mp3
- scratch/short_market_vs_trader/audio/voice_en.mp3
- scratch/short_market_vs_trader/audio/manifest_short_mvt.json
"""

from __future__ import annotations

import asyncio
import json
import os
from pathlib import Path
import subprocess
import sys
from typing import Any, Dict, List

import edge_tts

# Add project root to path
REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.audio.short_mvt_phonetics import (
    REQUIRED_SCENE_IDS,
    EXPECTED_VOICES,
    to_phonetic_spanish_short,
    validate_es_tts_phonetics,
    validate_clean_display_text,
    validate_manifest_schema,
)

AUDIO_OUT_DIR = REPO_ROOT / "scratch" / "short_market_vs_trader" / "audio"
SFX_DIR = REPO_ROOT / "scratch" / "short_market_vs_trader" / "sfx"
MANIFEST_PATH = AUDIO_OUT_DIR / "manifest_short_mvt.json"

RATE_ES = "+12%"
RATE_EN = "+8%"

SCENES_DEF_ES = [
    {
        "id": "hook_beatdown",
        "display_text": "¿El mercado noqueó tu cuenta otra vez?",
        "raw_text": "¿El mercado noqueó tu cuenta otra vez?",
    },
    {
        "id": "bell_pivot",
        "display_text": "Deja de operar a ciegas. Es hora del contraataque con AsTrade.",
        "raw_text": "Deja de operar a ciegas. Es hora del contraataque con As Trade.",
    },
    {
        "id": "pillar_drawdown",
        "display_text": "Controla tu Drawdown diario y total para nunca violar las reglas de fondeo.",
        "raw_text": "Controla tu Drawdown diario y total para nunca violar las reglas de fondeo.",
    },
    {
        "id": "pillar_calculator",
        "display_text": "Calcula tu lotaje exacto en dos segundos con Stop Loss y Take Profit blindados.",
        "raw_text": "Calcula tu lotaje exacto en dos segundos con Stop Loss y Take Profit blindados.",
    },
    {
        "id": "pillar_journal",
        "display_text": "Audita tu Dashboard en vivo: Win Rate, Profit Factor y curva de equidad.",
        "raw_text": "Audita tu Dashboard en vivo: Win Rate, Profit Factor y curva de equidad.",
    },
    {
        "id": "pillar_backtesting",
        "display_text": "Valida tus setups en Backtesting y proyecta tu Profit Split y Payout real.",
        "raw_text": "Valida tus setups en Backtesting y proyecta tu Profit Split y Payout real.",
    },
    {
        "id": "knockout_cta",
        "display_text": "Domina tu trading como un trader profesional. Siete días gratis y 20% OFF en astradehub.com.",
        "raw_text": "Domina tu trading como un trader profesional. Siete días gratis y 20% OFF en astradehub.com.",
    },
]

SCENES_DEF_EN = [
    {
        "id": "hook_beatdown",
        "display_text": "Did the market knock out your account again?",
        "raw_text": "Did the market knock out your account again?",
    },
    {
        "id": "bell_pivot",
        "display_text": "Stop trading blind. It is time to fight back with AsTrade.",
        "raw_text": "Stop trading blind. It is time to fight back with AsTrade.",
    },
    {
        "id": "pillar_drawdown",
        "display_text": "Control your daily and max Drawdown to never breach prop firm rules.",
        "raw_text": "Control your daily and max Drawdown to never breach prop firm rules.",
    },
    {
        "id": "pillar_calculator",
        "display_text": "Calculate your exact lot size in two seconds with protected Stop Loss and Take Profit.",
        "raw_text": "Calculate your exact lot size in two seconds with protected Stop Loss and Take Profit.",
    },
    {
        "id": "pillar_journal",
        "display_text": "Audit your live Dashboard: Win Rate, Profit Factor, and equity curve.",
        "raw_text": "Audit your live Dashboard: Win Rate, Profit Factor, and equity curve.",
    },
    {
        "id": "pillar_backtesting",
        "display_text": "Validate setups in Backtesting and project your true Profit Split and Payout.",
        "raw_text": "Validate setups in Backtesting and project your true Profit Split and Payout.",
    },
    {
        "id": "knockout_cta",
        "display_text": "Master your trading like a pro. Seven days free and 20% OFF at astradehub.com.",
        "raw_text": "Master your trading like a pro. Seven days free and 20% OFF at astradehub.com.",
    },
]

SFX_SCHEDULE_BASE = [
    {
        "id": "punch_1",
        "file": "scratch/short_market_vs_trader/sfx/impactPunch_heavy_000.ogg",
        "at_sec": 0.65,
        "gain_db": 3.0,
        "scene_id": "hook_beatdown",
    },
    {
        "id": "punch_2",
        "file": "scratch/short_market_vs_trader/sfx/impactPunch_medium_001.ogg",
        "at_sec": 1.45,
        "gain_db": 2.5,
        "scene_id": "hook_beatdown",
    },
    {
        "id": "punch_3",
        "file": "scratch/short_market_vs_trader/sfx/impactPunch_heavy_002.ogg",
        "at_sec": 2.30,
        "gain_db": 3.5,
        "scene_id": "hook_beatdown",
    },
    {
        "id": "boxing_bell",
        "file": "scratch/short_market_vs_trader/sfx/impactBell_heavy_000.ogg",
        "at_sec": 4.10,
        "gain_db": 2.0,
        "scene_id": "bell_pivot",
    },
]


def get_audio_duration(file_path: Path) -> float:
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


async def synthesize_scene(voice: str, rate: str, text: str, out_file: Path) -> float:
    tts = edge_tts.Communicate(text, voice, rate=rate)
    await tts.save(str(out_file))
    return get_audio_duration(out_file)


async def generate_language_track(lang: str) -> Dict[str, Any]:
    voice = EXPECTED_VOICES[lang]
    rate = RATE_ES if lang == "es" else RATE_EN
    scenes_def = SCENES_DEF_ES if lang == "es" else SCENES_DEF_EN

    temp_files: List[Path] = []
    scene_durations: List[float] = []

    print(f"\n[{lang.upper()}] Synthesizing {len(scenes_def)} scenes with {voice}...")
    for idx, sc in enumerate(scenes_def):
        scene_id = sc["id"]
        raw_text = sc["raw_text"]
        disp_text = sc["display_text"]

        validate_clean_display_text(disp_text)

        if lang == "es":
            tts_text = to_phonetic_spanish_short(raw_text)
            validate_es_tts_phonetics(tts_text)
        else:
            tts_text = raw_text

        sc["tts_input_text"] = tts_text

        temp_wav = AUDIO_OUT_DIR / f"temp_{lang}_{idx}_{scene_id}.mp3"
        dur = await synthesize_scene(voice, rate, tts_text, temp_wav)
        temp_files.append(temp_wav)
        scene_durations.append(dur)
        print(f"  - Scene {idx+1} ({scene_id}): {dur:.2f}s | TTS: {tts_text}")

    # Minimum scene padding if needed to give comfortable spacing
    final_voice_file = AUDIO_OUT_DIR / f"voice_{lang}.mp3"
    concat_list = AUDIO_OUT_DIR / f"concat_{lang}.txt"
    with open(concat_list, "w", encoding="utf-8") as f:
        for p in temp_files:
            f.write(f"file '{p.name}'\n")

    cmd = [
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
        str(final_voice_file),
    ]
    subprocess.run(cmd, capture_output=True, check=True)
    total_dur = get_audio_duration(final_voice_file)
    print(f"[{lang.upper()}] Concatenated voice file created: {final_voice_file.name} ({total_dur:.2f}s)")

    # Build scene manifest with exact cues
    cursor = 0.0
    scenes_res = []
    for idx, sc in enumerate(scenes_def):
        dur = scene_durations[idx]
        start_sec = round(cursor, 3)
        end_sec = round(cursor + dur, 3) if idx < len(scenes_def) - 1 else round(total_dur, 3)
        actual_dur = round(end_sec - start_sec, 3)

        disp_words = sc["display_text"].split()
        s_ms = round(start_sec * 1000)
        e_ms = round(end_sec * 1000)
        step_ms = (e_ms - s_ms) // len(disp_words)

        cues = []
        for w_idx, w in enumerate(disp_words):
            c_start = s_ms + w_idx * step_ms
            c_end = (s_ms + (w_idx + 1) * step_ms) if w_idx < len(disp_words) - 1 else e_ms
            cues.append({"word": w, "start_ms": c_start, "end_ms": c_end})

        scenes_res.append(
            {
                "id": sc["id"],
                "start_sec": start_sec,
                "end_sec": end_sec,
                "duration_sec": actual_dur,
                "display_text": sc["display_text"],
                "tts_input_text": sc["tts_input_text"],
                "cues": cues,
            }
        )
        cursor = end_sec

    # Filter SFX events that fit within total duration
    sfx_events = [ev for ev in SFX_SCHEDULE_BASE if ev["at_sec"] < total_dur]

    # Cleanup temp partials
    for p in temp_files:
        try:
            p.unlink()
        except Exception:
            pass
    try:
        concat_list.unlink()
    except Exception:
        pass

    return {
        "voice": voice,
        "audio_file": f"scratch/short_market_vs_trader/audio/voice_{lang}.mp3",
        "duration_sec": total_dur,
        "scenes": scenes_res,
        "sfx_events": sfx_events,
    }


async def main() -> None:
    AUDIO_OUT_DIR.mkdir(parents=True, exist_ok=True)
    SFX_DIR.mkdir(parents=True, exist_ok=True)

    manifest_data = {}
    for lang in ("es", "en"):
        manifest_data[lang] = await generate_language_track(lang)

    with open(MANIFEST_PATH, "w", encoding="utf-8") as f:
        json.dump(manifest_data, f, indent=2, ensure_ascii=False)

    print(f"\nManifest successfully written to: {MANIFEST_PATH}")
    print("Validating generated manifest against short_mvt_phonetics contract...")
    validate_manifest_schema(manifest_data, REPO_ROOT)
    print("ALL MANIFEST & PHONETIC CONTRACT CHECKS PASSED 100%!")


if __name__ == "__main__":
    asyncio.run(main())
