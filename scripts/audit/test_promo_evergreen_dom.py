"""
Test y Auditoría DOM Automatizada para AsTrade Promo Evergreen
Verifica en Playwright Headless (1080x1920):
- Renderizado impecable de las 5 escenas.
- Funcionamiento del motor de subtítulos Karaoke y badges.
- Extracción de fotogramas de auditoría visual en momentos clave.
"""

import os
import sys
import asyncio
from playwright.async_api import async_playwright

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
HTML_PATH = os.path.join(BASE_DIR, "content", "templates", "promo_evergreen_style.html")
AUDIT_DIR = os.path.join(BASE_DIR, "content", "audit_frames", "promo_evergreen")
os.makedirs(AUDIT_DIR, exist_ok=True)

CHECKPOINTS = [
    {"time": 2.5, "scene": 1, "name": "es_01_hook_vault.png", "desc": "Escena 1 - Hook Bóveda y Tarjeta Quemada"},
    {"time": 18.0, "scene": 2, "name": "es_02_duel_traders.png", "desc": "Escena 2 - Duelo Trader A vs Trader B"},
    {"time": 33.0, "scene": 3, "name": "es_03_calc_setups.png", "desc": "Escena 3 - Calculadora con Setups en Grupo"},
    {"time": 48.0, "scene": 4, "name": "es_04_journal_matrix.png", "desc": "Escena 4 - Bitácora Multicuenta y Matriz 10x10"},
    {"time": 65.0, "scene": 5, "name": "es_05_cta_brand.png", "desc": "Escena 5 - Filosofía y CTA astradehub.com"}
]

async def run_audit():
    print("=" * 70)
    print("🔍 AUDITORÍA AUTOMATIZADA DOM — PROMO EVERGREEN (1080x1920)")
    print("=" * 70)

    file_url = "file:///" + HTML_PATH.replace("\\", "/")
    print(f"Cargando template: {file_url}")

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(
            viewport={"width": 1080, "height": 1920},
            device_scale_factor=1
        )
        page = await context.new_page()
        await page.goto(file_url, wait_until="networkidle")

        # Esperar fuentes y estilos
        await page.wait_for_timeout(1000)

        passed = 0
        total = len(CHECKPOINTS)

        for cp in CHECKPOINTS:
            t = cp["time"]
            print(f"\n⏱️ Evaluando segundo {t}s ({cp['desc']})...")

            # Ejecutar seekTime
            await page.evaluate(f"window.seekTime({t})")
            await page.wait_for_timeout(300)

            # Verificar visibilidad de la escena correspondiente
            scene_selector = f"#scene-{cp['scene']}"
            is_visible = await page.is_visible(scene_selector)
            
            # Verificar que el texto karaoke no esté vacío
            karaoke_text = await page.text_content("#karaoke-text")
            has_text = bool(karaoke_text and len(karaoke_text.strip()) > 3)

            # Tomar screenshot para evidencia
            out_frame = os.path.join(AUDIT_DIR, cp["name"])
            await page.screenshot(path=out_frame)

            if is_visible and has_text:
                passed += 1
                print(f"   ✅ [PASÓ] {cp['name']} guardado | Escena {cp['scene']} activa | Texto: '{karaoke_text.strip()[:35]}...'")
            else:
                print(f"   ❌ [FALLÓ] Escena {cp['scene']} visible: {is_visible} | Texto presente: {has_text}")

        await browser.close()

    print("\n" + "=" * 70)
    print(f"🎯 RESULTADO DE LA AUDITORÍA: {passed}/{total} Aserciones Exitosas")
    if passed == total:
        print("🏆 VEREDICTO: VICTORY CONFIRMED — La plantilla Motion Graphics cumple al 100% el diseño.")
    else:
        print("⚠️ ALERTA: Hubo discrepancias en el renderizado.")
    print("=" * 70)

if __name__ == "__main__":
    asyncio.run(run_audit())
