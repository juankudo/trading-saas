"""
Auditoría Visual de Cuadros Clave — AsTrade Promo #1
Extrae fotogramas de alta resolución para verificar:
1. Tamaño de tipografía para smartphones (legibilidad móvil).
2. Monograma esmeralda oficial de AsTrade en el encabezado.
3. Transiciones 3D y ausencia de solapamiento visual.
4. Paridad bilingüe (ES y EN).
"""

import os
import subprocess

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
VIDEOS_DIR = os.path.join(BASE_DIR, "content", "deliverables", "videos")
ARTIFACT_DIR = r"C:\Users\Juan\.gemini\antigravity\brain\4f17b8c2-403b-4d61-adac-a14c2768e0ad\promo_01_audit_frames"

os.makedirs(ARTIFACT_DIR, exist_ok=True)

TIMESTAMPS = [
    ("01_hook", "00:00:03.000"),
    ("02_leak", "00:00:10.000"),
    ("03_calendar", "00:00:19.000"),
    ("04_launch_cta", "00:00:29.000")
]

VERSIONS = [
    ("es", os.path.join(VIDEOS_DIR, "AsTrade_Promo_01_ES_Motion.mp4")),
    ("en", os.path.join(VIDEOS_DIR, "AsTrade_Promo_01_EN_Motion.mp4"))
]

def main():
    print("=" * 70)
    print("🔍 AUDITORÍA VISUAL DE PROMO #1 (EXTRACCIÓN DE FOTOGRAMAS)")
    print("=" * 70)

    for prefix, video_path in VERSIONS:
        if not os.path.exists(video_path):
            alt_path = os.path.join(VIDEOS_DIR, f"AsTrade_Promo_01_{prefix.upper()}_60fps.mp4")
            if os.path.exists(alt_path):
                video_path = alt_path
            else:
                print(f"⚠️ Video no encontrado: {video_path}")
                continue

        print(f"\n📸 Auditando versión {prefix.upper()} desde: {video_path}")
        for name, ts in TIMESTAMPS:
            out_img = os.path.join(ARTIFACT_DIR, f"{prefix}_{name}.png")
            cmd = [
                "ffmpeg", "-y",
                "-ss", ts,
                "-i", video_path,
                "-frames:v", "1",
                "-update", "1",
                "-q:v", "2",
                out_img
            ]
            res = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            if res.returncode == 0 and os.path.exists(out_img):
                sz_kb = os.path.getsize(out_img) / 1024
                print(f"  ✅ [{ts}] -> {prefix}_{name}.png ({sz_kb:.1f} KB)")
            else:
                print(f"  ❌ Fallo extrayendo [{ts}]")

    print("\n" + "=" * 70)
    print("🎯 Extracción completada en:", ARTIFACT_DIR)
    print("=" * 70)

if __name__ == "__main__":
    main()
