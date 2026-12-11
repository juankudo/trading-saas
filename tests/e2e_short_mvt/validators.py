"""
Reusable strictly opaque-box validators for AsTrade Bilingual 9:16 Shorts ("Market VS Trader").

Constraints:
- Uses ONLY Python 3.15 stdlib, Pillow (PIL), Playwright sync API, and ffmpeg/ffprobe CLI tools.
- NEVER imports internal helpers/constants from scripts/* or content/*.
- All text and subprocess calls specify encoding="utf-8", errors="replace".
"""

from __future__ import annotations

import json
import re
import subprocess
import zipfile
from pathlib import Path
from typing import Any, Iterable

from PIL import Image, ImageChops, ImageStat
from playwright.sync_api import sync_playwright

# ---------------------------------------------------------------------------
# Canonical Workspace Paths & Contract Constants
# ---------------------------------------------------------------------------

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRATCH_DIR = REPO_ROOT / "scratch" / "short_market_vs_trader"
AUDIO_DIR = SCRATCH_DIR / "audio"
MANIFEST_PATH = AUDIO_DIR / "manifest_short_mvt.json"
VOICE_ES_PATH = AUDIO_DIR / "voice_es.mp3"
VOICE_EN_PATH = AUDIO_DIR / "voice_en.mp3"
SFX_DIR = SCRATCH_DIR / "sfx"
UI_ASSETS_DIR = SCRATCH_DIR / "ui_assets"

TEMPLATE_HTML_PATH = REPO_ROOT / "content" / "templates" / "short_market_vs_trader.html"
DELIVERABLES_DIR = REPO_ROOT / "content" / "deliverables" / "videos"
VIDEO_ES_PATH = DELIVERABLES_DIR / "AsTrade_Short_MarketVsTrader_ES.mp4"
VIDEO_EN_PATH = DELIVERABLES_DIR / "AsTrade_Short_MarketVsTrader_EN.mp4"
BUNDLE_ZIP_CANDIDATES = [
    REPO_ROOT / "astrade_short_market_vs_trader_bundle.zip",
    SCRATCH_DIR / "astrade_short_market_vs_trader_bundle.zip",
]

AUDIO_GENERATOR_SCRIPT = REPO_ROOT / "scripts" / "audio" / "generate_short_market_vs_trader_audio.py"
UI_CAPTURE_SCRIPT = REPO_ROOT / "scripts" / "render" / "capture_short_ui_assets.py"
RENDER_SCRIPT = REPO_ROOT / "scripts" / "render" / "render_short_market_vs_trader.py"
PACKAGER_SCRIPT = REPO_ROOT / "scripts" / "cloud" / "package_short_market_vs_trader_bundle.py"
REMOTE_RUNNER_SCRIPT = REPO_ROOT / "scripts" / "cloud" / "remote_runner_short_market_vs_trader.py"
COLAB_RUNNER_SCRIPT = REPO_ROOT / "scripts" / "cloud" / "run_colab_render_short_market_vs_trader.py"
AUDIT_SCRIPT = REPO_ROOT / "scripts" / "audit" / "audit_short_market_vs_trader.py"
CHANGELOG_PATH = REPO_ROOT / "CHANGELOG.md"

CANONICAL_LOGO_SVG = REPO_ROOT / "assets" / "logo" / "astrade-mark.svg"
CONTENT_LOGO_SVG = REPO_ROOT / "content" / "assets" / "brand" / "astrade-mark.svg"
CANONICAL_BGM_PATHS = [
    REPO_ROOT / "media" / "video1_assets" / "music" / "happy-beats-business-moves-vol-1-by-ende-dot-app.mp3",
    REPO_ROOT / "content" / "assets" / "music" / "happy-beats-business-moves-vol-1-by-ende-dot-app.mp3",
]
COLAB_EXE_CANDIDATE = Path(
    r"C:\Users\Juan\AppData\Local\Python\pythoncore-3.15-64\Scripts\colab.exe"
)

MAX_BUNDLE_BYTES = 10 * 1024 * 1024  # 10,485,760 bytes

CANONICAL_SCENE_IDS = [
    "hook_beatdown",
    "bell_pivot",
    "pillar_drawdown",
    "pillar_calculator",
    "pillar_journal",
    "pillar_backtesting",
    "knockout_cta",
]

REQUIRED_UI_ASSET_FILES = [
    "ui_drawdown_rules.png",
    "ui_calculator_pro.png",
    "ui_journal_analytics.png",
    "ui_backtesting_lab.png",
]

EXPECTED_VOICES = {
    "es": "es-MX-JorgeNeural",
    "en": "en-US-ChristopherNeural",
}

# Canonical 12-brand white-label policy (sorted longest-first)
PROHIBITED_BRANDS = sorted(
    [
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
    ],
    key=len,
    reverse=True,
)
_WHITE_LABEL_PATTERNS = [
    (brand, re.compile(rf"\b{re.escape(brand)}\b", re.IGNORECASE))
    for brand in PROHIBITED_BRANDS
]

# R2 Spanish Phonetics Rules
_RAW_EN_TERM_PATTERNS = [
    ("trader(s)", re.compile(r"\btraders?\b", re.IGNORECASE)),
    ("trading", re.compile(r"\btrading\b", re.IGNORECASE)),
    ("drawdown(s)", re.compile(r"\bdrawdowns?\b", re.IGNORECASE)),
    ("stop-loss(es)", re.compile(r"\bstop[\s-]?loss(?:es)?\b", re.IGNORECASE)),
    ("take-profit(s)", re.compile(r"\btake[\s-]?profits?\b", re.IGNORECASE)),
    ("backtesting", re.compile(r"\bback[\s-]?test(?:ing|s)?\b", re.IGNORECASE)),
    ("profit-split(s)", re.compile(r"\bprofit[\s-]?splits?\b", re.IGNORECASE)),
    ("payout(s)", re.compile(r"\bpay[\s-]?outs?\b", re.IGNORECASE)),
    ("dashboard(s)", re.compile(r"\bdashboards?\b", re.IGNORECASE)),
]

_COLLISION_OR_MALFORMED_PHONETIC_PATTERNS = [
    ("As Tréid / As-Tréid collision", re.compile(r"\bas[\s-]?tréid\b", re.IGNORECASE)),
    ("unadapted AsTrade", re.compile(r"\bastrade\b", re.IGNORECASE)),
    ("malformed baktésting (missing hyphen/accent)", re.compile(r"\bbak[\s-]?t[eé]sting\b|\bbák\s+t[eé]sting\b", re.IGNORECASE)),
    ("malformed stóp los (missing hyphen)", re.compile(r"\bst[oó]p\s+los+\b", re.IGNORECASE)),
    ("malformed téik prófit (missing hyphen)", re.compile(r"\bt[eé]ik\s+pr[oó]fit\b", re.IGNORECASE)),
    ("malformed prófit split (missing hyphen)", re.compile(r"\bpr[oó]fit\s+split\b", re.IGNORECASE)),
    ("unaccented treider/treiding", re.compile(r"\btreid(?:er|ers|ing)\b", re.IGNORECASE)),
    ("unaccented droudaun", re.compile(r"\bdroudaun\b", re.IGNORECASE)),
    ("unaccented peiaut", re.compile(r"\bpeiaut\b", re.IGNORECASE)),
    ("unaccented dashbord", re.compile(r"\bdashbord\b", re.IGNORECASE)),
]

_REQUIRED_PHONETIC_MAP = [
    ("trader/traders -> tréider/tréiders", re.compile(r"\btraders?\b", re.IGNORECASE), re.compile(r"\btréiders?\b", re.IGNORECASE)),
    ("trading -> tréiding", re.compile(r"\btrading\b", re.IGNORECASE), re.compile(r"\btréiding\b", re.IGNORECASE)),
    ("drawdown -> dróudaun", re.compile(r"\bdrawdowns?\b", re.IGNORECASE), re.compile(r"\bdróudaun(?:s)?\b", re.IGNORECASE)),
    ("stop-loss -> stóp-los", re.compile(r"\bstop[\s-]?loss(?:es)?\b", re.IGNORECASE), re.compile(r"\bstóp-los\b", re.IGNORECASE)),
    ("take-profit -> téik-prófit", re.compile(r"\btake[\s-]?profits?\b", re.IGNORECASE), re.compile(r"\btéik-prófit\b", re.IGNORECASE)),
    ("backtesting -> bák-tésting", re.compile(r"\bback[\s-]?testing\b", re.IGNORECASE), re.compile(r"\bbák-tésting\b", re.IGNORECASE)),
    ("profit-split -> prófit-split", re.compile(r"\bprofit[\s-]?splits?\b", re.IGNORECASE), re.compile(r"\bprófit-split\b", re.IGNORECASE)),
    ("payout -> péiaut", re.compile(r"\bpay[\s-]?outs?\b", re.IGNORECASE), re.compile(r"\bpéiauts?\b", re.IGNORECASE)),
    ("dashboard -> dáshbord", re.compile(r"\bdashboards?\b", re.IGNORECASE), re.compile(r"\bdáshbords?\b", re.IGNORECASE)),
    ("AsTrade -> As Trade / As-Treid", re.compile(r"\bastrade\b", re.IGNORECASE), re.compile(r"\b(?:as\s+trade|as-treid)\b", re.IGNORECASE)),
]

_SPANISH_PROTECTED_WORDS = ["entrada", "ganancia", "estrategia", "parada"]


# ---------------------------------------------------------------------------
# Diagnostic Validation Errors (Subclass AssertionError for unittest)
# ---------------------------------------------------------------------------


class E2EValidationError(AssertionError):
    """Structured opaque-box validation failure with explicit diagnostic code."""

    def __init__(self, code: str, message: str):
        self.code = code
        super().__init__(f"[{code}] {message}")


def require_file(path: Path, description: str | None = None) -> Path:
    """Assert a live deliverable/file exists on disk without skipping."""
    if not path.exists():
        label = f" ({description})" if description else ""
        raise E2EValidationError(
            "MISSING_DELIVERABLE",
            f"Required artifact does not exist: {path}{label}",
        )
    return path


def find_bundle_zip() -> Path:
    """Locate the generated Colab bundle ZIP or fail with [MISSING_DELIVERABLE]."""
    for candidate in BUNDLE_ZIP_CANDIDATES:
        if candidate.exists():
            return candidate
    raise E2EValidationError(
        "MISSING_DELIVERABLE",
        "Colab bundle ZIP not found in expected locations: "
        + ", ".join(str(c) for c in BUNDLE_ZIP_CANDIDATES),
    )


def load_manifest(manifest_path: Path = MANIFEST_PATH) -> dict[str, Any]:
    """Load and sanity-check manifest_short_mvt.json."""
    require_file(manifest_path, "M1 audio & timeline manifest")
    try:
        raw = manifest_path.read_text(encoding="utf-8", errors="replace")
        data = json.loads(raw)
    except Exception as exc:
        raise E2EValidationError(
            "INVALID_MANIFEST",
            f"Failed to parse JSON manifest {manifest_path}: {exc}",
        ) from exc
    if not isinstance(data, dict):
        raise E2EValidationError("INVALID_MANIFEST", "Manifest root must be a JSON object.")
    return data


# ---------------------------------------------------------------------------
# Subprocess & FFmpeg/FFprobe Helpers
# ---------------------------------------------------------------------------


def run_cli(
    cmd: list[str],
    cwd: Path | None = None,
    timeout: int = 120,
) -> subprocess.CompletedProcess[str]:
    """Execute a subprocess safely on Windows with UTF-8 decoding."""
    return subprocess.run(
        cmd,
        cwd=str(cwd or REPO_ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
    )


def _parse_rate(rate_str: str | None) -> float:
    if not rate_str:
        return 0.0
    if "/" in rate_str:
        num, den = rate_str.split("/", 1)
        try:
            d = float(den)
            return float(num) / d if d != 0 else 0.0
        except ValueError:
            return 0.0
    try:
        return float(rate_str)
    except ValueError:
        return 0.0


def probe_media(path: Path) -> dict[str, Any]:
    """Inspect audio/video container & streams using ffprobe."""
    require_file(path, "media file")
    size = path.stat().st_size
    if size <= 0:
        raise E2EValidationError("INVALID_MEDIA", f"Media file is 0 bytes: {path}")

    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        "stream=index,codec_type,codec_name,width,height,r_frame_rate,avg_frame_rate,pix_fmt,channels,sample_rate,duration",
        "-show_entries",
        "format=duration,size,format_name",
        "-of",
        "json",
        str(path),
    ]
    res = run_cli(cmd, timeout=30)
    if res.returncode != 0:
        raise E2EValidationError(
            "INVALID_MEDIA",
            f"ffprobe failed on {path} (rc={res.returncode}): {res.stderr.strip()}",
        )
    try:
        data = json.loads(res.stdout)
    except json.JSONDecodeError as exc:
        raise E2EValidationError(
            "INVALID_MEDIA",
            f"ffprobe returned invalid JSON for {path}: {exc}",
        ) from exc

    streams = data.get("streams", [])
    fmt = data.get("format", {})
    if not streams:
        raise E2EValidationError("INVALID_MEDIA", f"No media streams detected in {path}")

    video_streams = [s for s in streams if s.get("codec_type") == "video"]
    audio_streams = [s for s in streams if s.get("codec_type") == "audio"]
    v_stream = video_streams[0] if video_streams else None
    a_stream = audio_streams[0] if audio_streams else None

    duration_raw = fmt.get("duration")
    if duration_raw is None and v_stream is not None:
        duration_raw = v_stream.get("duration")
    if duration_raw is None and a_stream is not None:
        duration_raw = a_stream.get("duration")
    try:
        duration = float(duration_raw)
    except (TypeError, ValueError):
        duration = 0.0

    fps = 0.0
    if v_stream:
        fps = _parse_rate(v_stream.get("r_frame_rate")) or _parse_rate(
            v_stream.get("avg_frame_rate")
        )

    return {
        "path": str(path),
        "size": size,
        "duration": duration,
        "format": fmt,
        "streams": streams,
        "video": v_stream,
        "audio": a_stream,
        "fps": fps,
    }


def _parse_float_safe(val: Any) -> float:
    if val is None:
        return float("-inf")
    s = str(val).strip().lower()
    if s in ("-inf", "inf", "nan", ""):
        return float("-inf") if s == "-inf" else float("nan")
    return float(s)


def measure_loudness(path: Path) -> dict[str, Any]:
    """
    Measure integrated LUFS, true peak (dBTP), and LRA via ffmpeg -vn.
    Uses loudnorm JSON output plus ebur128=peak=true cross-check.
    """
    require_file(path, "audio/video for loudness measurement")
    cmd_ln = [
        "ffmpeg",
        "-hide_banner",
        "-vn",
        "-i",
        str(path),
        "-af",
        "loudnorm=I=-15:TP=-1.0:LRA=11:print_format=json",
        "-f",
        "null",
        "-",
    ]
    res_ln = run_cli(cmd_ln, timeout=60)
    if res_ln.returncode != 0:
        raise E2EValidationError(
            "INVALID_MEDIA",
            f"ffmpeg loudnorm failed on {path}: {res_ln.stderr[-400:]}",
        )

    json_match = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", res_ln.stderr, re.DOTALL)
    loudnorm_data: dict[str, Any] = {}
    if json_match:
        try:
            loudnorm_data = json.loads(json_match.group(0))
        except json.JSONDecodeError:
            loudnorm_data = {}

    cmd_eb = [
        "ffmpeg",
        "-hide_banner",
        "-vn",
        "-i",
        str(path),
        "-af",
        "ebur128=peak=true",
        "-f",
        "null",
        "-",
    ]
    res_eb = run_cli(cmd_eb, timeout=60)
    eb_i = None
    eb_peak = None
    eb_lra = None
    if res_eb.returncode == 0:
        summary_idx = res_eb.stderr.rfind("Summary:")
        summary_txt = res_eb.stderr[summary_idx:] if summary_idx != -1 else res_eb.stderr
        m_i = re.search(r"\bI:\s*([-\d.]+|-inf)\s*LUFS", summary_txt)
        m_lra = re.search(r"\bLRA:\s*([-\d.]+)\s*LU", summary_txt)
        m_tp = re.search(r"(?:True\s+peak|Peak):\s*([-\d.]+|-inf)\s*dB(?:FS|TP)", summary_txt)
        if m_i:
            eb_i = _parse_float_safe(m_i.group(1))
        if m_lra:
            eb_lra = _parse_float_safe(m_lra.group(1))
        if m_tp:
            eb_peak = _parse_float_safe(m_tp.group(1))

    integrated_lufs = (
        _parse_float_safe(loudnorm_data.get("input_i"))
        if "input_i" in loudnorm_data
        else (eb_i if eb_i is not None else float("-inf"))
    )
    true_peak_dbtp = (
        _parse_float_safe(loudnorm_data.get("input_tp"))
        if "input_tp" in loudnorm_data
        else (eb_peak if eb_peak is not None else float("-inf"))
    )
    lra = (
        _parse_float_safe(loudnorm_data.get("input_lra"))
        if "input_lra" in loudnorm_data
        else (eb_lra if eb_lra is not None else 0.0)
    )

    return {
        "integrated_lufs": integrated_lufs,
        "true_peak_dbtp": true_peak_dbtp,
        "lra": lra,
        "ebur128_i": eb_i,
        "ebur128_peak": eb_peak,
        "raw_loudnorm": loudnorm_data,
    }


def detect_silence(
    path: Path, noise_db: float = -40.0, min_dur: float = 2.0
) -> list[dict[str, float]]:
    """Detect continuous silence segments >= min_dur using ffmpeg -vn silencedetect."""
    info = probe_media(path)
    cmd = [
        "ffmpeg",
        "-hide_banner",
        "-vn",
        "-i",
        str(path),
        "-af",
        f"silencedetect=noise={noise_db}dB:d={min_dur}",
        "-f",
        "null",
        "-",
    ]
    res = run_cli(cmd, timeout=60)
    if res.returncode != 0:
        raise E2EValidationError(
            "INVALID_MEDIA",
            f"ffmpeg silencedetect failed on {path}: {res.stderr[-400:]}",
        )

    events: list[dict[str, float]] = []
    current_start: float | None = None
    for line in res.stderr.splitlines():
        m_start = re.search(r"silence_start:\s*([-\d.]+)", line)
        if m_start:
            current_start = float(m_start.group(1))
            continue
        m_end = re.search(
            r"silence_end:\s*([-\d.]+)\s*\|\s*silence_duration:\s*([-\d.]+)", line
        )
        if m_end:
            end_s = float(m_end.group(1))
            dur_s = float(m_end.group(2))
            start_s = current_start if current_start is not None else max(0.0, end_s - dur_s)
            events.append({"start": start_s, "end": end_s, "duration": dur_s})
            current_start = None

    if current_start is not None:
        end_s = max(current_start, float(info["duration"]))
        dur_s = end_s - current_start
        if dur_s >= min_dur:
            events.append({"start": current_start, "end": end_s, "duration": dur_s})
    return events


# ---------------------------------------------------------------------------
# Frame Extraction & Pillow Pixel Inspection (Zero NumPy / Zero CV2)
# ---------------------------------------------------------------------------


def extract_frame(video_path: Path, sec: float, out_png: Path) -> Path:
    """Extract a single frame at `sec` seconds to `out_png` via ffmpeg."""
    require_file(video_path, "video file for frame extraction")
    out_png.parent.mkdir(parents=True, exist_ok=True)
    ts = max(0.0, float(sec))

    cmd_fast = [
        "ffmpeg",
        "-y",
        "-ss",
        f"{ts:.3f}",
        "-i",
        str(video_path),
        "-frames:v",
        "1",
        "-update",
        "1",
        "-q:v",
        "2",
        str(out_png),
    ]
    res = run_cli(cmd_fast, timeout=30)
    if not out_png.exists() or out_png.stat().st_size == 0:
        # Fallback for timestamps near EOF
        fallback_ts = max(0.0, ts - 0.1)
        cmd_exact = [
            "ffmpeg",
            "-y",
            "-i",
            str(video_path),
            "-ss",
            f"{fallback_ts:.3f}",
            "-frames:v",
            "1",
            "-update",
            "1",
            "-q:v",
            "2",
            str(out_png),
        ]
        res = run_cli(cmd_exact, timeout=30)

    if res.returncode != 0 or not out_png.exists() or out_png.stat().st_size == 0:
        raise E2EValidationError(
            "FRAME_EXTRACT_FAILED",
            f"Could not extract frame at {sec}s from {video_path}: {res.stderr[-300:]}",
        )
    return out_png


def analyze_frame_pixels(png_path: Path) -> dict[str, Any]:
    """
    Analyze a PNG frame using Pillow only:
    - dimensions (width, height)
    - grayscale mean luminance & stddev
    - AsTrade emerald pixel count (#059669, #10b981, #34d399) on 270x480 BOX thumbnail
    """
    require_file(png_path, "frame PNG")
    try:
        with Image.open(png_path) as im:
            rgb = im.convert("RGB")
            width, height = rgb.size
            gray = rgb.convert("L")
            stat_l = ImageStat.Stat(gray)
            mean_lum = float(stat_l.mean[0])
            stddev_lum = float(stat_l.stddev[0])

            small = rgb.resize((270, 480), Image.Resampling.BOX)
            raw_data = getattr(small, "get_flattened_data", small.getdata)()
            data_list = list(raw_data)
    except Exception as exc:
        raise E2EValidationError(
            "INVALID_IMAGE", f"Pillow failed to inspect {png_path}: {exc}"
        ) from exc

    targets = ((5, 150, 105), (16, 185, 129), (52, 211, 153))
    emerald_count = 0
    if data_list:
        if isinstance(data_list[0], (tuple, list)):
            for r, g, b in data_list:
                if (g > 90 and g > r + 25 and g > b + 10) or any(
                    (r - tr) ** 2 + (g - tg) ** 2 + (b - tb) ** 2 < 1800
                    for tr, tg, tb in targets
                ):
                    emerald_count += 1
        else:
            for idx in range(0, len(data_list) - 2, 3):
                r, g, b = data_list[idx], data_list[idx + 1], data_list[idx + 2]
                if (g > 90 and g > r + 25 and g > b + 10) or any(
                    (r - tr) ** 2 + (g - tg) ** 2 + (b - tb) ** 2 < 1800
                    for tr, tg, tb in targets
                ):
                    emerald_count += 1

    return {
        "width": width,
        "height": height,
        "mean_lum": mean_lum,
        "stddev_lum": stddev_lum,
        "variance_lum": stddev_lum * stddev_lum,
        "emerald_count": emerald_count,
    }


def frame_diff_score(png_a: Path, png_b: Path) -> float:
    """Compute mean RGB pixel difference (0..255) between two PNG frames via ImageChops."""
    require_file(png_a, "frame A")
    require_file(png_b, "frame B")
    with Image.open(png_a) as im_a, Image.open(png_b) as im_b:
        rgb_a = im_a.convert("RGB")
        rgb_b = im_b.convert("RGB")
        if rgb_a.size != rgb_b.size:
            rgb_b = rgb_b.resize(rgb_a.size, Image.Resampling.BOX)
        diff = ImageChops.difference(rgb_a, rgb_b)
        stat = ImageStat.Stat(diff)
        return float(sum(stat.mean) / 3.0)


# ---------------------------------------------------------------------------
# R2 ES Phonetics & White-Label Validators
# ---------------------------------------------------------------------------


def validate_es_phonetics(scenes: Iterable[dict[str, Any]]) -> None:
    """
    Strictly enforce R2 Spanish phonetics on `tts_input_text` across all ES scenes.
    - Rejects raw unadapted anglicisms (case-insensitive, plural, hyphen/space forms).
    - Rejects `As Tréid` / `As-Tréid` collision and malformed phonetic approximations.
    - Verifies required R2 spellings whenever the corresponding concept appears in display_text.
    - Verifies protected Spanish words (`entrada`, `ganancia`, `estrategia`, `parada`) are not corrupted.
    """
    scene_list = list(scenes)
    if not scene_list:
        raise E2EValidationError("PHONETIC_VIOLATION", "ES scenes list is empty.")

    violations: list[str] = []
    corpus_display: list[str] = []
    corpus_tts: list[str] = []

    for idx, sc in enumerate(scene_list):
        sid = sc.get("id", f"scene_{idx}")
        tts_text = str(sc.get("tts_input_text") or "")
        disp_text = str(sc.get("display_text") or "")
        if not tts_text.strip():
            violations.append(f"{sid}: empty tts_input_text")
            continue

        corpus_display.append(disp_text)
        corpus_tts.append(tts_text)

        for label, pat in _RAW_EN_TERM_PATTERNS:
            m = pat.search(tts_text)
            if m:
                violations.append(
                    f"{sid}: raw unadapted term '{m.group(0)}' ({label}) in tts_input_text"
                )

        for label, pat in _COLLISION_OR_MALFORMED_PHONETIC_PATTERNS:
            m = pat.search(tts_text)
            if m:
                violations.append(
                    f"{sid}: invalid phonetic token '{m.group(0)}' ({label}) in tts_input_text"
                )

        for label, disp_pat, req_tts_pat in _REQUIRED_PHONETIC_MAP:
            if disp_pat.search(disp_text) and not req_tts_pat.search(tts_text):
                violations.append(
                    f"{sid}: display_text references '{label.split(' -> ')[0]}' but tts_input_text lacks required '{label.split(' -> ')[1]}'"
                )

        for word in _SPANISH_PROTECTED_WORDS:
            if re.search(rf"\b{word}\b", disp_text, re.IGNORECASE):
                if not re.search(rf"\b{word}\b", tts_text, re.IGNORECASE):
                    violations.append(
                        f"{sid}: protected Spanish word '{word}' missing/corrupted in tts_input_text"
                    )

    joined_disp = " ".join(corpus_display)
    joined_tts = " ".join(corpus_tts)
    for label, disp_pat, req_tts_pat in _REQUIRED_PHONETIC_MAP:
        if disp_pat.search(joined_disp) and not req_tts_pat.search(joined_tts):
            violations.append(f"corpus: missing required phonetic spelling for {label}")

    if violations:
        raise E2EValidationError(
            "PHONETIC_VIOLATION",
            "R2 ES phonetic validation failed:\n - " + "\n - ".join(violations),
        )


def validate_white_label(
    text: str, source_name: str = "<text>", ignore_dom_ids: bool = False
) -> None:
    """
    Enforce the canonical 12-brand white-label policy (longest-first, word-boundary, case-insensitive).
    """
    scan_text = text
    if ignore_dom_ids:
        scan_text = re.sub(r'\bid\s*=\s*["\'][^"\']*["\']', "", scan_text)
    normalized = re.sub(r"\s+", " ", scan_text)

    hits: list[str] = []
    for brand, pat in _WHITE_LABEL_PATTERNS:
        if pat.search(normalized) or pat.search(scan_text):
            hits.append(brand)

    if hits:
        raise E2EValidationError(
            "WHITE_LABEL_VIOLATION",
            f"Prohibited third-party prop firm name(s) in {source_name}: {', '.join(hits)}",
        )


# ---------------------------------------------------------------------------
# Static + Playwright DOM / Safe-Zone / Zero-Blur / Typography Audit
# ---------------------------------------------------------------------------

_STATIC_CSS_BLUR_RE = re.compile(
    r"(?:backdrop-filter|-webkit-backdrop-filter|filter)\s*:\s*[^;{}]*\bblur\s*\(",
    re.IGNORECASE,
)
_STATIC_CLASS_BLUR_RE = re.compile(
    r"""class\s*=\s*["'][^"']*\b(?:backdrop-)?blur(?!-none\b)(?:-[a-z0-9\[\]]+)?\b""",
    re.IGNORECASE,
)


def scan_static_zero_blur(html_text: str, source_name: str = "HTML") -> None:
    """Static Zero-Blur CSS/Tailwind check."""
    if _STATIC_CSS_BLUR_RE.search(html_text):
        raise E2EValidationError(
            "ZERO_BLUR_VIOLATION",
            f"Prohibited CSS blur() rule found in {source_name}.",
        )
    if _STATIC_CLASS_BLUR_RE.search(html_text):
        raise E2EValidationError(
            "ZERO_BLUR_VIOLATION",
            f"Prohibited Tailwind blur class found in {source_name}.",
        )


def audit_html_dom_playwright(
    html_path: Path,
    lang: str = "es",
    timestamps: list[float] | None = None,
    require_subtitles_at: list[float] | None = None,
    expect_hook_at_zero: bool = True,
) -> dict[str, Any]:
    """
    Opaque-box Playwright Chromium (1080x1920) audit of an HTML stage.
    Verifies:
    - Zero pageerror & zero failed local asset requests
    - window.getShortMetadata() & window.seekTime(t)
    - Static + runtime getComputedStyle Zero-Blur
    - Platform safe zones (top 0-168px, bottom 1330-1920px, right x>=940 & y>=700 clear;
      visible text/buttons inside x:40..960, y:168..1330; subtitles inside x:60..940, y:180..1310)
    - Typography floors (headlines >= 74px, KPIs >= 88px, body/subtitles/labels >= 40px)
    - Zero horizontal overflow & zero unintended block/subtitle overlaps
    - AsTrade SVG/brand monogram (#app_astrade_grad or astrade-mark) & Frame 0 hook check
    """
    require_file(html_path, "HTML stage template")
    html_text = html_path.read_text(encoding="utf-8", errors="replace")
    scan_static_zero_blur(html_text, str(html_path))

    page_errors: list[str] = []
    failed_requests: list[str] = []
    url = f"{html_path.resolve().as_uri()}?lang={lang}"

    samples_out: list[dict[str, Any]] = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            viewport={"width": 1080, "height": 1920},
            device_scale_factor=1,
        )
        page = context.new_page()
        page.on("pageerror", lambda err: page_errors.append(str(err)))
        page.on(
            "requestfailed",
            lambda req: failed_requests.append(
                f"{req.url} -> {req.failure or 'failed'}"
            ),
        )

        page.goto(url, wait_until="domcontentloaded", timeout=30000)
        page.wait_for_timeout(350)
        page.evaluate("() => document.fonts ? document.fonts.ready : Promise.resolve()")

        has_api = page.evaluate(
            "() => typeof window.seekTime === 'function' && typeof window.getShortMetadata === 'function'"
        )
        if not has_api:
            browser.close()
            raise E2EValidationError(
                "HTML_CONTRACT_VIOLATION",
                f"{html_path} missing window.seekTime() or window.getShortMetadata().",
            )

        meta = page.evaluate("() => window.getShortMetadata()")
        if not isinstance(meta, dict) or "durationSec" not in meta or "sceneCount" not in meta:
            browser.close()
            raise E2EValidationError(
                "HTML_CONTRACT_VIOLATION",
                f"window.getShortMetadata() returned invalid payload: {meta}",
            )

        # Verify AsTrade SVG monogram or astrade-mark image
        brand_check = page.evaluate(
            """() => {
                const grad = document.querySelector('#app_astrade_grad, #astrade_grad');
                const svg = grad ? grad.closest('svg') : document.querySelector('svg[data-brand="astrade"], header svg');
                if (svg && grad) {
                    const r = svg.getBoundingClientRect();
                    if (r.width > 0 && r.height > 0) return {ok: true, kind: 'inline_svg', w: r.width, h: r.height};
                }
                const imgs = Array.from(document.querySelectorAll('img'));
                for (const img of imgs) {
                    if ((img.getAttribute('src') || '').toLowerCase().includes('astrade')) {
                        const r = img.getBoundingClientRect();
                        if (img.complete && img.naturalWidth > 0 && r.width > 0 && r.height > 0) {
                            return {ok: true, kind: 'img', w: r.width, h: r.height};
                        }
                    }
                }
                return {ok: false, msg: 'Missing visible AsTrade SVG (#app_astrade_grad) or astrade-mark logo'};
            }"""
        )
        if not brand_check.get("ok"):
            browser.close()
            raise E2EValidationError(
                "BRAND_ASSET_MISSING",
                f"{brand_check.get('msg')} in {html_path} (?lang={lang})",
            )

        # Verify broken images anywhere in DOM
        broken_imgs = page.evaluate(
            """() => {
                const out = [];
                document.querySelectorAll('img').forEach(img => {
                    const src = img.getAttribute('src') || '';
                    if (src && (!img.complete || img.naturalWidth === 0)) {
                        out.push(src);
                    }
                });
                return out;
            }"""
        )
        if broken_imgs:
            browser.close()
            raise E2EValidationError(
                "BROKEN_IMAGE_ASSET",
                f"Broken <img> asset(s) in {html_path}: {broken_imgs}",
            )

        # Verify dark canvas background
        bg_info = page.evaluate(
            """() => {
                const bodyBg = window.getComputedStyle(document.body).backgroundColor;
                const htmlBg = window.getComputedStyle(document.documentElement).backgroundColor;
                return {bodyBg, htmlBg};
            }"""
        )

        dur = float(meta.get("durationSec") or 30.0)
        ts_list = list(timestamps) if timestamps is not None else [0.0, min(5.0, dur * 0.2), min(dur * 0.5, dur - 1.0), max(0.0, dur - 0.5)]
        req_sub_set = set(round(float(x), 3) for x in (require_subtitles_at or []))

        for t in ts_list:
            page.evaluate(f"() => window.seekTime({float(t):.4f})")
            page.wait_for_timeout(120)
            step_meta = page.evaluate("() => window.getShortMetadata()")

            dom_res = page.evaluate(
                """() => {
                    const isVisible = (el) => {
                        if (!el) return false;
                        if (el.closest('[aria-hidden="true"], [data-decorative="true"]')) return false;
                        let cur = el;
                        while (cur && cur.nodeType === 1) {
                            const s = window.getComputedStyle(cur);
                            if (s.display === 'none' || s.visibility === 'hidden' || parseFloat(s.opacity) <= 0.05) {
                                return false;
                            }
                            cur = cur.parentElement;
                        }
                        const r = el.getBoundingClientRect();
                        return r.width > 0.5 && r.height > 0.5 && r.bottom > 0 && r.top < 1920 && r.right > 0 && r.left < 1080;
                    };

                    // 1. Runtime Zero-Blur
                    const blurViolations = [];
                    document.querySelectorAll('*').forEach(el => {
                        if (!isVisible(el)) return;
                        const s = window.getComputedStyle(el);
                        const f = s.filter || '';
                        const bf = s.backdropFilter || s.webkitBackdropFilter || '';
                        if (f.includes('blur(') || bf.includes('blur(')) {
                            blurViolations.push({tag: el.tagName, id: el.id, filter: f, backdropFilter: bf});
                        }
                    });

                    // 2. Visible text/button/subtitle leaf nodes: safe zones + typography
                    const safeViolations = [];
                    const fontViolations = [];
                    const leafRects = [];
                    const visibleTexts = [];
                    const candidates = document.querySelectorAll('h1, h2, h3, h4, p, span, div, a, button, label, strong, em, li');
                    candidates.forEach(el => {
                        if (el.closest('svg')) return;
                        if (!isVisible(el)) return;
                        const text = (el.innerText || '').trim();
                        if (!text) return;

                        // Check leaf node (no element children with text)
                        const hasTextChild = Array.from(el.children).some(ch => (ch.innerText || '').trim().length > 0 && isVisible(ch));
                        const s = window.getComputedStyle(el);
                        const fs = parseFloat(s.fontSize);
                        const r = el.getBoundingClientRect();

                        if (!hasTextChild) {
                            visibleTexts.push(text);
                            // Safe-zone check: top 0..168, bottom 1330..1920, right rail x>=940 && y>=700, core x:40..960
                            const inTop = r.top < 168 - 1;
                            const inBottom = r.bottom > 1330 + 1;
                            const inRightRail = r.right > 940 + 1 && r.bottom > 700;
                            const outLeftRight = r.left < 40 - 1 || r.right > 960 + 1;
                            if (inTop || inBottom || inRightRail || outLeftRight) {
                                safeViolations.push({
                                    id: el.id, tag: el.tagName, text: text.slice(0, 40),
                                    left: Math.round(r.left), top: Math.round(r.top),
                                    right: Math.round(r.right), bottom: Math.round(r.bottom)
                                });
                            }

                            // Subtitle strict safe-zone check
                            const isSub = el.id === 'karaoke-text' || el.closest('#karaoke-text, [data-track-kind="captions"], .subtitle-box');
                            if (isSub) {
                                if (r.left < 60 - 1 || r.right > 940 + 1 || r.top < 180 - 1 || r.bottom > 1310 + 1) {
                                    safeViolations.push({
                                        id: el.id || 'subtitle', tag: el.tagName, text: text.slice(0, 40),
                                        left: Math.round(r.left), top: Math.round(r.top),
                                        right: Math.round(r.right), bottom: Math.round(r.bottom),
                                        strictSubtitle: true
                                    });
                                }
                            }

                            // Typography floors
                            const isHeadline = el.matches('h1, h2, [data-role="headline"], .scene-title, #hook-title, #cta-title');
                            const isKpi = el.matches('[data-role="kpi"], .kpi-value, .text-8xl, .text-9xl');
                            if (isHeadline && fs < 74.0) {
                                fontViolations.push({role: 'headline', fs, min: 74, text: text.slice(0, 35), id: el.id});
                            } else if (isKpi && fs < 88.0) {
                                fontViolations.push({role: 'kpi', fs, min: 88, text: text.slice(0, 35), id: el.id});
                            } else if (fs < 40.0) {
                                fontViolations.push({role: 'body/subtitle', fs, min: 40, text: text.slice(0, 35), id: el.id});
                            }

                            leafRects.push({
                                el, id: el.id, tag: el.tagName, text: text.slice(0, 30),
                                left: r.left, top: r.top, right: r.right, bottom: r.bottom,
                                isSub: Boolean(isSub)
                            });
                        }
                    });

                    // 3. Horizontal overflow check
                    const overflows = [];
                    document.querySelectorAll('*').forEach(el => {
                        if (!isVisible(el)) return;
                        if (el.clientWidth > 0 && el.scrollWidth > el.clientWidth + 1) {
                            overflows.push({
                                tag: el.tagName, id: el.id,
                                scrollWidth: el.scrollWidth, clientWidth: el.clientWidth
                            });
                        }
                    });

                    // 4. Non-overlapping visible text leaf nodes (excluding ancestor/descendant)
                    const overlaps = [];
                    for (let i = 0; i < leafRects.length; i++) {
                        for (let j = i + 1; j < leafRects.length; j++) {
                            const a = leafRects[i];
                            const b = leafRects[j];
                            if (a.el.contains(b.el) || b.el.contains(a.el)) continue;
                            const xo = Math.max(0, Math.min(a.right, b.right) - Math.max(a.left, b.left));
                            const yo = Math.max(0, Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top));
                            if (xo > 2 && yo > 2) {
                                overlaps.push({
                                    a: a.text, b: b.text,
                                    xOverlap: Math.round(xo), yOverlap: Math.round(yo)
                                });
                            }
                        }
                    }

                    // 5. Subtitle text + rect
                    const subEl = document.querySelector('#karaoke-text, [data-track-kind="captions"], .subtitle-box');
                    let subText = '';
                    let subVisible = false;
                    let subRect = null;
                    if (subEl && isVisible(subEl)) {
                        subText = (subEl.innerText || '').trim();
                        subVisible = subText.length > 0;
                        const sr = subEl.getBoundingClientRect();
                        subRect = {left: sr.left, top: sr.top, right: sr.right, bottom: sr.bottom};
                    }

                    return {
                        blurViolations,
                        safeViolations,
                        fontViolations,
                        overflows,
                        overlaps,
                        visibleTexts,
                        subText,
                        subVisible,
                        subRect,
                        viewportOverflow: document.documentElement.scrollWidth > 1081
                    };
                }"""
            )

            if dom_res["blurViolations"]:
                browser.close()
                raise E2EValidationError(
                    "ZERO_BLUR_VIOLATION",
                    f"Runtime CSS blur detected at t={t}s (?lang={lang}): {dom_res['blurViolations']}",
                )
            if dom_res["safeViolations"]:
                browser.close()
                raise E2EValidationError(
                    "SAFE_ZONE_VIOLATION",
                    f"Safe-zone intrusion at t={t}s (?lang={lang}): {dom_res['safeViolations']}",
                )
            if dom_res["fontViolations"]:
                browser.close()
                raise E2EValidationError(
                    "FONT_FLOOR_VIOLATION",
                    f"Sub-floor font size at t={t}s (?lang={lang}): {dom_res['fontViolations']}",
                )
            if dom_res["overflows"] or dom_res["viewportOverflow"]:
                browser.close()
                raise E2EValidationError(
                    "OVERFLOW_VIOLATION",
                    f"Horizontal overflow at t={t}s (?lang={lang}): {dom_res['overflows']}",
                )
            if dom_res["overlaps"]:
                browser.close()
                raise E2EValidationError(
                    "OVERLAP_VIOLATION",
                    f"Overlapping UI/text elements at t={t}s (?lang={lang}): {dom_res['overlaps']}",
                )

            if round(float(t), 3) == 0.0 and expect_hook_at_zero:
                joined_vis = " ".join(dom_res["visibleTexts"]).strip()
                non_brand = re.sub(r"\bAs\s*Trade\b", "", joined_vis, flags=re.IGNORECASE).strip()
                if not non_brand:
                    browser.close()
                    raise E2EValidationError(
                        "EMPTY_FRAME_ZERO",
                        f"Frame 0 at t=0s has no visible hook copy beyond brand logo (?lang={lang}).",
                    )

            if round(float(t), 3) in req_sub_set and not dom_res["subVisible"]:
                browser.close()
                raise E2EValidationError(
                    "MISSING_SUBTITLE",
                    f"Subtitle/karaoke element empty or invisible at speech timestamp t={t}s (?lang={lang}).",
                )

            samples_out.append(
                {
                    "t": float(t),
                    "metadata": step_meta,
                    "visibleTexts": dom_res["visibleTexts"],
                    "subText": dom_res["subText"],
                    "subVisible": dom_res["subVisible"],
                    "subRect": dom_res["subRect"],
                }
            )

        browser.close()

    if page_errors:
        raise E2EValidationError(
            "PLAYWRIGHT_PAGE_ERROR",
            f"Uncaught JS pageerror(s) in {html_path} (?lang={lang}): {page_errors}",
        )
    if failed_requests:
        raise E2EValidationError(
            "BROKEN_NETWORK_REQUEST",
            f"Failed local/asset request(s) in {html_path} (?lang={lang}): {failed_requests}",
        )

    return {
        "metadata": meta,
        "brand": brand_check,
        "bg": bg_info,
        "samples": samples_out,
    }


# ---------------------------------------------------------------------------
# ZIP Bundle Inspector
# ---------------------------------------------------------------------------


def inspect_zip_bundle(
    zip_path: Path,
    required_members: list[str] | None = None,
    verify_manifest_refs: bool = True,
) -> dict[str, Any]:
    """
    Validate Colab ZIP bundle (< 10 MB, CRC integrity, no prohibited binaries/caches,
    required members present, and manifest audio/SFX paths resolve inside ZIP).
    """
    require_file(zip_path, "Colab ZIP bundle")
    size = zip_path.stat().st_size
    if size <= 0:
        raise E2EValidationError("INVALID_BUNDLE", f"ZIP bundle is empty: {zip_path}")
    if size >= MAX_BUNDLE_BYTES:
        raise E2EValidationError(
            "BUNDLE_TOO_LARGE",
            f"ZIP bundle {zip_path} is {size} bytes (>= {MAX_BUNDLE_BYTES} bytes / 10 MB limit).",
        )

    try:
        with zipfile.ZipFile(zip_path, "r") as zf:
            bad_crc = zf.testzip()
            if bad_crc is not None:
                raise E2EValidationError(
                    "CORRUPT_BUNDLE", f"CRC failure inside ZIP on member: {bad_crc}"
                )
            names = [n.replace("\\", "/") for n in zf.namelist()]
            name_set = set(names)

            prohibited_hits = [
                n
                for n in names
                if n.lower().endswith((".mp4", ".webm", ".pyc", ".pyo"))
                or "/__pycache__/" in f"/{n}"
                or n.startswith("__pycache__/")
                or n.startswith(".git/")
            ]
            if prohibited_hits:
                raise E2EValidationError(
                    "PROHIBITED_BUNDLE_MEMBER",
                    f"Prohibited heavy/cache files found in ZIP: {prohibited_hits[:10]}",
                )

            if required_members:
                missing = [
                    m.replace("\\", "/")
                    for m in required_members
                    if m.replace("\\", "/") not in name_set
                ]
                if missing:
                    raise E2EValidationError(
                        "MISSING_BUNDLE_MEMBER",
                        f"Missing required member(s) in ZIP: {missing}",
                    )

            if verify_manifest_refs:
                manifest_key = "scratch/short_market_vs_trader/audio/manifest_short_mvt.json"
                if manifest_key in name_set:
                    manifest_obj = json.loads(
                        zf.read(manifest_key).decode("utf-8", errors="replace")
                    )
                    missing_refs: list[str] = []
                    for lang_key in ("es", "en"):
                        lang_block = manifest_obj.get(lang_key, {})
                        audio_rel = str(lang_block.get("audio_file") or "").replace("\\", "/").lstrip("./")
                        if audio_rel and audio_rel not in name_set:
                            missing_refs.append(audio_rel)
                        for sfx_ev in lang_block.get("sfx_events", []):
                            sfx_rel = str(sfx_ev.get("file") or "").replace("\\", "/").lstrip("./")
                            if sfx_rel and sfx_rel not in name_set:
                                missing_refs.append(sfx_rel)
                    if missing_refs:
                        raise E2EValidationError(
                            "MISSING_BUNDLE_MEMBER",
                            f"Manifest-referenced audio/SFX paths missing from ZIP: {missing_refs}",
                        )
    except zipfile.BadZipFile as exc:
        raise E2EValidationError(
            "CORRUPT_BUNDLE", f"Invalid ZIP archive {zip_path}: {exc}"
        ) from exc

    return {"path": str(zip_path), "size": size, "members": names}
