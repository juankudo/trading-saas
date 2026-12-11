"""Local Orchestrator for Google Colab GPU T4 — AsTrade Calc Reel (2.5D).

Automates:
1. Lightweight source-only bundle packaging (package_calc_reel_bundle.py)
2. Colab CLI session provisioning (colab new -s astrade-calc-reel --gpu T4)
3. Upload bundle and remote runner
4. Remote execution on Colab GPU T4 (--timeout 0)
5. Download of final MP4 and QA audit frames ZIP
6. Clean session termination
"""

from pathlib import Path
import subprocess
import sys
import time
import zipfile

REPO_ROOT = Path(__file__).resolve().parents[2]
import shutil as _shutil, sys as _sys
COLAB_EXE = Path(_shutil.which("colab") or (Path(_sys.executable).parent / "Scripts" / "colab.exe"))
SESSION_NAME = "astrade-calc-reel"
BUNDLE_ZIP = REPO_ROOT / "astrade_calc_reel_bundle.zip"
REMOTE_RUNNER = REPO_ROOT / "scripts/cloud/remote_runner_calc_reel.py"
OUTPUT_DIR = REPO_ROOT / "content/deliverables/videos"
AUDIT_FRAMES_DIR = OUTPUT_DIR / "audit_frames_calc_reel"
FINAL_MP4_LOCAL = OUTPUT_DIR / "AsTrade_IG_CalcReel_1080x1920.mp4"


def run_cmd(cmd: list[str], desc: str = "", check: bool = True) -> int:
    print(f"\n>> {desc}...")
    proc = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
    )
    assert proc.stdout is not None
    for line in proc.stdout:
        print(line, end="", flush=True)
    proc.wait()
    if check and proc.returncode != 0:
        raise RuntimeError(f"Command failed with code {proc.returncode}: {' '.join(cmd)}")
    return proc.returncode


def main() -> None:
    t0 = time.time()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    AUDIT_FRAMES_DIR.mkdir(parents=True, exist_ok=True)

    print("=" * 70)
    print("ASTRADE CLOUD STUDIO — CALC REEL 2.5D (COLAB GPU T4)")
    print("=" * 70)

    pack_script = REPO_ROOT / "scripts/cloud/package_calc_reel_bundle.py"
    run_cmd([sys.executable, str(pack_script)], "Packaging Calc Reel source bundle")

    if not COLAB_EXE.is_file():
        raise FileNotFoundError(f"colab.exe not found at {COLAB_EXE}")

    subprocess.run([str(COLAB_EXE), "stop", "-s", SESSION_NAME], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    try:
        run_cmd([str(COLAB_EXE), "new", "-s", SESSION_NAME, "--gpu", "T4"], "Provisioning Colab VM with GPU T4")
    except Exception:
        print("! GPU T4 unavailable, falling back to CPU runtime...")
        run_cmd([str(COLAB_EXE), "new", "-s", SESSION_NAME], "Provisioning Colab VM with CPU")

    time.sleep(3)

    try:
        run_cmd([str(COLAB_EXE), "upload", "-s", SESSION_NAME, str(BUNDLE_ZIP), "/content/astrade_calc_reel_bundle.zip"], "Uploading bundle")
        run_cmd([str(COLAB_EXE), "upload", "-s", SESSION_NAME, str(REMOTE_RUNNER), "/content/remote_runner_calc_reel.py"], "Uploading remote runner")
        run_cmd([str(COLAB_EXE), "exec", "-s", SESSION_NAME, "-f", str(REMOTE_RUNNER), "--timeout", "0"], "Executing remote render on Colab")

        run_cmd(
            [str(COLAB_EXE), "download", "-s", SESSION_NAME, "/content/trading-saas/content/deliverables/videos/AsTrade_IG_CalcReel_1080x1920.mp4", str(FINAL_MP4_LOCAL)],
            "Downloading AsTrade_IG_CalcReel_1080x1920.mp4",
        )

        loc_zip = AUDIT_FRAMES_DIR / "calc_reel_audit_frames.zip"
        rc = run_cmd(
            [str(COLAB_EXE), "download", "-s", SESSION_NAME, "/content/trading-saas/content/deliverables/videos/calc_reel_audit_frames.zip", str(loc_zip)],
            "Downloading QA audit frames ZIP",
            check=False,
        )
        if rc == 0 and loc_zip.is_file():
            with zipfile.ZipFile(loc_zip, "r") as zf:
                zf.extractall(AUDIT_FRAMES_DIR)
            loc_zip.unlink(missing_ok=True)
            print(f"  -> Extracted QA audit frames into {AUDIT_FRAMES_DIR}")
    finally:
        print("\n>> Releasing Colab VM...")
        subprocess.run([str(COLAB_EXE), "stop", "-s", SESSION_NAME], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    elapsed = time.time() - t0
    print("\n" + "=" * 70)
    print(f"CLOUD RENDER FINISHED IN {elapsed:.1f}s")
    print("=" * 70)


if __name__ == "__main__":
    main()
