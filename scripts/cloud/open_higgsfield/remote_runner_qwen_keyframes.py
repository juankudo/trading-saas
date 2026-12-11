#!/usr/bin/env python3
"""Remote runner inside Google Colab L4 for generating 5 clean 9:16 keyframes via Qwen-Image-Edit 2509."""

from __future__ import annotations

import copy
import json
import mimetypes
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time
import urllib.parse
import urllib.request
import uuid
import zipfile

JOB_CFG_PATH = Path("/content/qwen_kf_job.json")
REF_IMAGE_PATH = Path("/content/reference_split_3d.jpg")
COMFY_DIR = Path("/content/ComfyUI")
COMFY_LOG = Path("/content/comfyui.log")
OUT_DIR = Path("/content/kf_out")
OUT_ZIP = Path("/content/ohs_keyframes.zip")
TORCH_SKIP_RE = re.compile(r"^(torch|torchvision|torchaudio|xformers)([<>=!~\[\s]|$)", re.I)


def sh(cmd: list[str], cwd: Path | None = None, check: bool = True) -> subprocess.CompletedProcess:
    print(f"  $ {' '.join(cmd)}", flush=True)
    proc = subprocess.run(cmd, cwd=str(cwd) if cwd else None)
    if check and proc.returncode != 0:
        raise RuntimeError(f"Command failed (exit {proc.returncode}): {' '.join(cmd)}")
    return proc


def install_filtered_requirements(req_path: Path) -> None:
    if not req_path.is_file():
        return
    kept = []
    for raw in req_path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or TORCH_SKIP_RE.match(line):
            continue
        kept.append(line)
    if not kept:
        return
    tmp = Path("/tmp/comfy_core_reqs.txt")
    tmp.write_text("\n".join(kept) + "\n", encoding="utf-8")
    sh([sys.executable, "-m", "pip", "install", "-q", "-r", str(tmp)], check=False)


def ensure_comfyui(comfy_info: dict) -> None:
    repo = comfy_info.get("repo", "https://github.com/comfyanonymous/ComfyUI")
    commit = comfy_info.get("commit")
    if not (COMFY_DIR / "main.py").is_file():
        if COMFY_DIR.exists():
            shutil.rmtree(COMFY_DIR)
        sh(["git", "clone", repo, str(COMFY_DIR)])
    if commit:
        sh(["git", "fetch", "--depth", "1", "origin", commit], cwd=COMFY_DIR, check=False)
        sh(["git", "checkout", commit], cwd=COMFY_DIR, check=False)
    install_filtered_requirements(COMFY_DIR / "requirements.txt")


def setup_drive_model_cache(drive_cache: bool, drive_cache_dir: str, subdirs: set[str]) -> None:
    models_root = COMFY_DIR / "models"
    models_root.mkdir(parents=True, exist_ok=True)
    if not drive_cache:
        return
    if not Path("/content/drive/MyDrive").is_dir():
        print("[warn] /content/drive/MyDrive not mounted; using local Colab disk.", flush=True)
        return
    cache_base = Path(drive_cache_dir)
    cache_base.mkdir(parents=True, exist_ok=True)
    print(f"Using Google Drive cache: {cache_base}", flush=True)
    for sub in sorted(subdirs | {"diffusion_models", "text_encoders", "vae", "loras"}):
        drive_sub = cache_base / sub
        drive_sub.mkdir(parents=True, exist_ok=True)
        local_sub = models_root / sub
        if local_sub.is_symlink():
            if local_sub.resolve() == drive_sub.resolve():
                continue
            local_sub.unlink()
        elif local_sub.is_dir():
            for item in local_sub.iterdir():
                dst = drive_sub / item.name
                if not dst.exists():
                    shutil.move(str(item), str(dst))
            shutil.rmtree(local_sub)
        local_sub.symlink_to(drive_sub, target_is_directory=True)


def download_models(model_specs: list[dict]) -> None:
    for m in model_specs:
        fname = m["filename"]
        rel_dir = m["dir"]
        url = m["url"]
        expected = m.get("bytes")
        dst_dir = COMFY_DIR / "models" / rel_dir
        dst_dir.mkdir(parents=True, exist_ok=True)
        dst_file = dst_dir / fname
        if dst_file.is_file() and dst_file.stat().st_size > 0:
            if not expected or abs(dst_file.stat().st_size - expected) < 4096:
                print(f"  [cache hit] {rel_dir}/{fname}", flush=True)
                continue
        print(f"  [download] {rel_dir}/{fname} ...", flush=True)
        req = urllib.request.Request(url, headers={"User-Agent": "open-higgsfield-keyframes/1.0"})
        tmp_file = dst_file.with_suffix(dst_file.suffix + ".part")
        with urllib.request.urlopen(req, timeout=180) as resp, open(tmp_file, "wb") as out_f:
            shutil.copyfileobj(resp, out_f, length=4 * 1024 * 1024)
        os.replace(tmp_file, dst_file)
        print(f"  [saved] {rel_dir}/{fname} ({dst_file.stat().st_size / 1e9:.2f} GB)", flush=True)


def start_comfyui() -> subprocess.Popen:
    log_f = open(COMFY_LOG, "w", encoding="utf-8")
    proc = subprocess.Popen(
        [sys.executable, "main.py", "--listen", "127.0.0.1", "--port", "8188"],
        cwd=str(COMFY_DIR),
        stdout=log_f,
        stderr=subprocess.STDOUT,
    )
    deadline = time.time() + 180
    while time.time() < deadline:
        if proc.poll() is not None:
            break
        try:
            with urllib.request.urlopen("http://127.0.0.1:8188/system_stats", timeout=3) as r:
                if r.status == 200:
                    print("ComfyUI is UP at http://127.0.0.1:8188", flush=True)
                    return proc
        except Exception:
            time.sleep(2)
    tail = "\n".join(COMFY_LOG.read_text(encoding="utf-8", errors="replace").splitlines()[-60:]) if COMFY_LOG.is_file() else ""
    raise RuntimeError(f"ComfyUI failed to start:\n{tail}")


def upload_image(path: Path) -> str:
    boundary = uuid.uuid4().hex
    ctype = mimetypes.guess_type(path.name)[0] or "image/jpeg"
    data = path.read_bytes()
    body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="image"; filename="{path.name}"\r\n'
        f"Content-Type: {ctype}\r\n\r\n"
    ).encode("utf-8") + data + f"\r\n--{boundary}\r\nContent-Disposition: form-data; name=\"overwrite\"\r\n\r\ntrue\r\n--{boundary}--\r\n".encode("utf-8")
    req = urllib.request.Request(
        "http://127.0.0.1:8188/upload/image",
        data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        res = json.loads(r.read().decode("utf-8"))
    return res["name"]


def run_prompt_and_save(wf: dict, out_path: Path, timeout_s: int = 300) -> None:
    payload = json.dumps({"prompt": wf}).encode("utf-8")
    req = urllib.request.Request(
        "http://127.0.0.1:8188/prompt",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        prompt_id = json.loads(r.read().decode("utf-8"))["prompt_id"]

    deadline = time.time() + timeout_s
    while time.time() < deadline:
        with urllib.request.urlopen(f"http://127.0.0.1:8188/history/{prompt_id}", timeout=15) as r:
            hist = json.loads(r.read().decode("utf-8"))
        if prompt_id in hist:
            entry = hist[prompt_id]
            st = (entry.get("status") or {}).get("status_str")
            if st == "error":
                raise RuntimeError(f"ComfyUI execution error on {out_path.name}: {json.dumps(entry.get('status'))}")
            outputs = entry.get("outputs") or {}
            for node_out in outputs.values():
                imgs = node_out.get("images") or []
                if imgs:
                    img_info = imgs[0]
                    qs = urllib.parse.urlencode(
                        {
                            "filename": img_info["filename"],
                            "subfolder": img_info.get("subfolder", ""),
                            "type": img_info.get("type", "output"),
                        }
                    )
                    with urllib.request.urlopen(f"http://127.0.0.1:8188/view?{qs}", timeout=60) as ir:
                        out_path.write_bytes(ir.read())
                    return
        time.sleep(2)
    raise TimeoutError(f"Timed out waiting for {out_path.name} ({prompt_id})")


def main() -> int:
    print("=" * 70)
    print("COLAB L4 — QWEN-IMAGE-EDIT 2509 KEYFRAME GENERATOR (9:16)")
    print("=" * 70)
    cfg = json.loads(JOB_CFG_PATH.read_text(encoding="utf-8"))
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    ensure_comfyui(cfg["comfyui"])
    model_specs = cfg["models"]
    setup_drive_model_cache(bool(cfg.get("drive_cache", True)), cfg["drive_cache_dir"], {m["dir"] for m in model_specs})
    download_models(model_specs)

    comfy_proc = start_comfyui()
    try:
        ref_name = upload_image(REF_IMAGE_PATH)
        print(f"Uploaded reference image as '{ref_name}'", flush=True)
        base_wf = cfg["base_workflow"]

        for idx, job in enumerate(cfg["jobs"], start=1):
            wf = copy.deepcopy(base_wf)
            wf["img1"]["inputs"]["image"] = ref_name
            wf["s1"]["inputs"]["width"] = 752
            wf["s1"]["inputs"]["height"] = 1328
            wf["pos"]["inputs"]["prompt"] = job["prompt"]
            wf["k"]["inputs"]["seed"] = int(job["seed"])
            wf["save"]["inputs"]["filename_prefix"] = job["id"]

            out_png = OUT_DIR / job["filename"]
            t0 = time.time()
            print(f"\n[{idx}/{len(cfg['jobs'])}] Rendering {job['filename']} (seed={job['seed']})...", flush=True)
            run_prompt_and_save(wf, out_png, timeout_s=360)
            print(f"  Saved {out_png} ({out_png.stat().st_size / 1024:.1f} KB) in {time.time() - t0:.1f}s", flush=True)
    finally:
        if comfy_proc.poll() is None:
            comfy_proc.terminate()
        with zipfile.ZipFile(OUT_ZIP, "w", zipfile.ZIP_DEFLATED) as zf:
            for p in sorted(OUT_DIR.glob("*.png")):
                zf.write(p, p.name)
            if COMFY_LOG.is_file():
                zf.write(COMFY_LOG, "comfyui.log")
        print(f"\nPackaged archive: {OUT_ZIP}", flush=True)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
