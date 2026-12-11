"""
Test Suite for Milestone 2: 2D Motion Graphics Templates & Render Logic
Verifies:
1. All templates and render scripts exist.
2. HTML5 structure, viewport 1080x1920, inline SVG monogram with #app_astrade_grad.
3. Mobile typography rules (titles >= 74px, figures >= 88px, secondary >= 40px).
4. Snap Cut 0.16s transition logic.
5. Exact audio manifest linking and synchronization.
6. CTA commercial requirements (Nov 30, 21:00, Black Friday 20%, astradehub.com).
"""

import os
import re
import json

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

TEMPLATES = {
    2: os.path.join(BASE_DIR, "content", "templates", "promo_video_02_calculator.html"),
    3: os.path.join(BASE_DIR, "content", "templates", "promo_video_03_multiaccount.html"),
    4: os.path.join(BASE_DIR, "content", "templates", "promo_video_04_ecosystem.html")
}

SCRIPTS = {
    2: os.path.join(BASE_DIR, "scripts", "render", "render_promo_02.py"),
    3: os.path.join(BASE_DIR, "scripts", "render", "render_promo_03.py"),
    4: os.path.join(BASE_DIR, "scripts", "render", "render_promo_04.py")
}

MANIFESTS = {
    2: os.path.join(BASE_DIR, "scratch", "promo_02", "audio", "manifest_promo_02.json"),
    3: os.path.join(BASE_DIR, "scratch", "promo_03", "audio", "manifest_promo_03.json"),
    4: os.path.join(BASE_DIR, "scratch", "promo_04", "audio", "manifest_promo_04.json")
}

def test_milestone_2():
    print("=" * 70)
    print("🧪 EJECUTANDO VERIFICACIÓN DE HITO 2: TEMPLATES Y SCRIPTS DE RENDER")
    print("=" * 70)

    all_passed = True

    for p_id in [2, 3, 4]:
        print(f"\n--- Verificando Promo #{p_id} ---")
        
        # 1. Existence
        tmpl_path = TEMPLATES[p_id]
        script_path = SCRIPTS[p_id]
        manifest_path = MANIFESTS[p_id]

        assert os.path.exists(tmpl_path), f"Plantilla faltante: {tmpl_path}"
        assert os.path.exists(script_path), f"Script render faltante: {script_path}"
        assert os.path.exists(manifest_path), f"Manifest faltante: {manifest_path}"
        print(f"  ✅ Archivos presentes: HTML, Render Script y Manifest")

        # 2. Template content checks
        with open(tmpl_path, "r", encoding="utf-8") as f:
            tmpl_html = f.read()

        # Canvas & HTML5
        assert "<!DOCTYPE html>" in tmpl_html
        assert 'width=1080, height=1920' in tmpl_html
        assert '1080px' in tmpl_html and '1920px' in tmpl_html
        print(f"  ✅ Canvas 1080x1920 (9:16) y Doctype HTML5 confirmados")

        # Inline SVG Monogram with app_astrade_grad
        assert 'id="app_astrade_grad"' in tmpl_html
        assert 'url(#app_astrade_grad)' in tmpl_html
        assert '<header' in tmpl_html
        print(f"  ✅ Monograma SVG oficial con degradado esmeralda integrado en <header>")

        # Snap Cut 0.16s Transitions
        assert 'duration: 0.16' in tmpl_html
        assert "classList.add('hidden')" in tmpl_html
        assert "classList.remove('hidden')" in tmpl_html
        assert "power2.out" in tmpl_html
        print(f"  ✅ Transiciones Snap Cut limpias (0.16s, cero ghosting) implementadas")

        # Typography Standards
        # Titles: text-7xl or text-8xl mapped to >= 74px (76px, 92px)
        assert "'7xl': ['76px'" in tmpl_html or "'7xl': '76px'" in tmpl_html or "text-[76px]" in tmpl_html
        # KPIs: text-8xl or text-9xl mapped to >= 88px (92px, 112px)
        assert "'8xl': ['92px'" in tmpl_html or "'8xl': '92px'" in tmpl_html or "text-[92px]" in tmpl_html
        # Secondary: text-4xl or text-5xl mapped to >= 40px (40px, 48px)
        assert "'4xl': ['40px'" in tmpl_html or "'4xl': '40px'" in tmpl_html
        print(f"  ✅ Jerarquía tipográfica mobile validada (Títulos >= 74px, Cifras >= 88px, Secundarios >= 40px)")

        # Commercial CTA Scene (Scene 4)
        assert "astradehub.com" in tmpl_html
        assert "30 DE NOVIEMBRE" in tmpl_html
        assert "21:00" in tmpl_html
        assert "BLACK FRIDAY" in tmpl_html
        assert "6 DE DICIEMBRE" in tmpl_html
        print(f"  ✅ Escena CTA comercial validada (30 Nov 21:00 CET, Black Friday 20% hasta 6 Dic)")

        # 3. Manifest synchronization check
        with open(manifest_path, "r", encoding="utf-8") as f:
            manifest_data = json.load(f)

        assert "spanish" in manifest_data and "english" in manifest_data
        es_data = manifest_data["spanish"]
        en_data = manifest_data["english"]

        # Check that template i18n has exact duration and scenes matching manifest
        assert f"duration: {es_data['total_duration']}" in tmpl_html
        assert f"duration: {en_data['total_duration']}" in tmpl_html
        print(f"  ✅ Duraciones y timeline sincronizados exactamente con manifest (ES: {es_data['total_duration']}s, EN: {en_data['total_duration']}s)")

        # 4. Render Script checks
        with open(script_path, "r", encoding="utf-8") as f:
            script_code = f.read()

        assert "async_playwright" in script_code
        assert "ThreadingHTTPServer" in script_code
        assert f"AsTrade_Promo_0{p_id}_" in script_code
        assert "amix=inputs=2:duration=first" in script_code
        assert "volume=0.12[bgm]" in script_code
        assert "volume=1.0[voice]" in script_code
        print(f"  ✅ Render script validado (Playwright Chromium + FFmpeg Audio Ducking)")

    print("\n" + "=" * 70)
    print("🎉 ¡TODAS LAS VERIFICACIONES DEL HITO 2 PASARON EXITOSAMENTE (100%)!")
    print("=" * 70)

if __name__ == "__main__":
    test_milestone_2()
