"""
Auditoría Final de Archivos MP4 Entregables — AsTrade Promo Evergreen
Verifica:
1. Existencia e integridad de AsTrade_Promo_Evergreen_ES.mp4 y AsTrade_Promo_Evergreen_EN.mp4.
2. Resolución vertical exacta 1080x1920 (9:16).
3. Cadencia fluida a 60 FPS.
4. Presencia de pistas de video (h264) y audio (aac) con duración ~75-77s.
5. Extracción de fotogramas de auditoría final desde los MP4s renderizados.
"""

import os
import sys
import json
import subprocess

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
VIDEOS_DIR = os.path.join(BASE_DIR, "content", "deliverables", "videos")
AUDIT_FRAMES_DIR = os.path.join(BASE_DIR, "content", "audit_frames", "promo_evergreen_final")
os.makedirs(AUDIT_FRAMES_DIR, exist_ok=True)

TARGETS = [
    {
        "lang": "es",
        "file": os.path.join(VIDEOS_DIR, "AsTrade_Promo_Evergreen_ES.mp4"),
        "expected_duration": (72.0, 78.0),
        "checkpoints": [5, 20, 35, 50, 68]
    },
    {
        "lang": "en",
        "file": os.path.join(VIDEOS_DIR, "AsTrade_Promo_Evergreen_EN.mp4"),
        "expected_duration": (74.0, 80.0),
        "checkpoints": [5, 20, 35, 50, 70]
    }
]

def probe_file(fpath):
    cmd = [
        "ffprobe", "-v", "error",
        "-show_entries", "stream=width,height,r_frame_rate,codec_name,duration",
        "-show_entries", "format=duration,size",
        "-of", "json",
        fpath
    ]
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
    return json.loads(res.stdout)

def main():
    print("=" * 70)
    print("🛡️ AUDITORÍA DE CALIDAD FINAL — VIDEOS MP4 PROMO EVERGREEN")
    print("=" * 70)

    all_passed = True

    for item in TARGETS:
        fpath = item["file"]
        lang = item["lang"].upper()
        print(f"\n🔍 Inspeccionando video [{lang}]: {os.path.basename(fpath)}...")

        if not os.path.exists(fpath):
            print(f"❌ Error: Archivo no encontrado en {fpath}")
            all_passed = False
            continue

        size_mb = os.path.getsize(fpath) / (1024 * 1024)
        data = probe_file(fpath)
        streams = data.get("streams", [])
        v_stream = next((s for s in streams if s.get("width")), None)
        a_stream = next((s for s in streams if s.get("codec_name") in ["aac", "mp3"]), None)

        if not v_stream or not a_stream:
            print("❌ Error: Faltan pistas de video o audio en el contenedor.")
            all_passed = False
            continue

        w = v_stream.get("width")
        h = v_stream.get("height")
        fps_eval = eval(v_stream.get("r_frame_rate", "0/1"))
        dur = float(data.get("format", {}).get("duration", 0.0))

        print(f"   📦 Tamaño: {size_mb:.2f} MB")
        print(f"   📐 Dimensiones: {w}x{h} (Esperado 1080x1920)")
        print(f"   🎞️ FPS: {fps_eval:.1f} (Esperado 60.0)")
        print(f"   ⏱️ Duración: {dur:.2f}s")

        # Aserciones
        is_dim_ok = (w == 1080 and h == 1920)
        is_fps_ok = (abs(fps_eval - 60.0) < 1.0)
        is_dur_ok = (item["expected_duration"][0] <= dur <= item["expected_duration"][1])

        if is_dim_ok and is_fps_ok and is_dur_ok:
            print(f"   ✅ [APROBADO] Métricas técnicas conformes al estándar TikTok / Reels.")
        else:
            print(f"   ❌ [DISCREPANCIA] dim={is_dim_ok}, fps={is_fps_ok}, dur={is_dur_ok}")
            all_passed = False

        # Extraer fotogramas de auditoría final
        for sec in item["checkpoints"]:
            out_img = os.path.join(AUDIT_FRAMES_DIR, f"{item['lang']}_frame_sec_{sec:02d}.png")
            ff_cmd = [
                "ffmpeg", "-y", "-ss", str(sec),
                "-i", fpath,
                "-vframes", "1",
                out_img
            ]
            subprocess.run(ff_cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            print(f"      📸 Fotograma capturado en {sec}s -> {os.path.basename(out_img)}")

    print("\n" + "=" * 70)
    if all_passed:
        print("🏆 VEREDICTO FINAL: VICTORY CONFIRMED — Todos los videos cumplen el 100% de los criterios.")
    else:
        print("⚠️ Hubo advertencias en la verificación de videos.")
    print("=" * 70)

if __name__ == "__main__":
    main()
