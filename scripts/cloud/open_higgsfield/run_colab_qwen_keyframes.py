#!/usr/bin/env python3
"""Local Colab L4 orchestrator to generate 5 clean 9:16 3D keyframes via Qwen-Image-Edit 2509."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile

REPO_ROOT = Path(__file__).resolve().parents[3]
COLAB_RUNNER_REF = REPO_ROOT / ".agents" / "skills" / "google-colab-runner" / "references"
NODES_LOCK = COLAB_RUNNER_REF / "custom-nodes.lock.json"
MODELS_JSON = COLAB_RUNNER_REF / "models.json"
BASE_WF_PATH = REPO_ROOT / ".agents" / "skills" / "image-edit" / "workflows" / "qwen_edit_2509_angle_lightning.api.json"
PROD_DIR = REPO_ROOT / "content" / "productions" / "memory_vs_data_3d"
REF_IMAGE = PROD_DIR / "inputs" / "reference_split_3d.jpg"
KEYFRAMES_DIR = PROD_DIR / "keyframes"
REMOTE_RUNNER = Path(__file__).resolve().parent / "remote_runner_qwen_keyframes.py"
SESSION_NAME = "open-higgsfield-keyframes"

MODEL_KEYS = (
    "qwen_image_edit_2509_fp8_e4m3fn.safetensors",
    "qwen_2.5_vl_7b_fp8_scaled.safetensors",
    "qwen_image_vae.safetensors",
    "Qwen-Image-Edit-2509-Lightning-8steps-V1.0-bf16.safetensors",
)

KEYFRAME_JOBS = [
    {
        "id": "s01_split_hook",
        "filename": "s01_split_hook.png",
        "seed": 1001,
        "prompt": (
            "Remove every single word, title box, caption box, thought bubble, logo, and calendar text or number from this entire image. "
            "Keep the exact same 3D Pixar-style split-screen composition, both characters, poses, outfits, glowing cyan center divider line, "
            "warm confetti clutter on the left, blank white desk calendar with empty white pages, and cool midnight-blue office with clean "
            "abstract glowing cyan and emerald charts without any text or letters on the monitor on the right."
        ),
    },
    {
        "id": "s02_memory_bias",
        "filename": "s02_memory_bias.png",
        "seed": 1002,
        "prompt": (
            "Keep the exact same 3D Pixar-style young male trader from the left side with tousled brown hair, colorful striped party hat, "
            "and white t-shirt, now framed in a full vertical 9:16 warm amber tungsten room with no split screen. He is enthusiastically hugging "
            "his desktop monitor with a euphoric happy grin as golden confetti falls around a cluttered wooden desk with stacked mugs, crumpled "
            "blank notes, and a blank white desk calendar with no numbers. The monitor shows a single glowing green candlestick silhouette with no text. "
            "Strictly no words, letters, numbers, or captions anywhere."
        ),
    },
    {
        "id": "s03_astrade_reality",
        "filename": "s03_astrade_reality.png",
        "seed": 1003,
        "prompt": (
            "Keep the exact same 3D Pixar-style young male trader from the right side with tousled brown hair and neat light-blue rolled-sleeve shirt, "
            "now framed in a full vertical 9:16 over-the-shoulder cinematic shot in the cool midnight-blue night office with no split screen. "
            "He looks seriously and intently at a wide floating dark-glass holographic monitor showing purely abstract glowing red warning bars and "
            "cyan-emerald analytics waveforms with zero text, zero letters, and zero numbers, casting cool cyan rim light onto his face. "
            "Clean desk with modern lamp and dark night city window."
        ),
    },
    {
        "id": "s04_solution_2027",
        "filename": "s04_solution_2027.png",
        "seed": 1004,
        "prompt": (
            "Keep the exact same 3D Pixar-style young male trader from the right side with tousled brown hair and neat light-blue rolled-sleeve shirt, "
            "now framed in a full vertical 9:16 three-quarter medium shot in the serene midnight-blue night office with no split screen. "
            "He looks relieved and gently smiling with clarity as his hand taps his keyboard in front of a glowing glass monitor displaying a clean "
            "smooth rising emerald-green trend line over a subtle dark grid with zero text, zero letters, and zero numbers. Peaceful emerald and cyan accent lighting."
        ),
    },
    {
        "id": "s05_cta_close",
        "filename": "s05_cta_close.png",
        "seed": 1005,
        "prompt": (
            "Keep the exact same 3D Pixar-style young male trader from the right side with tousled brown hair and neat light-blue rolled-sleeve shirt, "
            "now framed in a full vertical 9:16 medium portrait in the midnight-blue night office with soft emerald bokeh and no split screen. "
            "He smiles warmly and confidently directly at the camera while gracefully closing a sleek dark matte aluminum laptop on his tidy desk; "
            "a soft radiant emerald-green geometric chevron light glows on the laptop lid with no text or letters. Clean dark headroom above and below. "
            "Strictly no words, letters, or logos anywhere."
        ),
    },
]


def find_colab_exe() -> Path:
    found = shutil.which("colab")
    if found:
        return Path(found)
    cand = Path(sys.executable).parent / "Scripts" / "colab.exe"
    if cand.is_file():
        return cand
    raise FileNotFoundError("`colab` CLI not found.")


def run_stream(cmd: list[str], desc: str, check: bool = True, env: dict[str, str] | None = None) -> int:
    print(f"\n>> {desc}...")
    proc = subprocess.Popen(
        [str(c) for c in cmd],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
        bufsize=1,
        env=env,
    )
    assert proc.stdout is not None
    for line in proc.stdout:
        print(line, end="", flush=True)
    proc.wait()
    if check and proc.returncode != 0:
        raise RuntimeError(f"Command failed (exit {proc.returncode}): {desc}")
    return proc.returncode


def build_job_config(drive_cache: bool = True) -> dict:
    lock_data = json.loads(NODES_LOCK.read_text(encoding="utf-8"))
    models_cat = json.loads(MODELS_JSON.read_text(encoding="utf-8"))["files"]
    base_wf = json.loads(BASE_WF_PATH.read_text(encoding="utf-8"))

    # Bypass lora1 (Multi-Angles LoRA) so only the 4 Apache-2.0 files are needed
    base_wf.pop("lora1", None)
    base_wf["lora"]["inputs"]["model"] = ["u", 0]

    model_specs = []
    for k in MODEL_KEYS:
        info = models_cat[k]
        model_specs.append(
            {
                "filename": k,
                "dir": info["dir"],
                "url": info["url"],
                "bytes": info.get("bytes"),
            }
        )

    return {
        "comfyui": lock_data["comfyui"],
        "drive_cache": drive_cache,
        "drive_cache_dir": "/content/drive/MyDrive/open-higgsfield-cache/models",
        "models": model_specs,
        "base_workflow": base_wf,
        "jobs": KEYFRAME_JOBS,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate 5 Qwen-Image-Edit 2509 keyframes in Google Colab")
    parser.add_argument(
        "--gpu",
        default="auto",
        choices=["auto", "G4", "A100", "L4", "H100", "T4"],
        help="Colab GPU accelerator ('auto' tries G4 -> A100 -> L4)",
    )
    parser.add_argument("--drive-cache", action="store_true", help="Opt-in interactive Google Drive cache (may open browser OAuth)")
    parser.add_argument("--no-drive-cache", action="store_true", help="Compatibility flag (headless local NVMe is now default)")
    args = parser.parse_args()

    t0 = time.time()
    if not REF_IMAGE.is_file():
        raise FileNotFoundError(f"Missing reference image: {REF_IMAGE}")
    KEYFRAMES_DIR.mkdir(parents=True, exist_ok=True)
    colab_exe = find_colab_exe()

    use_drive_cache = bool(args.drive_cache and not args.no_drive_cache)
    cfg = build_job_config(drive_cache=use_drive_cache)
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as tf:
        json.dump(cfg, tf, indent=1)
        cfg_tmp = Path(tf.name)

    subprocess.run([str(colab_exe), "stop", "-s", SESSION_NAME], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    gpu_candidates = ["G4", "A100", "L4"] if args.gpu == "auto" else [args.gpu]
    assign_env = {**os.environ, "COLAB_CLI_RETRY_BACKOFF": "3"}
    assigned_gpu: str | None = None
    for cand_gpu in gpu_candidates:
        rc = run_stream(
            [str(colab_exe), "new", "-s", SESSION_NAME, "--gpu", cand_gpu],
            f"Intentando asignar VM Google Colab GPU {cand_gpu}",
            check=False,
            env=assign_env,
        )
        if rc == 0:
            assigned_gpu = cand_gpu
            print(f"\n[OK] VM asignada con GPU {assigned_gpu}", flush=True)
            break
    if not assigned_gpu:
        cfg_tmp.unlink(missing_ok=True)
        print(f"\n[ERROR] No hay GPU disponible en Colab ({', '.join(gpu_candidates)}: Service Unavailable). 0 CU gastados.")
        return 1

    try:
        time.sleep(3)
        if use_drive_cache:
            print("\n>> Montando Google Drive para caché de modelos (timeout 60s)...")
            try:
                dm = subprocess.run(
                    [str(colab_exe), "drivemount", "-s", SESSION_NAME, "/content/drive"],
                    timeout=60,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                )
                if dm.returncode != 0:
                    print("[warn] Falló colab drivemount; se continuará con disco local NVMe de la VM.")
            except subprocess.TimeoutExpired:
                print("[warn] colab drivemount superó 60s (OAuth pendiente en navegador); continuando en NVMe local.")
                cfg["drive_cache"] = False
                cfg_tmp.write_text(json.dumps(cfg, indent=1), encoding="utf-8")

        run_stream([str(colab_exe), "upload", "-s", SESSION_NAME, str(REF_IMAGE), "/content/reference_split_3d.jpg"], "Subiendo imagen de referencia")
        run_stream([str(colab_exe), "upload", "-s", SESSION_NAME, str(cfg_tmp), "/content/qwen_kf_job.json"], "Subiendo config de 5 keyframes")
        run_stream([str(colab_exe), "upload", "-s", SESSION_NAME, str(REMOTE_RUNNER), "/content/remote_runner_qwen_keyframes.py"], "Subiendo runner Qwen")

        run_stream(
            [str(colab_exe), "exec", "-s", SESSION_NAME, "-f", str(REMOTE_RUNNER), "--timeout", "0"],
            "Ejecutando Qwen-Image-Edit 2509 (5 keyframes 9:16)",
        )

        out_zip = KEYFRAMES_DIR / "ohs_keyframes.zip"
        run_stream(
            [str(colab_exe), "download", "-s", SESSION_NAME, "/content/ohs_keyframes.zip", str(out_zip)],
            "Descargando 5 keyframes desde Colab",
        )
        with zipfile.ZipFile(out_zip, "r") as zf:
            zf.extractall(KEYFRAMES_DIR)
        out_zip.unlink(missing_ok=True)
    finally:
        cfg_tmp.unlink(missing_ok=True)
        print(f"\n>> Liberando sesión Google Colab '{SESSION_NAME}'...")
        subprocess.run([str(colab_exe), "stop", "-s", SESSION_NAME], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    print(f"\nQWEN KEYFRAMES COMPLETED IN {time.time() - t0:.1f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
