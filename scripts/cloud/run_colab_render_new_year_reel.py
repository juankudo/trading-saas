"""Local Orchestrator for Google Colab GPU T4 — AsTrade New Year Reel (2.5D)."""

from pathlib import Path
import shutil as _shutil
import subprocess
import sys as _sys
import time
import zipfile

REPO_ROOT = Path(__file__).resolve().parents[2]
COLAB_EXE = Path(_shutil.which("colab") or (Path(_sys.executable).parent / "Scripts" / "colab.exe"))
SESSION_NAME = "astrade-new-year-reel"
BUNDLE_ZIP = REPO_ROOT / "astrade_new_year_reel_bundle.zip"
REMOTE_RUNNER = REPO_ROOT / "scripts/cloud/remote_runner_new_year_reel.py"
OUTPUT_DIR = REPO_ROOT / "content/deliverables/videos"
AUDIT_FRAMES_DIR = OUTPUT_DIR / "audit_frames_new_year_reel"
FINAL_MP4_LOCAL = OUTPUT_DIR / "AsTrade_IG_NewYearReel_1080x1920.mp4"


def run_cmd(cmd: list[str], desc: str = "", check: bool = True) -> tuple[int, str]:
    print(f"\n>> {desc}...")
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
    assert proc.stdout is not None
    lines: list[str] = []
    for line in proc.stdout:
        print(line, end="", flush=True)
        lines.append(line)
    proc.wait()
    if check and proc.returncode != 0:
        raise RuntimeError(f"Command failed with code {proc.returncode}: {' '.join(cmd)}")
    return proc.returncode, "".join(lines)


def main() -> None:
    t0 = time.time()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    AUDIT_FRAMES_DIR.mkdir(parents=True, exist_ok=True)

    run_cmd([_sys.executable, str(REPO_ROOT / "scripts/cloud/package_new_year_reel_bundle.py")], "Packaging New Year Reel bundle")
    if not COLAB_EXE.is_file():
        raise FileNotFoundError(f"colab.exe not found at {COLAB_EXE}")

    subprocess.run([str(COLAB_EXE), "stop", "-s", SESSION_NAME], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    rc_gpu, _ = run_cmd(
        [str(COLAB_EXE), "new", "-s", SESSION_NAME, "--gpu", "T4"],
        "Provisioning Colab VM with GPU T4",
        check=False,
    )
    if rc_gpu != 0:
        raise RuntimeError(f"Mandatory GPU T4 provisioning failed (rc={rc_gpu}); CPU fallback is forbidden.")

    time.sleep(3)
    try:
        run_cmd([str(COLAB_EXE), "upload", "-s", SESSION_NAME, str(BUNDLE_ZIP), "/content/astrade_new_year_reel_bundle.zip"], "Uploading bundle")
        run_cmd([str(COLAB_EXE), "upload", "-s", SESSION_NAME, str(REMOTE_RUNNER), "/content/remote_runner_new_year_reel.py"], "Uploading remote runner")
        _, exec_out = run_cmd([str(COLAB_EXE), "exec", "-s", SESSION_NAME, "-f", str(REMOTE_RUNNER), "--timeout", "0"], "Executing remote render on Colab GPU T4")
        if "REMOTE RUNNER COMPLETED WITH 100% SUCCESS!" not in exec_out:
            raise RuntimeError("Remote runner did not report completion marker 'REMOTE RUNNER COMPLETED WITH 100% SUCCESS!'")

        run_cmd(
            [str(COLAB_EXE), "download", "-s", SESSION_NAME, "/content/trading-saas/content/deliverables/videos/AsTrade_IG_NewYearReel_1080x1920.mp4", str(FINAL_MP4_LOCAL)],
            "Downloading AsTrade_IG_NewYearReel_1080x1920.mp4",
            check=True,
        )
        loc_zip = AUDIT_FRAMES_DIR / "new_year_reel_audit_frames.zip"
        run_cmd(
            [str(COLAB_EXE), "download", "-s", SESSION_NAME, "/content/trading-saas/content/deliverables/videos/new_year_reel_audit_frames.zip", str(loc_zip)],
            "Downloading QA audit frames ZIP",
            check=True,
        )
        if not loc_zip.is_file():
            raise RuntimeError(f"QA audit frames ZIP missing after download: {loc_zip}")
        for old_png in AUDIT_FRAMES_DIR.glob("*.png"):
            old_png.unlink(missing_ok=True)
        with zipfile.ZipFile(loc_zip, "r") as zf:
            zf.extractall(AUDIT_FRAMES_DIR)
        loc_zip.unlink(missing_ok=True)
        pngs = sorted(AUDIT_FRAMES_DIR.glob("*.png"))
        if not pngs:
            raise RuntimeError(f"Zero QA PNG frames extracted into {AUDIT_FRAMES_DIR}")
        print(f"  -> Extracted {len(pngs)} QA PNG frames to {AUDIT_FRAMES_DIR}")
    finally:
        subprocess.run([str(COLAB_EXE), "stop", "-s", SESSION_NAME], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        BUNDLE_ZIP.unlink(missing_ok=True)

    print(f"\nCLOUD RENDER FINISHED IN {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
