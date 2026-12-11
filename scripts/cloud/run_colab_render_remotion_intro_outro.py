"""Local Orchestrator for Google Colab GPU T4 — AsTrade Remotion Intro & Outro.

Automates:
1. Lightweight source-only bundle packaging (package_remotion_intro_outro_bundle.py)
2. Colab CLI session provisioning (colab new -s astrade-remotion-ig --gpu T4, with CPU fallback)
3. Upload bundle and remote runner
4. Remote Node 20 + Chromium + Remotion render execution (--timeout 0)
5. Download of MP4 deliverables and QA audit stills ZIP
6. Clean session termination in finally
"""

from pathlib import Path
import subprocess
import sys
import time
import zipfile

REPO_ROOT = Path(__file__).resolve().parents[2]
import shutil as _shutil, sys as _sys
COLAB_EXE = Path(_shutil.which("colab") or (Path(_sys.executable).parent / "Scripts" / "colab.exe"))
SESSION_NAME = "astrade-remotion-ig"
BUNDLE_ZIP = REPO_ROOT / "astrade_remotion_intro_outro_bundle.zip"
REMOTE_RUNNER = REPO_ROOT / "scripts/cloud/remote_runner_remotion_intro_outro.py"
OUTPUT_DIR = REPO_ROOT / "content/deliverables/videos"
AUDIT_FRAMES_DIR = OUTPUT_DIR / "audit_frames_remotion_ig"

VIDEOS_TO_DOWNLOAD = [
    (
        "AsTradeIntro (9:16 4s)",
        "/content/trading-saas/content/deliverables/videos/AsTrade_IG_Intro_1080x1920.mp4",
        OUTPUT_DIR / "AsTrade_IG_Intro_1080x1920.mp4",
    ),
    (
        "AsTradeOutro (9:16 6s)",
        "/content/trading-saas/content/deliverables/videos/AsTrade_IG_Outro_1080x1920.mp4",
        OUTPUT_DIR / "AsTrade_IG_Outro_1080x1920.mp4",
    ),
]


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
    print("ASTRADE CLOUD STUDIO — REMOTION INTRO & OUTRO (COLAB GPU T4)")
    print("=" * 70)

    # 1. Package source-only bundle locally
    pack_script = REPO_ROOT / "scripts/cloud/package_remotion_intro_outro_bundle.py"
    run_cmd([sys.executable, str(pack_script)], "Packaging Remotion source bundle")

    if not COLAB_EXE.is_file():
        raise FileNotFoundError(f"colab.exe not found at {COLAB_EXE}")

    # 2. Stop any lingering session
    subprocess.run(
        [str(COLAB_EXE), "stop", "-s", SESSION_NAME],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    # 3. Provision new Colab session (GPU T4 with CPU fallback)
    try:
        run_cmd(
            [str(COLAB_EXE), "new", "-s", SESSION_NAME, "--gpu", "T4"],
            "Provisioning Colab VM with GPU T4",
        )
    except Exception:
        print("! GPU T4 unavailable/busy, falling back to CPU runtime...")
        run_cmd(
            [str(COLAB_EXE), "new", "-s", SESSION_NAME],
            "Provisioning Colab VM with CPU",
        )

    time.sleep(3)

    try:
        # 4. Upload bundle and runner
        run_cmd(
            [
                str(COLAB_EXE),
                "upload",
                "-s",
                SESSION_NAME,
                str(BUNDLE_ZIP),
                "/content/astrade_remotion_intro_outro_bundle.zip",
            ],
            "Uploading Remotion source bundle to Colab",
        )
        run_cmd(
            [
                str(COLAB_EXE),
                "upload",
                "-s",
                SESSION_NAME,
                str(REMOTE_RUNNER),
                "/content/remote_runner_remotion_intro_outro.py",
            ],
            "Uploading remote runner script",
        )

        # 5. Execute remote build & render
        run_cmd(
            [
                str(COLAB_EXE),
                "exec",
                "-s",
                SESSION_NAME,
                "-f",
                str(REMOTE_RUNNER),
                "--timeout",
                "0",
            ],
            "Executing remote Remotion install, typecheck & render on Colab",
        )

        # 6. Download MP4 deliverables
        for label, rem_path, loc_path in VIDEOS_TO_DOWNLOAD:
            run_cmd(
                [str(COLAB_EXE), "download", "-s", SESSION_NAME, rem_path, str(loc_path)],
                f"Downloading {label}",
            )

        # 7. Download & extract QA audit frames
        rem_zip = "/content/trading-saas/content/deliverables/videos/remotion_ig_audit_frames.zip"
        loc_zip = AUDIT_FRAMES_DIR / "remotion_ig_audit_frames.zip"
        rc = run_cmd(
            [str(COLAB_EXE), "download", "-s", SESSION_NAME, rem_zip, str(loc_zip)],
            "Downloading Remotion QA audit frames ZIP",
            check=False,
        )
        if rc == 0 and loc_zip.is_file():
            with zipfile.ZipFile(loc_zip, "r") as zf:
                zf.extractall(AUDIT_FRAMES_DIR)
            loc_zip.unlink(missing_ok=True)
            print(f"  -> Extracted QA stills into {AUDIT_FRAMES_DIR}")
        else:
            print("! Warning: Could not download QA audit frames ZIP.")

    finally:
        print("\nReleasing Colab VM...")
        subprocess.run(
            [str(COLAB_EXE), "stop", "-s", SESSION_NAME],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

    elapsed = time.time() - t0
    print("\n" + "=" * 70)
    print(f"CLOUD REMOTION RENDER FINISHED IN {elapsed:.1f}s")
    print("=" * 70)


if __name__ == "__main__":
    main()
