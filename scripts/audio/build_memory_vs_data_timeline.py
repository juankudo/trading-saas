#!/usr/bin/env python3
"""Build audio mix (-15 LUFS) and synced timeline JSON for AsTradeMemoryVsDataReel.

Usage:
  python scripts/audio/build_memory_vs_data_timeline.py --check   # local validation (0 deps)
  python scripts/audio/build_memory_vs_data_timeline.py           # full FFmpeg + Whisper mix in Colab
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

_THIS_DIR = str(Path(__file__).resolve().parent)
if _THIS_DIR not in sys.path:
    sys.path.insert(0, _THIS_DIR)

from astrade_phonetics import (  # type: ignore
    assert_no_phonetic_leak_display,
    assert_no_unadapted_english_tts,
    to_phonetic_spanish_tts,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
GEN_DIR = REPO_ROOT / "content" / "productions" / "memory_vs_data_3d" / "generated"
PUBLIC_VIDEO_DIR = REPO_ROOT / "remotion" / "public" / "video" / "memory_vs_data"
MIX_OUT = REPO_ROOT / "remotion" / "public" / "audio" / "astrade_memory_vs_data_mix.mp3"
TIMELINE_OUT = REPO_ROOT / "remotion" / "src" / "data" / "memoryVsDataTimeline.json"

FPS = 30
WIDTH = 1080
HEIGHT = 1920

SEGMENTS = [
    {
        "id": "s01",
        "video": "video/memory_vs_data/s01.mp4",
        "text": "Tu memoria te miente al final de año para proteger tu ego.",
        "chunks": [
            "Tu memoria te miente",
            "al final de año",
            "para proteger tu ego.",
        ],
    },
    {
        "id": "s02",
        "video": "video/memory_vs_data/s02.mp4",
        "text": "Solo recuerdas el 10% de los días buenos, los trades ganadores, la adrenalina...",
        "chunks": [
            "Solo recuerdas el",
            "10% de los días",
            "buenos, los trades",
            "ganadores, la adrenalina...",
        ],
    },
    {
        "id": "s03",
        "video": "video/memory_vs_data/s03.mp4",
        "text": "...pero olvidas el 90% donde repetiste el mismo error que te costó el año.",
        "chunks": [
            "...pero olvidas el 90%",
            "donde repetiste",
            "el mismo error que",
            "te costó el año.",
        ],
    },
    {
        "id": "s04",
        "video": "video/memory_vs_data/s04.mp4",
        "text": "Romper el ciclo no es tener más motivación. Es auditar tus decisiones.",
        "chunks": [
            "Romper el ciclo no es",
            "tener más motivación.",
            "Es auditar",
            "tus decisiones.",
        ],
    },
    {
        "id": "s05",
        "video": "video/memory_vs_data/s05.mp4",
        "text": "Este fin de año, deja de adivinar. Empieza a medir en AsTrade. Link en bio.",
        "chunks": [
            "Este fin de año,",
            "deja de adivinar.",
            "Empieza a medir",
            "en AsTrade.",
            "Link en bio.",
        ],
    },
]

FORBIDDEN_TOKENS = ("6.66", "6,66", "trading journal", "tradingpro")


def ffprobe_duration(path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        text=True,
    ).strip()
    return float(out)


def check_script() -> int:
    for seg in SEGMENTS:
        joined = " ".join(seg["chunks"])
        assert_no_phonetic_leak_display(seg["text"], f"{seg['id']}.text")
        tts_text = to_phonetic_spanish_tts(seg["text"])
        assert_no_unadapted_english_tts(tts_text, f"{seg['id']}.tts")
        low = (seg["text"] + " " + joined).lower()
        for tok in FORBIDDEN_TOKENS:
            if tok in low:
                raise ValueError(f"Forbidden token '{tok}' in {seg['id']}")
        for chunk in seg["chunks"]:
            assert_no_phonetic_leak_display(chunk, f"{seg['id']}.chunk")
            words = chunk.split()
            if not (2 <= len(words) <= 5):
                raise ValueError(f"Subtitle chunk length out of range ({len(words)} words): '{chunk}'")
    print(f"[check] OK: {len(SEGMENTS)} segments validated (White-Label, compact 1-line subtitle chunks, clean ES+EN phonetics).")
    return 0


def detect_vo_words_and_cutoff(vo_path: Path, raw_dur: float) -> tuple[float, list[dict]]:
    """Use faster-whisper (preferred) or silencedetect to trim Chatterbox hallucinated tail and time words."""
    try:
        from faster_whisper import WhisperModel  # type: ignore
        import numpy as np  # type: ignore

        raw_pcm = subprocess.check_output(
            ["ffmpeg", "-y", "-loglevel", "error", "-i", str(vo_path), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"]
        )
        audio_np = np.frombuffer(raw_pcm, dtype=np.float32)

        model = WhisperModel("small", device="cpu", compute_type="int8")
        segments, _ = model.transcribe(audio_np, language="es", word_timestamps=True)
        w_list: list[dict] = []
        for s in segments:
            for w in getattr(s, "words", []) or []:
                w_list.append({"word": w.word.strip(), "start": float(w.start), "end": float(w.end)})

        # Find end of first complete script pass ("link en bio" before any pause/hallucination)
        cutoff = None
        for idx, item in enumerate(w_list):
            clean = re.sub(r"[^a-záéíóúñ0-9]", "", item["word"].lower())
            if item["start"] >= 13.0 and clean in ("bio", "envio", "envío"):
                cutoff = min(raw_dur, item["end"] + 0.18)
                w_list = w_list[: idx + 1]
                break
            if idx > 0 and item["start"] - w_list[idx - 1]["end"] >= 0.65 and item["start"] >= 14.0:
                cutoff = min(raw_dur, w_list[idx - 1]["end"] + 0.18)
                w_list = w_list[:idx]
                break
        if cutoff is not None:
            print(f"  [whisper] Clean VO cutoff detected at {cutoff:.2f}s ({len(w_list)} words)")
            return cutoff, w_list
    except Exception as exc:
        print(f"  [warn] faster-whisper unavailable/skipped ({exc}); falling back to silencedetect")

    proc = subprocess.run(
        ["ffmpeg", "-i", str(vo_path), "-af", "silencedetect=noise=-30dB:d=0.45", "-f", "null", "-"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    for line in proc.stderr.splitlines():
        m = re.search(r"silence_start:\s*([0-9.]+)", line)
        if m:
            st = float(m.group(1))
            if st >= 13.5:
                cutoff = min(raw_dur, st + 0.12)
                print(f"  [silencedetect] Clean VO cutoff at {cutoff:.2f}s")
                return cutoff, []

    fallback = min(raw_dur, 18.2)
    print(f"  [fallback] Clean VO cutoff capped at {fallback:.2f}s")
    return fallback, []


def _norm_tok(s: str) -> str:
    return re.sub(r"[^a-záéíóúñ0-9]", "", s.lower().replace("%", ""))


def build_subtitles_and_beats(vo_dur: float, whisper_words: list[dict]) -> tuple[dict, list[dict]]:
    """Map the 5 segments + 2-4 word chunks cleanly onto the trimmed VO timeline."""
    # Expand each chunk word token onto proportional or whisper-aligned timestamps
    script_words: list[dict] = []
    for seg in SEGMENTS:
        for c_idx, chunk in enumerate(seg["chunks"]):
            for w_idx, raw_w in enumerate(chunk.split()):
                script_words.append(
                    {
                        "seg_id": seg["id"],
                        "chunk_idx": c_idx,
                        "chunk_text": chunk,
                        "word": raw_w,
                        "norm": _norm_tok(raw_w),
                    }
                )

    total_script_words = len(script_words)
    WHISPER_PHONETIC_ALIASES = {
        "trades": {"trades", "treids", "tréids", "treid", "tréid", "trails", "trays", "traids"},
        "astrade": {"astrade", "astreid", "astréid", "astrid", "treid", "tréid", "trade", "as"},
    }
    # Match Whisper boundaries for anchor words where reliable, falling back cleanly to proportional interpolation
    anchors: dict[int, tuple[float, float]] = {}
    if whisper_words and len(whisper_words) >= int(total_script_words * 0.65):
        wi = 0
        for si, sw in enumerate(script_words):
            target = sw["norm"]
            if not target:
                continue
            aliases = WHISPER_PHONETIC_ALIASES.get(target)
            for probe in range(wi, min(len(whisper_words), wi + 5)):
                wn = _norm_tok(whisper_words[probe]["word"])
                if wn == target or (aliases and wn in aliases) or (len(target) >= 4 and wn.startswith(target[:4])):
                    anchors[si] = (whisper_words[probe]["start"], whisper_words[probe]["end"])
                    wi = probe + 1
                    break

    # Fill timestamps cleanly monotonically across [0.10, vo_dur - 0.12]
    t_start = 0.10
    t_end = max(t_start + 5.0, vo_dur - 0.12)
    word_times: list[tuple[float, float]] = []
    for i in range(total_script_words):
        if i in anchors:
            word_times.append(anchors[i])
        else:
            frac0 = i / total_script_words
            frac1 = (i + 1) / total_script_words
            word_times.append((t_start + frac0 * (t_end - t_start), t_start + frac1 * (t_end - t_start)))

    # Enforce monotonic non-overlapping times
    for i in range(total_script_words):
        s, e = word_times[i]
        if i > 0 and s < word_times[i - 1][0]:
            s = word_times[i - 1][1]
        if e <= s + 0.06:
            e = s + 0.14
        word_times[i] = (s, min(vo_dur, e))

    # Build beats + subtitle cues
    total_dur = max(18.5, round(vo_dur + 1.15, 2))
    total_frames = int(round(total_dur * FPS))

    beats: dict[str, dict] = {}
    subtitles: list[dict] = []
    cue_id = 1
    for s_idx, seg in enumerate(SEGMENTS):
        seg_word_indices = [i for i, sw in enumerate(script_words) if sw["seg_id"] == seg["id"]]
        seg_first_s = 0.0 if s_idx == 0 else max(beats[SEGMENTS[s_idx - 1]["id"]]["endSec"], word_times[seg_word_indices[0]][0] - 0.12)
        if s_idx == len(SEGMENTS) - 1:
            seg_last_s = total_dur
        else:
            next_first = next(i for i, sw in enumerate(script_words) if sw["seg_id"] == SEGMENTS[s_idx + 1]["id"])
            midpoint = 0.5 * (word_times[seg_word_indices[-1]][1] + word_times[next_first][0])
            seg_last_s = max(seg_first_s + 2.0, midpoint)

        st_f = int(round(seg_first_s * FPS))
        en_f = total_frames if s_idx == len(SEGMENTS) - 1 else int(round(seg_last_s * FPS))
        beats[seg["id"]] = {
            "startFrame": st_f,
            "durationFrames": max(30, en_f - st_f),
            "endSec": seg_last_s,
            "videoSrc": seg["video"],
        }

        for c_idx in range(len(seg["chunks"])):
            c_indices = [i for i in seg_word_indices if script_words[i]["chunk_idx"] == c_idx]
            c_start_f = int(round(word_times[c_indices[0]][0] * FPS))
            c_end_f = max(c_start_f + 4, int(round(word_times[c_indices[-1]][1] * FPS)))
            words_payload = []
            for wi in c_indices:
                ws, we = word_times[wi]
                wf0 = int(round(ws * FPS))
                wf1 = max(wf0 + 2, int(round(we * FPS)))
                words_payload.append({"text": script_words[wi]["word"], "startFrame": wf0, "endFrame": wf1})
            subtitles.append(
                {
                    "id": cue_id,
                    "act": seg["id"],
                    "startFrame": c_start_f,
                    "endFrame": c_end_f,
                    "text": seg["chunks"][c_idx],
                    "words": words_payload,
                }
            )
            cue_id += 1

    # Guarantee contiguous sequences with zero dark gap between consecutive beats
    for s_idx in range(len(SEGMENTS) - 1):
        cur_id = SEGMENTS[s_idx]["id"]
        nxt_id = SEGMENTS[s_idx + 1]["id"]
        beats[cur_id]["durationFrames"] = max(30, beats[nxt_id]["startFrame"] - beats[cur_id]["startFrame"])

    for b in beats.values():
        b.pop("endSec", None)
    return {"totalFrames": total_frames, "totalDuration": total_dur, "beats": beats}, subtitles


def synthesize_sfx_and_mix(vo_path: Path, vo_cutoff: float, music_path: Path, beats: dict, total_dur: float) -> None:
    MIX_OUT.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="mv_mix_") as tmp:
        td = Path(tmp)
        vo_clean = td / "vo_clean.wav"
        fade_start = max(0.2, vo_cutoff - 0.14)
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-loglevel",
                "error",
                "-i",
                str(vo_path),
                "-t",
                f"{vo_cutoff:.3f}",
                "-af",
                f"highpass=f=85,acompressor=threshold=-20dB:ratio=3:attack=5:release=60,afade=t=out:st={fade_start:.3f}:d=0.14,aresample=48000",
                "-ac",
                "2",
                str(vo_clean),
            ],
            check=True,
        )

        # Synthesize clean script SFX triggers with pure ffmpeg lavfi
        sfx_horn = td / "horn.wav"
        sfx_glitch = td / "glitch.wav"
        sfx_scan = td / "scan.wav"
        sfx_swoosh = td / "swoosh.wav"

        subprocess.run(
            [
                "ffmpeg", "-y", "-loglevel", "error",
                "-f", "lavfi", "-i", "sine=frequency=523.25:duration=0.45",
                "-f", "lavfi", "-i", "sine=frequency=659.25:duration=0.45",
                "-filter_complex", "[0:a][1:a]amix=inputs=2:weights='1 0.8',afade=t=in:d=0.02,afade=t=out:st=0.20:d=0.25,volume=0.22,aresample=48000",
                "-ac", "2", str(sfx_horn),
            ],
            check=True,
        )
        subprocess.run(
            [
                "ffmpeg", "-y", "-loglevel", "error",
                "-f", "lavfi", "-i", "anoisesrc=d=0.28:c=white",
                "-af", "bandpass=f=1800:width_type=h:w=900,afade=t=in:d=0.02,afade=t=out:st=0.12:d=0.16,volume=0.35,aresample=48000",
                "-ac", "2", str(sfx_glitch),
            ],
            check=True,
        )
        subprocess.run(
            [
                "ffmpeg", "-y", "-loglevel", "error",
                "-f", "lavfi", "-i", "sine=frequency=1320:duration=0.35",
                "-af", "tremolo=f=12:d=0.85,afade=t=in:d=0.02,afade=t=out:st=0.20:d=0.15,volume=0.18,aresample=48000",
                "-ac", "2", str(sfx_scan),
            ],
            check=True,
        )
        subprocess.run(
            [
                "ffmpeg", "-y", "-loglevel", "error",
                "-f", "lavfi", "-i", "anoisesrc=d=0.42:c=pink",
                "-af", "lowpass=f=1400,afade=t=in:d=0.08,afade=t=out:st=0.18:d=0.24,volume=0.32,aresample=48000",
                "-ac", "2", str(sfx_swoosh),
            ],
            check=True,
        )

        d_s2 = max(100, int(beats["s02"]["startFrame"] / FPS * 1000) - 90)
        d_s3 = max(100, int(beats["s03"]["startFrame"] / FPS * 1000) + 180)
        d_s5 = max(100, int(beats["s05"]["startFrame"] / FPS * 1000))
        mus_fade_st = max(1.0, total_dur - 1.1)

        fc = (
            f"[0:a]apad=whole_dur={total_dur:.3f},aresample=48000,asplit=2[vo_sc][vo_mix];"
            f"[1:a]atrim=0:{total_dur:.3f},asetpts=PTS-STARTPTS,volume=0.32,"
            f"afade=t=in:d=0.35,afade=t=out:st={mus_fade_st:.3f}:d=1.05,aresample=48000[mus];"
            f"[2:a]adelay=80|80[s1];"
            f"[3:a]adelay={d_s2}|{d_s2}[s2];"
            f"[4:a]adelay={d_s3}|{d_s3}[s3];"
            f"[5:a]adelay={d_s5}|{d_s5}[s5];"
            f"[mus][vo_sc]sidechaincompress=threshold=0.02:ratio=6:attack=25:release=280[mus_duck];"
            f"[vo_mix][mus_duck][s1][s2][s3][s5]amix=inputs=6:normalize=0,"
            f"loudnorm=I=-15:TP=-1.5:LRA=7,aresample=48000[out]"
        )
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-loglevel",
                "error",
                "-i", str(vo_clean),
                "-i", str(music_path),
                "-i", str(sfx_horn),
                "-i", str(sfx_glitch),
                "-i", str(sfx_scan),
                "-i", str(sfx_swoosh),
                "-filter_complex", fc,
                "-map", "[out]",
                "-t", f"{total_dur:.3f}",
                "-c:a", "libmp3lame",
                "-b:a", "256k",
                str(MIX_OUT),
            ],
            check=True,
        )


def main() -> int:
    p = argparse.ArgumentParser(description="Build audio mix and timeline for AsTradeMemoryVsDataReel")
    p.add_argument("--check", action="store_true", help="Validate script chunks locally without running ffmpeg")
    args = p.parse_args()

    check_script()
    if args.check:
        return 0

    vo_path = GEN_DIR / "voiceover" / "rosesfield-voice_00001.mp3"
    music_path = GEN_DIR / "music_ace_step15.mp3"
    if not music_path.is_file():
        music_path = GEN_DIR / "music" / "audio_00001.mp3"
    if not vo_path.is_file() or not music_path.is_file():
        raise FileNotFoundError(f"Missing voiceover or music file under {GEN_DIR}")

    PUBLIC_VIDEO_DIR.mkdir(parents=True, exist_ok=True)
    for idx in range(1, 6):
        src_v = GEN_DIR / f"s0{idx}_video" / f"vd_cam_0000{idx}.mp4"
        if not src_v.is_file():
            raise FileNotFoundError(f"Missing clip {src_v}")
        dst_v = PUBLIC_VIDEO_DIR / f"s0{idx}.mp4"
        dst_v.write_bytes(src_v.read_bytes())

    raw_vo_dur = ffprobe_duration(vo_path)
    vo_cutoff, whisper_words = detect_vo_words_and_cutoff(vo_path, raw_vo_dur)
    meta, subtitles = build_subtitles_and_beats(vo_cutoff, whisper_words)
    synthesize_sfx_and_mix(vo_path, vo_cutoff, music_path, meta["beats"], meta["totalDuration"])

    timeline = {
        "fps": FPS,
        "width": WIDTH,
        "height": HEIGHT,
        "introFrames": 0,
        "outroFrames": 0,
        "totalFrames": meta["totalFrames"],
        "durationSeconds": meta["totalDuration"],
        "audioSrc": "audio/astrade_memory_vs_data_mix.mp3",
        "beats": meta["beats"],
        "subtitles": subtitles,
    }
    TIMELINE_OUT.parent.mkdir(parents=True, exist_ok=True)
    TIMELINE_OUT.write_text(json.dumps(timeline, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"[build] Wrote {MIX_OUT} and {TIMELINE_OUT} ({timeline['totalFrames']} frames / {timeline['durationSeconds']:.2f}s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
