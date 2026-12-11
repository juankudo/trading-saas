#!/usr/bin/env python3
"""Remote runner executed inside Google Colab VM for Open Higgsfield Skills.

Reads `/content/ohs_run_config.json`, unpacks `/content/ohs_bundle.zip` (and
optional `/content/ohs_assets.zip`), sets up ComfyUI at the pinned commit in
`nodes.lock.json` without clobbering Colab's preinstalled PyTorch CUDA stack,
links optional Google Drive model cache, downloads only the weights needed for
the detected GPU tier, starts ComfyUI, and runs either:
  - `batch`: executes bundled `runner.py` and packages `/content/ohs_outputs.zip`
  - `tunnel`: launches `cloudflared` tunnel and prints the `trycloudflare.com` URL
"""

from __future__ import annotations

import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
import zipfile

CONFIG_PATH = Path("/content/ohs_run_config.json")
BUNDLE_ZIP = Path("/content/ohs_bundle.zip")
ASSETS_ZIP = Path("/content/ohs_assets.zip")
BUNDLE_DIR = Path("/content/ohs_bundle")
COMFY_DIR = Path("/content/ComfyUI")
COMFY_LOG = Path("/content/comfyui.log")
OUTPUTS_ZIP = Path("/content/ohs_outputs.zip")
TORCH_SKIP_RE = re.compile(r"^(torch|torchvision|torchaudio|xformers)([<>=!~\[\s]|$)", re.I)


def sh(cmd: list[str], cwd: Path | None = None, check: bool = True) -> subprocess.CompletedProcess:
    print(f"  $ {' '.join(cmd)}", flush=True)
    proc = subprocess.run(cmd, cwd=str(cwd) if cwd else None)
    if check and proc.returncode != 0:
        raise RuntimeError(f"Command failed (exit {proc.returncode}): {' '.join(cmd)}")
    return proc


def detect_gpu() -> tuple[str | None, int | None]:
    try:
        out = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader,nounits"],
            text=True,
            timeout=20,
        ).strip().splitlines()[0]
        name, mib = [x.strip() for x in out.split(",")]
        return name, round(float(mib) / 1024)
    except Exception:
        return None, None


def pick_tier(jobs_plan: dict, gpu_name: str | None, vram_gb: int | None, wanted: str) -> str:
    order = ["draft", "standard", "max"]
    tiers = jobs_plan.get("tiers", {})
    if wanted != "auto" and wanted in tiers:
        return wanted
    for g in (jobs_plan.get("gpu_tiers") or {}).get("gpus", {}).values():
        if gpu_name and any(tok in gpu_name.upper() for tok in g.get("match", [])):
            vram_gb = vram_gb or g.get("vram_gb")
    fits = [t for t in order if t in tiers and tiers[t].get("min_vram_gb", 999) <= (vram_gb or 0)]
    return fits[-1] if fits else next(iter(tiers.keys()), "draft")


def install_filtered_requirements(req_path: Path) -> None:
    """Install requirements.txt while skipping torch/CUDA packages to protect Colab runtime."""
    if not req_path.is_file():
        return
    kept: list[str] = []
    for raw in req_path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if TORCH_SKIP_RE.match(line):
            print(f"  [skip torch-family] {line}", flush=True)
            continue
        kept.append(line)
    if not kept:
        return
    tmp_req = Path("/tmp") / f"filtered_req_{abs(hash(str(req_path)))}.txt"
    tmp_req.write_text("\n".join(kept) + "\n", encoding="utf-8")
    proc = subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-r", str(tmp_req)])
    if proc.returncode != 0:
        print(f"  [warn] pip install had non-zero exit ({proc.returncode}) for {req_path}", flush=True)


def ensure_comfyui(lock_data: dict) -> None:
    comfy_info = lock_data.get("comfyui") or {}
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


NODE_TO_PACK_FRAGMENT = {
    "VHS_VideoCombine": "ComfyUI-VideoHelperSuite",
    "FL_ChatterboxMultilingualTTS": "ComfyUI_Fill-ChatterBox",
    "FL_ChatterboxVC": "ComfyUI_Fill-ChatterBox",
    "FL_PathAnimator": "ComfyUI_FL-Path-Animator",
}


def ensure_custom_nodes(
    lock_data: dict,
    active_class_types: set[str] | None = None,
    primary_only: bool = True,
    known_packs: dict | None = None,
) -> None:
    cn_root = COMFY_DIR / "custom_nodes"
    cn_root.mkdir(parents=True, exist_ok=True)

    # 1. Copy node packs bundled directly inside the package (e.g. motionfield_nodes)
    bundled_src = BUNDLE_DIR / "custom_nodes"
    if bundled_src.is_dir():
        for pack_dir in sorted(bundled_src.iterdir()):
            if pack_dir.is_dir():
                dst = cn_root / pack_dir.name
                if dst.exists():
                    shutil.rmtree(dst)
                shutil.copytree(pack_dir, dst)
                install_filtered_requirements(dst / "requirements.txt")
                if pack_dir.name == "motionfield_nodes":
                    sh([sys.executable, "-m", "pip", "install", "-q", "opencv-python-headless", "onnxruntime"], check=False)

    needed_fragments: set[str] | None = None
    if primary_only and active_class_types:
        needed_fragments = {
            NODE_TO_PACK_FRAGMENT[ct]
            for ct in active_class_types
            if ct in NODE_TO_PACK_FRAGMENT
        }

    # Merge bundle lock packs with known_packs fallback (fixes Windows os.path.relpath bug in upstream colab.py)
    merged_packs = dict(known_packs or {})
    merged_packs.update(lock_data.get("packs") or {})

    # 2. Clone pinned custom node repositories (filtered in primary_only mode)
    for repo_url, commit in merged_packs.items():
        if not repo_url:
            continue
        pack_name = repo_url.rstrip("/").split("/")[-1].removesuffix(".git")
        if needed_fragments is not None and not any(frag.lower() == pack_name.lower() for frag in needed_fragments):
            continue
        dst = cn_root / pack_name
        if not dst.is_dir():
            print(f"  [clone pack] {pack_name}", flush=True)
            sh(["git", "clone", "--depth", "1", repo_url, str(dst)], check=False)
        if commit and dst.is_dir():
            sh(["git", "fetch", "--depth", "1", "origin", commit], cwd=dst, check=False)
            sh(["git", "checkout", commit], cwd=dst, check=False)
        install_filtered_requirements(dst / "requirements.txt")


def setup_drive_model_cache(drive_cache: bool, drive_cache_dir: str, model_dirs: set[str]) -> None:
    models_root = COMFY_DIR / "models"
    models_root.mkdir(parents=True, exist_ok=True)
    if not drive_cache:
        return
    drive_root = Path("/content/drive/MyDrive")
    if not drive_root.is_dir():
        print("[warn] --drive-cache requested but /content/drive/MyDrive is not mounted; using local VM disk.", flush=True)
        return
    cache_base = Path(drive_cache_dir)
    cache_base.mkdir(parents=True, exist_ok=True)
    print(f"Using Google Drive model cache: {cache_base}", flush=True)
    for sub in sorted(model_dirs | {"checkpoints", "diffusion_models", "text_encoders", "vae", "loras"}):
        drive_sub = cache_base / sub
        drive_sub.mkdir(parents=True, exist_ok=True)
        local_sub = models_root / sub
        if local_sub.is_symlink():
            if local_sub.resolve() == drive_sub.resolve():
                continue
            local_sub.unlink()
        elif local_sub.is_dir():
            # Preserve any existing local files before symlinking
            for item in local_sub.iterdir():
                target = drive_sub / item.name
                if not target.exists():
                    shutil.move(str(item), str(target))
            shutil.rmtree(local_sub)
        local_sub.symlink_to(drive_sub, target_is_directory=True)


def get_hf_token() -> str | None:
    tok = os.environ.get("HF_TOKEN")
    if tok:
        return tok.strip()
    try:
        from google.colab import userdata  # type: ignore

        secret = userdata.get("HF_TOKEN")
        if secret:
            return secret.strip()
    except Exception:
        pass
    return None


def download_tier_models(needed_files: list[str], models_catalog: dict) -> None:
    hf_token = get_hf_token()
    try:
        for fname in needed_files:
            info = models_catalog.get(fname) or {}
            url = info.get("url")
            rel_dir = info.get("dir", "diffusion_models")
            expected_bytes = info.get("bytes")
            dst_dir = COMFY_DIR / "models" / rel_dir
            dst_dir.mkdir(parents=True, exist_ok=True)
            dst_file = dst_dir / fname

            if dst_file.is_file() and dst_file.stat().st_size > 0:
                if not expected_bytes or abs(dst_file.stat().st_size - expected_bytes) < 1024:
                    print(f"  [cache hit] {rel_dir}/{fname}", flush=True)
                    continue

            if not url:
                print(f"  [warn] No download URL for {fname}; workflow may fail unless manually cached.", flush=True)
                continue

            if info.get("gated") and not hf_token:
                raise RuntimeError(
                    f"Model {fname} requires gated Hugging Face access, but HF_TOKEN is not set in env or Colab Secrets."
                )

            print(f"  [download] {rel_dir}/{fname} ...", flush=True)
            req = urllib.request.Request(url, headers={"User-Agent": "open-higgsfield-colab/1.0"})
            if hf_token and "huggingface.co" in url:
                req.add_header("Authorization", f"Bearer {hf_token}")

            tmp_file = dst_file.with_suffix(dst_file.suffix + ".part")
            with urllib.request.urlopen(req, timeout=120) as resp, open(tmp_file, "wb") as out_f:
                shutil.copyfileobj(resp, out_f, length=4 * 1024 * 1024)
            os.replace(tmp_file, dst_file)
            print(f"  [saved] {rel_dir}/{fname} ({dst_file.stat().st_size / 1e6:.1f} MB)", flush=True)
    finally:
        # Clear token from process memory/environment immediately after downloads complete
        hf_token = None
        os.environ.pop("HF_TOKEN", None)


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

    tail = ""
    if COMFY_LOG.is_file():
        tail = "\n".join(COMFY_LOG.read_text(encoding="utf-8", errors="replace").splitlines()[-60:])
    raise RuntimeError(f"ComfyUI failed to start within 180s. Tail of {COMFY_LOG}:\n{tail}")


def start_cloudflared_tunnel() -> str:
    cf_bin = Path("/usr/local/bin/cloudflared")
    if not cf_bin.is_file():
        url = "https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64"
        sh(["curl", "-sSL", url, "-o", str(cf_bin)])
        os.chmod(cf_bin, 0o755)
    tunnel_log = Path("/content/cloudflared.log")
    log_f = open(tunnel_log, "w", encoding="utf-8")
    subprocess.Popen(
        [str(cf_bin), "tunnel", "--no-autoupdate", "--url", "http://127.0.0.1:8188"],
        stdout=log_f,
        stderr=subprocess.STDOUT,
    )
    pattern = re.compile(r"https://[a-z0-9-]+\.trycloudflare\.com", re.I)
    deadline = time.time() + 60
    while time.time() < deadline:
        if tunnel_log.is_file():
            txt = tunnel_log.read_text(encoding="utf-8", errors="replace")
            m = pattern.search(txt)
            if m:
                return m.group(0)
        time.sleep(1.5)
    raise RuntimeError("cloudflared did not print a trycloudflare.com URL within 60s")


def prepare_primary_jobs_and_models(
    jobs_plan: dict,
    tier: str,
    models_catalog: dict,
    primary_only: bool,
    only_jobs: set[str] | None = None,
) -> tuple[list[str], set[str]]:
    """Filter completed/excluded jobs, patch Chatterbox VO workflow, and collect active models + class_types."""
    tier_plan = jobs_plan["tiers"][tier]
    manifest_file = BUNDLE_DIR / "manifest.json"
    manifest = json.loads(manifest_file.read_text(encoding="utf-8")) if manifest_file.is_file() else {}

    approved_shots: set[str] = set()
    completed_videos: set[str] = set()
    for shot in manifest.get("shots", []):
        st = shot.get("still") or {}
        app = st.get("approved")
        if st.get("status") == "done" and app and ((BUNDLE_DIR / "assets" / app).is_file() or (BUNDLE_DIR / app).is_file()):
            approved_shots.add(shot["id"])
        vd = shot.get("video") or {}
        if vd.get("status") == "done":
            completed_videos.add(shot["id"])

    audio_cfg = manifest.get("audio") or {}
    filtered_jobs: list[dict] = []
    for job in tier_plan.get("jobs", []):
        if only_jobs and job.get("id") not in only_jobs:
            print(f"  [skip job outside only_jobs] {job['id']}", flush=True)
            continue
        if primary_only and job.get("kind") == "still" and job.get("shot") in approved_shots:
            print(f"  [skip approved still job] {job['id']}", flush=True)
            continue
        if primary_only and job.get("kind") == "video" and job.get("shot") in completed_videos:
            print(f"  [skip completed video job] {job['id']}", flush=True)
            continue
        if primary_only and job.get("kind") == "audio":
            audio_entry = audio_cfg.get(job["id"]) if job["id"] in ("voiceover", "music") else None
            if isinstance(audio_entry, dict) and audio_entry.get("status") == "done":
                print(f"  [skip completed audio job] {job['id']}", flush=True)
                continue

        # Patch voice_chatterbox_multilingual language & strip unused LoadAudio node when no ref clip
        if job.get("route") == "audio.voice":
            wf_path = BUNDLE_DIR / job["workflow"]
            if wf_path.is_file():
                wf = json.loads(wf_path.read_text(encoding="utf-8"))
                vo_params = ((manifest.get("audio") or {}).get("voiceover") or {}).get("params") or {}
                lang = vo_params.get("language")
                if lang and "1" in wf and "inputs" in wf["1"]:
                    wf["1"]["inputs"]["language"] = lang
                files_obj = job.get("files")
                has_voice_ref = False
                if isinstance(files_obj, list):
                    for fi in files_obj:
                        if isinstance(fi, dict) and fi.get("role") == "voice":
                            ref_rel = str(fi.get("from", "")).removeprefix("asset:")
                            if (BUNDLE_DIR / "assets" / ref_rel).is_file():
                                has_voice_ref = True
                elif isinstance(files_obj, dict) and "voice" in files_obj:
                    ref_rel = str(files_obj["voice"]).removeprefix("asset:")
                    has_voice_ref = (BUNDLE_DIR / "assets" / ref_rel).is_file()

                if not has_voice_ref and "2" in wf and wf["2"].get("class_type") == "LoadAudio":
                    wf.pop("2", None)
                    if "1" in wf and "inputs" in wf["1"]:
                        wf["1"]["inputs"].pop("audio_prompt", None)
                    if isinstance(files_obj, list):
                        job["files"] = [fi for fi in files_obj if not (isinstance(fi, dict) and fi.get("role") == "voice")]
                    elif isinstance(files_obj, dict):
                        files_obj.pop("voice", None)
                    print("  [patch audio.voice] removed unused LoadAudio node & set language=" + str(lang), flush=True)
                wf_path.write_text(json.dumps(wf, indent=1), encoding="utf-8")

        filtered_jobs.append(job)

    active_class_types: set[str] = set()
    used_files: set[str] = set()
    catalog_keys = set(models_catalog.keys())
    for job in filtered_jobs:
        wf_path = BUNDLE_DIR / job["workflow"]
        if not wf_path.is_file():
            continue
        wf = json.loads(wf_path.read_text(encoding="utf-8"))
        for node in wf.values():
            if not isinstance(node, dict):
                continue
            if node.get("class_type"):
                active_class_types.add(str(node["class_type"]))
            for val in (node.get("inputs") or {}).values():
                if isinstance(val, str) and val in catalog_keys:
                    used_files.add(val)

    if primary_only:
        tier_plan["jobs"] = filtered_jobs
        (BUNDLE_DIR / "jobs.json").write_text(json.dumps(jobs_plan, indent=1), encoding="utf-8")
        return sorted(used_files), active_class_types

    return list(tier_plan.get("models", [])), active_class_types


def main() -> int:
    print("=" * 70)
    print("OPEN HIGGSFIELD SKILLS — GOOGLE COLAB REMOTE RUNNER")
    print("=" * 70)

    if not CONFIG_PATH.is_file():
        raise FileNotFoundError(f"Missing run config: {CONFIG_PATH}")
    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))

    if BUNDLE_DIR.exists():
        shutil.rmtree(BUNDLE_DIR)
    BUNDLE_DIR.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(BUNDLE_ZIP, "r") as zf:
        zf.extractall(BUNDLE_DIR)

    # Support archives wrapped inside `<id>-google-colab/` folder
    children = [p for p in BUNDLE_DIR.iterdir() if p.is_dir()]
    if not (BUNDLE_DIR / "jobs.json").is_file() and len(children) == 1 and (children[0] / "jobs.json").is_file():
        inner = children[0]
        for item in inner.iterdir():
            shutil.move(str(item), str(BUNDLE_DIR / item.name))
        inner.rmdir()

    if ASSETS_ZIP.is_file():
        assets_dir = BUNDLE_DIR / "assets"
        assets_dir.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(ASSETS_ZIP, "r") as zf:
            zf.extractall(assets_dir)

    jobs_plan = json.loads((BUNDLE_DIR / "jobs.json").read_text(encoding="utf-8"))
    models_catalog = json.loads((BUNDLE_DIR / "models.json").read_text(encoding="utf-8")).get("files", {})
    lock_data = json.loads((BUNDLE_DIR / "nodes.lock.json").read_text(encoding="utf-8"))

    gpu_name, vram_gb = detect_gpu()
    tier = pick_tier(jobs_plan, gpu_name, vram_gb, cfg.get("tier", "auto"))
    primary_only = bool(cfg.get("primary_only", True))
    only_jobs = set(cfg.get("only_jobs") or [])
    needed_models, active_class_types = prepare_primary_jobs_and_models(
        jobs_plan, tier, models_catalog, primary_only=primary_only, only_jobs=only_jobs or None
    )
    tier_plan = jobs_plan["tiers"][tier]
    print(
        f"Detected GPU: {gpu_name or 'CPU/Unknown'} ({vram_gb or '?'} GB) -> tier '{tier}' "
        f"({len(tier_plan.get('jobs', []))} jobs, {len(needed_models)} models, primary_only={primary_only})"
    )

    ensure_comfyui(lock_data)
    if not shutil.which("ffmpeg"):
        sh(["apt-get", "update", "-qq"], check=False)
        sh(["apt-get", "install", "-y", "-qq", "ffmpeg"], check=False)
    ensure_custom_nodes(
        lock_data,
        active_class_types=active_class_types,
        primary_only=primary_only,
        known_packs=cfg.get("known_packs"),
    )

    needed_dirs = {(models_catalog.get(f) or {}).get("dir", "diffusion_models") for f in needed_models}
    setup_drive_model_cache(
        bool(cfg.get("drive_cache", False)),
        cfg.get("drive_cache_dir", "/content/drive/MyDrive/open-higgsfield-cache/models"),
        needed_dirs,
    )
    download_tier_models(needed_models, models_catalog)

    comfy_proc = start_comfyui()
    if COMFY_LOG.is_file():
        for line in COMFY_LOG.read_text(encoding="utf-8", errors="replace").splitlines():
            if "IMPORT" in line.upper() or "custom_nodes" in line:
                print("  [comfy]", line, flush=True)
    mode = cfg.get("mode", "batch")

    if mode == "tunnel":
        tunnel_url = start_cloudflared_tunnel()
        print("\n" + "=" * 70)
        print(f"TUNNEL_URL={tunnel_url}")
        print("=" * 70)
        print("ComfyUI + cloudflared running in background.")
        print("Remember to run `colab stop` when finished to stop compute unit billing.")
        return 0

    try:
        runner_cmd = [
            sys.executable,
            str(BUNDLE_DIR / "runner.py"),
            "--url",
            "http://127.0.0.1:8188",
            "--tier",
            tier,
            "--out",
            str(BUNDLE_DIR / "outputs"),
        ]
        if cfg.get("max_minutes"):
            runner_cmd += ["--max-minutes", str(cfg["max_minutes"])]
        sh(runner_cmd, cwd=BUNDLE_DIR)
    finally:
        out_dir = BUNDLE_DIR / "outputs"
        out_dir.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(OUTPUTS_ZIP, "w", zipfile.ZIP_DEFLATED) as zf:
            for p in out_dir.rglob("*"):
                if p.is_file():
                    zf.write(p, p.relative_to(out_dir))
            if COMFY_LOG.is_file():
                zf.write(COMFY_LOG, "comfyui.log")
        if comfy_proc.poll() is None:
            comfy_proc.terminate()

    print(f"Packaged outputs archive: {OUTPUTS_ZIP}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
