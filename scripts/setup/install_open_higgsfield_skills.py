#!/usr/bin/env python3
"""Idempotent installer for mojomast/open-higgsfield-skills (stdlib only).

Clones the upstream repository shallowly into a temporary directory, checks for
name collisions against non-upstream custom skills in the target directory,
copies each skill folder cleanly, and records the installed commit & manifest in
`<target>/.open-higgsfield-upstream.json`.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile

DEFAULT_REPO = "https://github.com/mojomast/open-higgsfield-skills.git"
MANIFEST_NAME = ".open-higgsfield-upstream.json"


def _handle_remove_readonly(func, path: str, _exc_info=None) -> None:
    """Clear read-only attributes on Windows before retrying removal."""
    try:
        os.chmod(path, stat.S_IWRITE)
    except OSError:
        pass
    func(path)


def safe_rmtree(path: Path) -> None:
    """Remove a directory tree safely across Windows and POSIX."""
    if not path.exists():
        return
    if sys.version_info >= (3, 12):
        shutil.rmtree(path, onexc=lambda f, p, e: _handle_remove_readonly(f, p, e))
    else:
        shutil.rmtree(path, onerror=_handle_remove_readonly)


def run_git(args: list[str], cwd: Path | None = None) -> str:
    """Run git and return stripped stdout, raising RuntimeError on failure."""
    res = subprocess.run(
        ["git", *args],
        cwd=str(cwd) if cwd else None,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if res.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed (exit {res.returncode}): {res.stderr.strip()}")
    return res.stdout.strip()


def resolve_target(args: argparse.Namespace) -> Path:
    """Resolve installation directory (--global, --target, or workspace .agents/skills)."""
    if args.global_install:
        return Path.home() / ".gemini" / "config" / "skills"
    if args.target:
        return Path(args.target).expanduser().resolve()
    repo_root = Path(__file__).resolve().parents[2]
    return repo_root / ".agents" / "skills"


def main() -> int:
    parser = argparse.ArgumentParser(description="Install mojomast/open-higgsfield-skills into Agent Skills dir.")
    parser.add_argument("--target", help="Target skills directory (default: <repo>/.agents/skills)")
    parser.add_argument(
        "--global",
        dest="global_install",
        action="store_true",
        help="Install into ~/.gemini/config/skills instead of workspace .agents/skills",
    )
    parser.add_argument("--repo", default=DEFAULT_REPO, help=f"Git repository URL (default: {DEFAULT_REPO})")
    parser.add_argument("--ref", help="Optional branch or tag to clone")
    parser.add_argument("--dry-run", action="store_true", help="Inspect and check collisions without copying files")
    args = parser.parse_args()

    target_dir = resolve_target(args)
    manifest_path = target_dir / MANIFEST_NAME

    previous_upstream: set[str] = set()
    if manifest_path.is_file():
        try:
            prev_data = json.loads(manifest_path.read_text(encoding="utf-8"))
            previous_upstream = set(prev_data.get("skills", []))
        except Exception as exc:
            print(f"[warn] Could not parse existing {manifest_path}: {exc}", file=sys.stderr)

    tmp_root = Path(tempfile.mkdtemp(prefix="ohs_install_"))
    try:
        clone_dir = tmp_root / "repo"
        clone_cmd = ["clone", "--depth", "1"]
        if args.ref:
            clone_cmd += ["--branch", args.ref]
        clone_cmd += [args.repo, str(clone_dir)]
        print(f"Cloning {args.repo} (--depth 1)...")
        run_git(clone_cmd)

        commit_sha = run_git(["rev-parse", "HEAD"], cwd=clone_dir)
        skills_src = clone_dir / "skills"
        if not skills_src.is_dir():
            raise RuntimeError(f"Expected 'skills/' directory not found in {args.repo}")

        upstream_skills = sorted(
            p.name for p in skills_src.iterdir() if p.is_dir() and (p / "SKILL.md").is_file()
        )
        if not upstream_skills:
            raise RuntimeError(f"No valid skills (with SKILL.md) found under {skills_src}")

        if "video-director" not in upstream_skills or "google-colab-runner" not in upstream_skills:
            raise RuntimeError("Upstream repository missing required 'video-director' or 'google-colab-runner' skill")

        existing_entries = {p.name for p in target_dir.iterdir() if p.is_dir()} if target_dir.is_dir() else set()
        collisions = sorted(
            name for name in upstream_skills if name in existing_entries and name not in previous_upstream
        )
        if collisions:
            print(
                f"[error] Refusing to overwrite non-upstream local skills in {target_dir}: {', '.join(collisions)}",
                file=sys.stderr,
            )
            return 2

        print(f"Target directory : {target_dir}")
        print(f"Upstream commit  : {commit_sha}")
        print(f"Upstream skills  : {len(upstream_skills)}")

        if args.dry_run:
            print("[dry-run] Collision check passed. No files copied.")
            return 0

        target_dir.mkdir(parents=True, exist_ok=True)
        for name in upstream_skills:
            src_skill = skills_src / name
            dst_skill = target_dir / name
            if dst_skill.exists():
                safe_rmtree(dst_skill)
            shutil.copytree(src_skill, dst_skill)

        manifest = {
            "repo": args.repo,
            "ref": args.ref or "default",
            "commit": commit_sha,
            "installed_at": datetime.now(timezone.utc).isoformat(),
            "skill_count": len(upstream_skills),
            "skills": upstream_skills,
        }
        manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

        print(f"Installed {len(upstream_skills)} skills cleanly.")
        print(f"Manifest written: {manifest_path}")
        return 0
    finally:
        safe_rmtree(tmp_root)


if __name__ == "__main__":
    raise SystemExit(main())
