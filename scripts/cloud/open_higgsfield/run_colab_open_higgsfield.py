#!/usr/bin/env python3
"""Google Colab CLI bridge orchestrator for mojomast/open-higgsfield-skills.

Coordinates video-director + google-colab-runner with `google-colab-cli`:
  check    : verify colab CLI, balance, 37 upstream skills, and routing table (0 CU)
  estimate : show colab usage, session/CU estimate, and commercial-license caveats (0 CU)
  run      : package bundle, boot Colab GPU, mount optional Drive cache, execute, ingest & stop
  tunnel   : boot Colab GPU + ComfyUI + cloudflared tunnel for interactive orchestrate mode

Refuses to provision any GPU session unless `--yes` is passed explicitly.
"""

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

REPO_ROOT = Path(__file__).resolve().parents[3]
SKILLS_DIR = REPO_ROOT / ".agents" / "skills"
UPSTREAM_MANIFEST = SKILLS_DIR / ".open-higgsfield-upstream.json"
COLAB_SKILL_DIR = SKILLS_DIR / "open-higgsfield-colab"
VIDEO_DIRECTOR_DIR = SKILLS_DIR / "video-director"
COLAB_RUNNER_DIR = SKILLS_DIR / "google-colab-runner"
DIRECT_PY = VIDEO_DIRECTOR_DIR / "scripts" / "direct.py"
COLAB_RUNNER_PY = COLAB_RUNNER_DIR / "scripts" / "colab.py"
MODELS_JSON = COLAB_RUNNER_DIR / "references" / "models.json"
CUSTOM_NODES_LOCK = COLAB_RUNNER_DIR / "references" / "custom-nodes.lock.json"
REMOTE_RUNNER = Path(__file__).resolve().parent / "remote_runner_open_higgsfield.py"


def find_colab_exe() -> Path | None:
    found = shutil.which("colab")
    if found:
        return Path(found)
    cand = Path(sys.executable).parent / "Scripts" / "colab.exe"
    return cand if cand.is_file() else None


def env_utf8() -> dict[str, str]:
    env = dict(os.environ)
    env["PYTHONUTF8"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"
    return env


def run_stream(
    cmd: list[str],
    desc: str,
    check: bool = True,
    redact_secrets: bool = False,
    extra_env: dict[str, str] | None = None,
) -> int:
    print(f"\n>> {desc}...")
    if redact_secrets:
        safe_cmd = [
            ("HF_TOKEN=***" if str(c).startswith("HF_TOKEN=") else str(c))
            for c in cmd
        ]
        print(f"   cmd: {' '.join(safe_cmd)}")
    env = env_utf8()
    if extra_env:
        env.update(extra_env)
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


def _parse_only_jobs(raw: str | None) -> list[str]:
    return [x.strip() for x in (raw or "").split(",") if x.strip()]


def validate_manifest_phonetics_es(manifest_path: Path) -> list[str]:
    """Check Spanish narration lines for unadapted English trading/brand terms."""
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    audio_cfg = (manifest.get("brief") or {}).get("audio") or {}
    if audio_cfg.get("language") != "es" or not audio_cfg.get("narration", True):
        return []
    audio_scripts_dir = str(REPO_ROOT / "scripts" / "audio")
    if audio_scripts_dir not in sys.path:
        sys.path.insert(0, audio_scripts_dir)
    from astrade_phonetics import find_unadapted_english_tts  # type: ignore

    violations: list[str] = []
    for shot in manifest.get("shots", []):
        nar = shot.get("narration") or ""
        if not nar.strip():
            continue
        hits = find_unadapted_english_tts(nar)
        if hits:
            violations.append(f"{shot.get('id', '?')}: {', '.join(hits)}")
    return violations


def collect_primary_routes_and_models(
    manifest_path: Path,
    only_jobs: set[str] | None = None,
) -> tuple[list[str], list[str], dict]:
    """Collect active pending routes and their model files (respecting done statuses & only_jobs)."""
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    mdir = manifest_path.parent
    sys.path.insert(0, str(VIDEO_DIRECTOR_DIR / "scripts"))
    sys.path.insert(0, str(COLAB_RUNNER_DIR / "scripts"))
    import colab as upstream_colab  # type: ignore

    routes: list[str] = []

    def push(rid: str | None) -> None:
        if rid and rid != "-" and rid in upstream_colab.ROUTES and rid not in routes:
            routes.append(rid)

    def want(jid: str) -> bool:
        return (not only_jobs) or (jid in only_jobs)

    for shot in manifest.get("shots", []):
        sid = shot.get("id", "")
        st = shot.get("still") or {}
        approved = st.get("approved")
        approved_ok = bool(approved and (mdir / approved).is_file())
        if want(f"{sid}_still") and not (st.get("status") == "done" and approved_ok):
            push(st.get("route"))
        vd = shot.get("video") or {}
        if want(f"{sid}_video") and vd.get("status") != "done":
            push(vd.get("route"))
        if not only_jobs:
            for ex in shot.get("extra", []):
                push(ex.get("route"))

    audio = manifest.get("audio") or {}
    for k in ("voiceover", "music"):
        entry = audio.get(k)
        if isinstance(entry, dict) and want(k) and entry.get("status") != "done":
            push(entry.get("route"))
    if not only_jobs:
        for fx in audio.get("sfx", []):
            push(fx.get("route"))

    model_files = sorted({f for rid in routes for f in upstream_colab.route_models(rid)})
    catalog = json.loads(MODELS_JSON.read_text(encoding="utf-8")).get("files", {}) if MODELS_JSON.is_file() else {}
    return routes, model_files, catalog


def print_license_warnings(
    manifest_path: Path,
    primary_only: bool = True,
    only_jobs: set[str] | None = None,
) -> None:
    """Inspect manifest models/routes and print commercial-license & gated warnings."""
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    commercial = bool((manifest.get("brief") or {}).get("commercial_use", False))

    sys.path.insert(0, str(VIDEO_DIRECTOR_DIR / "scripts"))
    sys.path.insert(0, str(COLAB_RUNNER_DIR / "scripts"))
    import colab as upstream_colab  # type: ignore

    if primary_only:
        routes, model_files, catalog = collect_primary_routes_and_models(manifest_path, only_jobs=only_jobs)
    else:
        routes = upstream_colab.used_routes(manifest)
        model_files = sorted({f for rid in routes for f in upstream_colab.route_models(rid)})
        catalog = json.loads(MODELS_JSON.read_text(encoding="utf-8")).get("files", {}) if MODELS_JSON.is_file() else {}

    scope_label = "rutas activas (--primary-only)" if primary_only else "rutas + fallbacks (--include-fallbacks)"
    print(f"\n=== Licencias de modelos y requisitos ({scope_label}) ===")
    print(f"Rutas evaluadas: {', '.join(routes) if routes else 'ninguna'}")
    print(f"commercial_use en manifest: {commercial}")
    gated_files: list[str] = []
    restricted: list[str] = []
    for fname in model_files:
        info = catalog.get(fname) or {}
        lic = info.get("license", "desconocida")
        gated = bool(info.get("gated", False))
        if gated:
            gated_files.append(fname)
        low = lic.lower()
        if any(k in low for k in ("not osi", "non-commercial", "restrict", "unknown", "unverified", "community")):
            restricted.append(f"  - {fname}: {lic}")

    if restricted:
        print("Modelos con restricciones o verificación pendiente:")
        for line in restricted:
            print(line)
    else:
        print("OK: Todos los modelos activos detectados en models.json usan licencias permisivas (Apache-2.0 / MIT).")

    if not primary_only or any("ltx" in f.lower() for f in model_files):
        print("Recordatorio clave (según video tD1WKyOtrwA & quality-playbook.md):")
        print("  * FLUX.2 Klein 4B (tier draft) usa Apache-2.0; FLUX.2 Klein 9B restringe uso comercial local.")
        print("  * Familia LTX-2 usa Lightricks LTX-2 Community License (no aprobada por OSI; revisar antes de uso comercial).")
    if gated_files:
        has_tok = bool(os.environ.get("HF_TOKEN"))
        print(f"Modelos gated detectados ({len(gated_files)}): {', '.join(gated_files)}")
        print(f"  HF_TOKEN local en entorno: {'PRESENTE' if has_tok else 'AUSENTE (exporta $env:HF_TOKEN antes de ejecutar)'}")
    else:
        print("Modelos gated detectados: 0 (no requiere HF_TOKEN).")


def cmd_check(_args: argparse.Namespace) -> int:
    print("=" * 70)
    print("CHECK — OPEN HIGGSFIELD SKILLS + GOOGLE COLAB CLI")
    print("=" * 70)
    colab_exe = find_colab_exe()
    if not colab_exe:
        print("[FAIL] `colab` CLI no encontrado en PATH.", file=sys.stderr)
        return 1
    print(f"[OK] colab CLI: {colab_exe}")

    missing_paths = [
        p for p in (UPSTREAM_MANIFEST, VIDEO_DIRECTOR_DIR / "SKILL.md", COLAB_RUNNER_DIR / "SKILL.md", DIRECT_PY, COLAB_RUNNER_PY, REMOTE_RUNNER)
        if not p.exists()
    ]
    if missing_paths:
        for p in missing_paths:
            print(f"[FAIL] Falta archivo requerido: {p}", file=sys.stderr)
        return 1

    up = json.loads(UPSTREAM_MANIFEST.read_text(encoding="utf-8"))
    print(f"[OK] Upstream instalado: {up.get('skill_count')} skills (commit {up.get('commit', '?')[:10]})")
    if (COLAB_SKILL_DIR / "SKILL.md").is_file():
        print(f"[OK] Skill puente detectada: {COLAB_SKILL_DIR / 'SKILL.md'}")

    run_stream([str(colab_exe), "usage"], "Consultando balance en Google Colab CLI")
    run_stream([sys.executable, str(DIRECT_PY), "routes"], "Validando tabla de rutas de video-director")
    print("\n[CHECK OK] Todo listo para usar Open Higgsfield Skills en Google Colab (0 CU gastados).")
    return 0


def run_estimate(
    manifest_path: Path,
    gpu: str,
    cu_per_hour: float | None = None,
    primary_only: bool = True,
    only_jobs: list[str] | None = None,
) -> int:
    if not manifest_path.is_file():
        raise FileNotFoundError(f"Manifiesto no encontrado: {manifest_path}")
    colab_exe = find_colab_exe()
    if colab_exe:
        run_stream([str(colab_exe), "usage"], "Balance actual en Google Colab CLI", check=False)

    est_cmd = [sys.executable, str(COLAB_RUNNER_PY), "estimate", str(manifest_path), "--gpu", gpu]
    if cu_per_hour is not None:
        est_cmd += ["--cu-per-hour", str(cu_per_hour)]
    run_stream(est_cmd, f"Estimación base upstream (incluyendo fallbacks) para GPU {gpu}")

    only_set = set(only_jobs) if only_jobs else None
    if primary_only:
        sys.path.insert(0, str(VIDEO_DIRECTOR_DIR / "scripts"))
        sys.path.insert(0, str(COLAB_RUNNER_DIR / "scripts"))
        import colab as upstream_colab  # type: ignore

        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        _, model_files, _ = collect_primary_routes_and_models(manifest_path, only_jobs=only_set)
        est_primary = upstream_colab.estimate(manifest, gpu, cu_per_hour, model_files=model_files)
        scope_tag = f"--only-jobs {','.join(only_jobs)}" if only_jobs else "sin fallbacks ni completados"
        print(f"\n>> Estimación optimizada (--primary-only, {scope_tag}) para GPU {gpu}:")
        print(json.dumps(est_primary, indent=1, ensure_ascii=False))

    violations = validate_manifest_phonetics_es(manifest_path)
    if violations:
        print("\n[WARN] Términos en inglés sin adaptar fonéticamente en locución ES:")
        for v in violations:
            print(f"  - {v}")
        print("  Usa `scripts/audio/astrade_phonetics.py` (`tréiding`, `tréid`/`tréids`, `As Tréid`, `bréik íven`, `stóp lós`, `téik prófit`).")
    else:
        print("\n[OK] Fonética ES+EN de locución validada (0 anglicismos sin adaptar).")

    print_license_warnings(manifest_path, primary_only=primary_only, only_jobs=only_set)
    return 0


def cmd_estimate(args: argparse.Namespace) -> int:
    return run_estimate(
        Path(args.manifest).resolve(),
        args.gpu,
        args.cu_per_hour,
        primary_only=not getattr(args, "include_fallbacks", False),
        only_jobs=_parse_only_jobs(getattr(args, "only_jobs", "")),
    )


def _package_manifest(manifest_path: Path, out_dir: Path) -> tuple[Path, Path | None, str]:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    mid = manifest["id"]
    out_dir.mkdir(parents=True, exist_ok=True)
    pkg_cmd = [
        sys.executable,
        str(DIRECT_PY),
        "package",
        "--target",
        "google-colab",
        str(manifest_path),
        "--out",
        str(out_dir),
    ]
    run_stream(pkg_cmd, f"Empaquetando manifiesto '{mid}' para Google Colab")

    bundle_zip = out_dir / f"{mid}-google-colab.zip"
    if not bundle_zip.is_file():
        raise FileNotFoundError(f"No se encontró el bundle esperado: {bundle_zip}")
    assets_zip = out_dir / f"{mid}-google-colab-assets.zip"
    return bundle_zip, (assets_zip if assets_zip.is_file() else None), mid


def _launch_colab(args: argparse.Namespace, mode: str) -> int:
    manifest_path = Path(args.manifest).resolve()
    primary_only = not getattr(args, "include_fallbacks", False)
    only_jobs = _parse_only_jobs(getattr(args, "only_jobs", ""))
    est_gpu = "L4" if args.gpu == "auto" else args.gpu
    run_estimate(
        manifest_path,
        est_gpu,
        getattr(args, "cu_per_hour", None),
        primary_only=primary_only,
        only_jobs=only_jobs,
    )

    violations = validate_manifest_phonetics_es(manifest_path)
    if violations and not getattr(args, "skip_phonetics_check", False):
        print("\n[PHONETICS GATE] Bloqueado lanzamiento en Google Colab (0 CU gastados):", file=sys.stderr)
        for v in violations:
            print(f"  - {v}", file=sys.stderr)
        print(
            "Normaliza `shots[*].narration` con `scripts/audio/astrade_phonetics.py` "
            "(o pasa `--skip-phonetics-check` bajo tu responsabilidad).",
            file=sys.stderr,
        )
        return 2

    if not args.yes:
        print("\n[SPEND GATE] No se inició ninguna sesión en Google Colab (0 CU gastados).")
        print("Revisa la estimación, tu balance `colab usage` y las licencias arriba.")
        print(f"Para ejecutar realmente en Colab, vuelve a correr con `--yes` (GPU elegida: {args.gpu}).")
        return 3

    colab_exe = find_colab_exe()
    if not colab_exe:
        raise FileNotFoundError("`colab` CLI no encontrado en PATH.")

    out_dir = Path(args.out).resolve()
    bundle_zip, assets_zip, mid = _package_manifest(manifest_path, out_dir)

    session = args.session
    subprocess.run([str(colab_exe), "stop", "-s", session], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    gpu_candidates: list[tuple[str, bool]] = (
        [("L4", False), ("G4", False), ("A100", False), ("T4", True), ("T4", False)]
        if args.gpu == "auto"
        else [(args.gpu, False)]
    )
    assigned_gpu: str | None = None
    for cand_gpu, high_mem in gpu_candidates:
        new_cmd = [str(colab_exe), "new", "-s", session, "--gpu", cand_gpu]
        label = cand_gpu
        if high_mem:
            new_cmd.append("--high-mem")
            label = f"{cand_gpu} --high-mem"
        rc = run_stream(
            new_cmd,
            f"Intentando crear VM Google Colab ({label})",
            check=False,
            extra_env={"COLAB_CLI_RETRY_BACKOFF": "3"},
        )
        if rc == 0:
            assigned_gpu = label
            print(f"\n[OK] VM asignada con GPU {assigned_gpu}", flush=True)
            break
    if not assigned_gpu:
        tried = ", ".join(f"{g}{'+high-mem' if hm else ''}" for g, hm in gpu_candidates)
        raise RuntimeError(f"Sin capacidad GPU en Colab ({tried}: Service Unavailable). 0 CU gastados.")

    stop_on_exit = mode == "batch"
    succeeded = False
    try:
        time.sleep(3)
        drive_mounted = False
        if args.drive_cache:
            print("\n>> Montando Google Drive para caché persistente de modelos (timeout 60s)...")
            try:
                dm = subprocess.run(
                    [str(colab_exe), "drivemount", "-s", session, "/content/drive"],
                    timeout=60,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                )
                drive_mounted = dm.returncode == 0
                if not drive_mounted:
                    print("[warn] Falló colab drivemount; se continuará usando el disco temporal NVMe de la VM.")
            except subprocess.TimeoutExpired:
                print("[warn] colab drivemount superó 60s (OAuth pendiente en navegador); continuando en disco temporal NVMe.")

        known_packs = (
            json.loads(CUSTOM_NODES_LOCK.read_text(encoding="utf-8")).get("packs", {})
            if CUSTOM_NODES_LOCK.is_file()
            else {}
        )
        cfg = {
            "mode": mode,
            "tier": args.tier,
            "max_minutes": args.max_minutes,
            "drive_cache": bool(args.drive_cache and drive_mounted),
            "drive_cache_dir": args.drive_cache_dir,
            "has_assets": assets_zip is not None,
            "primary_only": primary_only,
            "only_jobs": only_jobs,
            "known_packs": known_packs,
        }
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as tf:
            json.dump(cfg, tf, indent=2)
            cfg_tmp = Path(tf.name)
        try:
            run_stream([str(colab_exe), "upload", "-s", session, str(cfg_tmp), "/content/ohs_run_config.json"], "Subiendo configuración de ejecución")
        finally:
            cfg_tmp.unlink(missing_ok=True)

        run_stream([str(colab_exe), "upload", "-s", session, str(bundle_zip), "/content/ohs_bundle.zip"], f"Subiendo bundle ({bundle_zip.name})")
        if assets_zip is not None:
            run_stream([str(colab_exe), "upload", "-s", session, str(assets_zip), "/content/ohs_assets.zip"], f"Subiendo assets ({assets_zip.name})")
        run_stream([str(colab_exe), "upload", "-s", session, str(REMOTE_RUNNER), "/content/remote_runner_open_higgsfield.py"], "Subiendo runner remoto")

        exec_cmd = [str(colab_exe), "exec", "-s", session, "-f", str(REMOTE_RUNNER), "--timeout", "0"]
        hf_token = os.environ.get("HF_TOKEN")
        if hf_token:
            exec_cmd += ["--env", f"HF_TOKEN={hf_token}"]

        exec_rc = run_stream(exec_cmd, f"Ejecutando pipeline en Colab ({mode})", check=False, redact_secrets=True)

        if mode == "batch":
            local_outputs_zip = out_dir / f"{mid}-outputs.zip"
            dl_rc = run_stream(
                [str(colab_exe), "download", "-s", session, "/content/ohs_outputs.zip", str(local_outputs_zip)],
                "Descargando outputs de Colab",
                check=(exec_rc == 0),
            )
            if exec_rc != 0:
                raise RuntimeError(f"El runner remoto en Colab terminó con código {exec_rc} (outputs descargados={dl_rc == 0}).")
            run_stream(
                [sys.executable, str(COLAB_RUNNER_PY), "ingest", str(manifest_path), str(local_outputs_zip)],
                "Integrando resultados en el manifiesto (colab.py ingest)",
            )
        else:
            if exec_rc != 0:
                raise RuntimeError(f"El runner túnel en Colab terminó con código {exec_rc}.")
            print(f"\n[TUNNEL ACTIVO] Cuando termines de usar `direct.py run`, apaga la sesión con:")
            print(f"  colab stop -s {session}")
        succeeded = True
        return 0
    finally:
        if stop_on_exit or not succeeded:
            print(f"\n>> Liberando sesión Google Colab '{session}'...")
            subprocess.run([str(colab_exe), "stop", "-s", session], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Google Colab CLI orchestrator for open-higgsfield-skills")
    sub = p.add_subparsers(dest="command", required=True)

    sp_chk = sub.add_parser("check", help="Verificar colab CLI, balance, 37 skills y rutas")
    sp_chk.set_defaults(func=cmd_check)

    sp_est = sub.add_parser("estimate", help="Estimar tiempo/CU y revisar licencias comerciales")
    sp_est.add_argument("--manifest", required=True, help="Ruta a manifest.json")
    sp_est.add_argument("--gpu", default="L4", choices=["T4", "L4", "A100", "H100"], help="GPU objetivo (default: L4)")
    sp_est.add_argument("--cu-per-hour", type=float, help="Sobrescribir tarifa CU/h")
    sp_est.add_argument("--include-fallbacks", action="store_true", help="Incluir también modelos fallback y stills aprobados en la estimación")
    sp_est.add_argument("--only-jobs", default="", help="Lista separada por comas de IDs de job (ej. voiceover)")
    sp_est.set_defaults(func=cmd_estimate)

    for cmd_name, def_sess, def_max in (
        ("run", "open-higgsfield-run", 45),
        ("tunnel", "open-higgsfield-tunnel", 60),
    ):
        sp = sub.add_parser(
            cmd_name,
            help=("Ejecutar manifest completo en Colab y apagar VM" if cmd_name == "run" else "Levantar ComfyUI + cloudflared tunnel en Colab"),
        )
        sp.add_argument("--manifest", required=True, help="Ruta a manifest.json")
        sp.add_argument(
            "--gpu",
            default="L4",
            choices=["auto", "T4", "L4", "G4", "A100", "H100"],
            help="GPU objetivo ('auto' prueba L4 -> G4 -> A100; default: L4)",
        )
        sp.add_argument("--tier", default="auto", choices=["auto", "draft", "standard", "max"], help="Tier de calidad (default: auto)")
        sp.add_argument("--session", default=def_sess, help=f"Nombre de sesión Colab (default: {def_sess})")
        sp.add_argument("--out", default=str(REPO_ROOT / "dist" / "open_higgsfield"), help="Carpeta local de bundles y outputs")
        sp.add_argument("--drive-cache", action="store_true", help="Montar Google Drive y reutilizar pesos en caché")
        sp.add_argument("--drive-cache-dir", default="/content/drive/MyDrive/open-higgsfield-cache/models", help="Ruta de caché en Drive")
        sp.add_argument("--max-minutes", type=int, default=def_max, help=f"Límite de minutos (default: {def_max})")
        sp.add_argument("--cu-per-hour", type=float, help="Sobrescribir tarifa CU/h para estimación")
        sp.add_argument("--include-fallbacks", action="store_true", help="Descargar también modelos de rutas fallback (desactiva --primary-only)")
        sp.add_argument("--only-jobs", default="", help="Lista separada por comas de IDs de job a ejecutar (ej. voiceover)")
        sp.add_argument("--skip-phonetics-check", action="store_true", help="Omitir compuerta pre-TTS de pronunciación ES+EN")
        sp.add_argument("--yes", action="store_true", help="Confirmar gasto de compute units e iniciar sesión Colab")
        sp.set_defaults(func=(lambda a, m=("batch" if cmd_name == "run" else "tunnel"): _launch_colab(a, m)))

    return p


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
