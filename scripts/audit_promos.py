"""
Auditoría Visual Automatizada (Dual-Pass Engine) — AsTrade Promos #2, #3, #4
=============================================================================
Motor determinista de verificación visual que audita:
1. Pass 1 (DOM & Geometry Audit vía Playwright Chromium Headless a 1080x1920):
   - Títulos / Headlines >= 74px (getComputedStyle(el).fontSize).
   - Cifras de P&L / KPIs >= 88px (getComputedStyle(el).fontSize).
   - Textos y etiquetas secundarias >= 40px (getComputedStyle(el).fontSize).
   - Contención de cajas delimitadoras: scrollWidth <= clientWidth, cero desbordes horizontales.
   - Cero solapamientos entre elementos críticos de texto e interfaz en la escena activa.
   - Presencia del monograma SVG oficial en línea (#app_astrade_grad) y dimensiones no nulas.

2. Pass 2 (Video Keyframe Extraction & Pixel Audit vía FFmpeg + Pillow):
   - Extracción de fotogramas PNG de alta resolución en 4 escenas clave (Hook, Pain, Utility, CTA).
   - Resolución exacta de 1080x1920 (9:16 vertical mobile-first).
   - Límites de luminancia promedio: 15 < luminancia < 160 (sin pantalla negra ni blanca).
   - Confirmación de píxeles con gradiente esmeralda de marca (#059669 / #10b981 / #34d399).
"""

import os
import sys
import argparse
import subprocess
import asyncio
from PIL import Image, ImageStat
from playwright.async_api import async_playwright

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TEMPLATES_DIR = os.path.join(BASE_DIR, "content", "templates")
VIDEOS_DIR = os.path.join(BASE_DIR, "content", "deliverables", "videos")
AUDIT_FRAMES_DIR = os.path.join(BASE_DIR, "content", "audit_frames")

PROMOS_CONFIG = {
    2: {
        "slug": "02_calculator",
        "template": "promo_video_02_calculator.html",
        "es_video": "AsTrade_Promo_02_ES_Motion.mp4",
        "en_video": "AsTrade_Promo_02_EN_Motion.mp4",
        "title": "Calculadora de Lotaje & Gestión de Riesgo",
        "timestamps": {
            "es": [("01_hook", "00:00:03.000"), ("02_pain", "00:00:09.000"), ("03_utility", "00:00:18.000"), ("04_cta", "00:00:30.000")],
            "en": [("01_hook", "00:00:03.000"), ("02_pain", "00:00:09.500"), ("03_utility", "00:00:18.500"), ("04_cta", "00:00:31.000")]
        }
    },
    3: {
        "slug": "03_multiaccount",
        "template": "promo_video_03_multiaccount.html",
        "es_video": "AsTrade_Promo_03_ES_Motion.mp4",
        "en_video": "AsTrade_Promo_03_EN_Motion.mp4",
        "title": "Bitácora Multicuenta, Metas de Fondeo & Capital Real",
        "timestamps": {
            "es": [("01_hook", "00:00:03.000"), ("02_pain", "00:00:10.000"), ("03_utility", "00:00:21.000"), ("04_cta", "00:00:33.000")],
            "en": [("01_hook", "00:00:03.000"), ("02_pain", "00:00:09.500"), ("03_utility", "00:00:20.000"), ("04_cta", "00:00:33.000")]
        }
    },
    4: {
        "slug": "04_ecosystem",
        "template": "promo_video_04_ecosystem.html",
        "es_video": "AsTrade_Promo_04_ES_Motion.mp4",
        "en_video": "AsTrade_Promo_04_EN_Motion.mp4",
        "title": "Ecosistema Integral AsTrade (All-in-One Suite)",
        "timestamps": {
            "es": [("01_hook", "00:00:02.500"), ("02_pain", "00:00:09.500"), ("03_utility", "00:00:20.500"), ("04_cta", "00:00:34.000")],
            "en": [("01_hook", "00:00:02.500"), ("02_pain", "00:00:09.000"), ("03_utility", "00:00:20.500"), ("04_cta", "00:00:34.000")]
        }
    }
}

SCENE_KEYS = ["hook", "pain", "utility", "cta"]


# =============================================================================
# PASS 1: DOM & GEOMETRY AUDIT (Playwright Chromium Headless)
# =============================================================================

async def run_pass1_dom_audit(promos_to_audit):
    print("\n" + "=" * 80)
    print("🚀 PASS 1: AUDITORÍA DOM & GEOMETRÍA (PLAYWRIGHT CHROMIUM 1080x1920)")
    print("=" * 80)
    
    total_checks = 0
    passed_checks = 0
    errors = []

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page(viewport={"width": 1080, "height": 1920})

        for promo_id in promos_to_audit:
            cfg = PROMOS_CONFIG[promo_id]
            template_path = os.path.join(TEMPLATES_DIR, cfg["template"])
            assert os.path.exists(template_path), f"Plantilla no encontrada: {template_path}"
            
            for lang in ["es", "en"]:
                url = f"file:///{os.path.abspath(template_path).replace('\\', '/')}?lang={lang}"
                print(f"\n📱 [Promo #{promo_id} — {lang.upper()}] Navegando a: {cfg['template']}?lang={lang}")
                
                await page.goto(url, wait_until="domcontentloaded")
                await page.wait_for_timeout(350)

                # 1. Official inline SVG monogram presence and dimensions
                monogram_res = await page.evaluate("""() => {
                    const svg = document.querySelector('header svg');
                    const grad = document.querySelector('#app_astrade_grad');
                    if (!svg) return { ok: false, msg: 'Falta etiqueta SVG en header' };
                    if (!grad) return { ok: false, msg: 'Falta gradiente #app_astrade_grad' };
                    const rect = svg.getBoundingClientRect();
                    if (rect.width <= 0 || rect.height <= 0) {
                        return { ok: false, msg: 'Dimensiones nulas de SVG: ' + rect.width + 'x' + rect.height };
                    }
                    return { ok: true, width: rect.width, height: rect.height };
                }""")
                
                total_checks += 1
                if monogram_res["ok"]:
                    passed_checks += 1
                    print(f"  ✅ Monograma SVG oficial AsTrade: Detectado (#{monogram_res['width']}x{monogram_res['height']}px con #app_astrade_grad)")
                else:
                    errors.append(f"Promo #{promo_id} {lang} Monograma error: {monogram_res['msg']}")
                    print(f"  ❌ Monograma SVG oficial AsTrade: FALLÓ ({monogram_res['msg']})")

                # Audit each of the 4 scenes
                for sc in SCENE_KEYS:
                    await page.evaluate(f"showScene('{sc}')")
                    
                    scene_audit = await page.evaluate(f"""() => {{
                        const sceneEl = document.getElementById('scene-{sc}');
                        if (!sceneEl) return {{ ok: false, error: 'Escena no encontrada: scene-{sc}' }};
                        
                        // Check 1: Titles / Headlines >= 74px
                        const titleEl = sceneEl.querySelector('h1, h2, #hook-title, #pain-heading, #util-heading, #cta-title');
                        let titleFs = 0;
                        if (titleEl) {{
                            titleFs = parseFloat(window.getComputedStyle(titleEl).fontSize);
                        }}
                        
                        // Check 2: P&L figures / KPIs >= 88px
                        const kpiEls = sceneEl.querySelectorAll('.text-8xl, .text-9xl, #pain-loss, #hook-stat-slow, #hook-stat-fast');
                        const kpiSizes = [];
                        kpiEls.forEach(el => {{
                            kpiSizes.push(parseFloat(window.getComputedStyle(el).fontSize));
                        }});
                        
                        // Check 3: Secondary labels / text >= 40px
                        const textNodes = [];
                        sceneEl.querySelectorAll('p, span, div, h1, h2, h3, a, button').forEach(el => {{
                            const text = (el.innerText || '').trim();
                            if (text && el.children.length === 0) {{
                                const fs = parseFloat(window.getComputedStyle(el).fontSize);
                                textNodes.push({{ text: text.substring(0, 25), fs: fs, id: el.id, cls: el.className }});
                            }}
                        }});
                        const minFs = textNodes.length > 0 ? Math.min(...textNodes.map(t => t.fs)) : 0;
                        
                        // Check 4: Zero horizontal overflow (scrollWidth <= clientWidth + 1px tolerance)
                        const overflows = [];
                        sceneEl.querySelectorAll('*').forEach(el => {{
                            if (el.scrollWidth > el.clientWidth + 1 && el.clientWidth > 0) {{
                                overflows.push({{
                                    tag: el.tagName,
                                    cls: el.className,
                                    id: el.id,
                                    scrollWidth: el.scrollWidth,
                                    clientWidth: el.clientWidth
                                }});
                            }}
                        }});
                        
                        // Check 5: Zero overlapping bounding boxes among direct children blocks
                        const blocks = Array.from(sceneEl.children).filter(el => {{
                            const s = window.getComputedStyle(el);
                            return s.display !== 'none' && s.visibility !== 'hidden';
                        }});
                        const overlaps = [];
                        for (let i = 0; i < blocks.length; i++) {{
                            const r1 = blocks[i].getBoundingClientRect();
                            for (let j = i + 1; j < blocks.length; j++) {{
                                const r2 = blocks[j].getBoundingClientRect();
                                const x_overlap = Math.max(0, Math.min(r1.right, r2.right) - Math.max(r1.left, r2.left));
                                const y_overlap = Math.max(0, Math.min(r1.bottom, r2.bottom) - Math.max(r1.top, r2.top));
                                if (x_overlap > 1 && y_overlap > 1) {{
                                    overlaps.push({{ b1: blocks[i].className, b2: blocks[j].className, x: x_overlap, y: y_overlap }});
                                }}
                            }}
                        }}
                        
                        return {{
                            ok: true,
                            titleFs: titleFs,
                            kpiSizes: kpiSizes,
                            minFs: minFs,
                            overflows: overflows,
                            overlaps: overlaps
                        }};
                    }}""")
                    
                    if not scene_audit["ok"]:
                        errors.append(f"Promo #{promo_id} {lang} scene-{sc}: {scene_audit.get('error')}")
                        continue
                    
                    # Programmatic assertions
                    # 1. Title >= 74px
                    total_checks += 1
                    t_fs = scene_audit["titleFs"]
                    if t_fs >= 74.0:
                        passed_checks += 1
                    else:
                        errors.append(f"Promo #{promo_id} {lang} scene-{sc}: Title font size {t_fs}px < 74px")

                    # 2. P&L figures / KPIs >= 88px (if present in scene)
                    kpi_sizes = scene_audit["kpiSizes"]
                    if kpi_sizes:
                        total_checks += 1
                        min_kpi = min(kpi_sizes)
                        if min_kpi >= 88.0:
                            passed_checks += 1
                        else:
                            errors.append(f"Promo #{promo_id} {lang} scene-{sc}: KPI font size {min_kpi}px < 88px")

                    # 3. Secondary labels >= 40px
                    total_checks += 1
                    min_fs = scene_audit["minFs"]
                    if min_fs >= 40.0:
                        passed_checks += 1
                    else:
                        errors.append(f"Promo #{promo_id} {lang} scene-{sc}: Min text font size {min_fs}px < 40px")

                    # 4. Bounding box containment: zero horizontal overflow
                    total_checks += 1
                    overflow_count = len(scene_audit["overflows"])
                    if overflow_count == 0:
                        passed_checks += 1
                    else:
                        errors.append(f"Promo #{promo_id} {lang} scene-{sc}: {overflow_count} overflowing elements found ({scene_audit['overflows']})")

                    # 5. Zero overlapping bounding boxes
                    total_checks += 1
                    overlap_count = len(scene_audit["overlaps"])
                    if overlap_count == 0:
                        passed_checks += 1
                    else:
                        errors.append(f"Promo #{promo_id} {lang} scene-{sc}: {overlap_count} overlapping blocks found")

                    kpi_info = f", KPI={max(kpi_sizes)}px" if kpi_sizes else ""
                    status_icon = "✅" if (overflow_count == 0 and overlap_count == 0 and min_fs >= 40.0 and t_fs >= 74.0) else "❌"
                    print(f"  {status_icon} Escena '{sc.upper()}': Título={t_fs}px (>=74px), Mín={min_fs}px (>=40px){kpi_info}, Desbordes={overflow_count}, Solapamientos={overlap_count}")

        await browser.close()

    print("\n" + "-" * 80)
    print(f"📊 Resumen Pass 1 (DOM & Geometría): {passed_checks}/{total_checks} comprobaciones superadas con éxito.")
    if errors:
        print("❌ Errores detectados en Pass 1:")
        for err in errors:
            print(f"   - {err}")
    print("-" * 80)
    return len(errors) == 0


# =============================================================================
# PASS 2: VIDEO KEYFRAME EXTRACTION & PIXEL AUDIT (FFmpeg + Pillow)
# =============================================================================

def count_emerald_pixels(im):
    """
    Calcula deterministamente la cantidad de píxeles con la tonalidad esmeralda de AsTrade.
    Gradiente oficial: #059669 (5, 150, 105), #10b981 (16, 185, 129), #34d399 (52, 211, 153).
    """
    small = im.resize((270, 480), Image.Resampling.BOX)
    count = 0
    targets = [(5, 150, 105), (16, 185, 129), (52, 211, 153)]
    # Usar get_flattened_data para compatibilidad moderna de Pillow
    raw_data = getattr(small, "get_flattened_data", small.getdata)()
    
    # Manejar lista plana de tuplas RGB o lista plana continua
    if isinstance(raw_data[0], (tuple, list)):
        for r, g, b in raw_data:
            if (g > 90 and g > r + 25 and g > b + 10) or any((r - tr)**2 + (g - tg)**2 + (b - tb)**2 < 1800 for tr, tg, tb in targets):
                count += 1
    else:
        for i in range(0, len(raw_data), 3):
            r, g, b = raw_data[i], raw_data[i+1], raw_data[i+2]
            if (g > 90 and g > r + 25 and g > b + 10) or any((r - tr)**2 + (g - tg)**2 + (b - tb)**2 < 1800 for tr, tg, tb in targets):
                count += 1
    return count

def run_pass2_pixel_audit(promos_to_audit):
    print("\n" + "=" * 80)
    print("🎬 PASS 2: EXTRACCIÓN DE FOTOGRAMAS CLAVE & AUDITORÍA DE PÍXELES")
    print("=" * 80)
    
    os.makedirs(AUDIT_FRAMES_DIR, exist_ok=True)
    total_frames = 0
    passed_frames = 0
    errors = []

    for promo_id in promos_to_audit:
        cfg = PROMOS_CONFIG[promo_id]
        
        for lang in ["es", "en"]:
            video_name = cfg[f"{lang}_video"]
            video_path = os.path.join(VIDEOS_DIR, video_name)
            
            if not os.path.exists(video_path):
                # Fallback al alias _60fps si existe
                alt_video = os.path.join(VIDEOS_DIR, f"AsTrade_Promo_{promo_id:02d}_{lang.upper()}_60fps.mp4")
                if os.path.exists(alt_video):
                    video_path = alt_video
                else:
                    errors.append(f"Archivo de video no encontrado: {video_path}")
                    print(f"❌ Video no encontrado: {video_path}")
                    continue

            print(f"\n🎥 [Promo #{promo_id} — {lang.upper()}] Auditando archivo: {os.path.basename(video_path)}")
            scenes = cfg["timestamps"][lang]
            
            for scene_label, ts in scenes:
                out_filename = f"promo_{promo_id:02d}_{lang}_{scene_label}.png"
                out_path = os.path.join(AUDIT_FRAMES_DIR, out_filename)
                
                # Extracción vía FFmpeg con -ss rápido
                cmd = [
                    "ffmpeg", "-y",
                    "-ss", ts,
                    "-i", video_path,
                    "-frames:v", "1",
                    "-update", "1",
                    "-q:v", "2",
                    out_path
                ]
                res = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                
                total_frames += 1
                if res.returncode != 0 or not os.path.exists(out_path):
                    errors.append(f"Fallo extrayendo fotograma {scene_label} en {ts} de {video_name}")
                    print(f"  ❌ Fallo extrayendo fotograma [{ts}]")
                    continue
                
                # Inspección técnica con Pillow
                im = Image.open(out_path)
                w, h = im.size
                
                # 1. Verificación de resolución 1080x1920
                if (w, h) != (1080, 1920):
                    errors.append(f"Resolución inválida en {out_filename}: {w}x{h} (esperado 1080x1920)")
                    print(f"  ❌ Resolución errónea: {w}x{h}")
                    continue

                # 2. Verificación de límites de luminancia (15 < mean < 160)
                mean_lum = ImageStat.Stat(im.convert("L")).mean[0]
                if not (15.0 < mean_lum < 160.0):
                    errors.append(f"Luminancia fuera de límites en {out_filename}: {mean_lum:.2f}")
                    print(f"  ❌ Luminancia anormal: {mean_lum:.2f} (límites: 15..160)")
                    continue

                # 3. Confirmación de píxeles con branding esmeralda
                emerald_count = count_emerald_pixels(im)
                if emerald_count < 100:
                    errors.append(f"Presencia esmeralda insuficiente en {out_filename}: {emerald_count}px (<100)")
                    print(f"  ❌ Falta branding esmeralda: {emerald_count}px")
                    continue

                passed_frames += 1
                sz_kb = os.path.getsize(out_path) / 1024
                print(f"  ✅ [{ts}] '{scene_label}': {w}x{h} | Lum={mean_lum:.1f} | Esmeralda={emerald_count}px | {sz_kb:.1f} KB -> {out_filename}")

    print("\n" + "-" * 80)
    print(f"📊 Resumen Pass 2 (Extracción & Píxeles): {passed_frames}/{total_frames} fotogramas válidos.")
    if errors:
        print("❌ Errores detectados en Pass 2:")
        for err in errors:
            print(f"   - {err}")
    print(f"📁 Directorio de fotogramas auditados: {AUDIT_FRAMES_DIR}")
    print("-" * 80)
    return len(errors) == 0


# =============================================================================
# ENTRYPOINT CLI ORCHESTRATOR
# =============================================================================

def parse_args():
    parser = argparse.ArgumentParser(description="Auditoría Visual Automatizada para AsTrade Promos #2, #3 y #4.")
    parser.add_argument("--promo", type=str, default="2,3,4", help="Lista de promociones a auditar (separadas por comas, ej: 2,3,4).")
    parser.add_argument("--pass1-only", action="store_true", help="Ejecutar únicamente Pass 1 (DOM & Geometría).")
    parser.add_argument("--pass2-only", action="store_true", help="Ejecutar únicamente Pass 2 (Fotogramas & Píxeles).")
    return parser.parse_args()

def main():
    args = parse_args()
    
    try:
        promos = [int(p.strip()) for p in args.promo.split(",") if p.strip()]
    except ValueError:
        print(f"⚠️ Formato inválido de --promo: {args.promo}")
        sys.exit(1)

    print("=" * 80)
    print("💎 ASTRADE AUTOMATED VISUAL AUDIT ENGINE — PROMOS #2, #3, #4")
    print(f"🎯 Promociones seleccionadas: {promos}")
    print("=" * 80)

    pass1_ok = True
    pass2_ok = True

    if not args.pass2_only:
        pass1_ok = asyncio.run(run_pass1_dom_audit(promos))

    if not args.pass1_only:
        pass2_ok = run_pass2_pixel_audit(promos)

    print("\n" + "=" * 80)
    print("🏆 RESULTADO FINAL DE LA AUDITORÍA VISUAL")
    print("=" * 80)
    print(f"  Pass 1 (DOM & Geometría): {'PASÓ (100% SUCCESS)' if pass1_ok else 'FALLÓ (CON ERRORES)'}")
    print(f"  Pass 2 (Fotogramas & Píxeles): {'PASÓ (100% SUCCESS)' if pass2_ok else 'FALLÓ (CON ERRORES)'}")
    
    if pass1_ok and pass2_ok:
        print("\n✨ ¡TODAS LAS ASSERTIONS Y NORMAS VISUALES FUERON SUPERADAS SATISFACTORIAMENTE!")
        print("=" * 80)
        sys.exit(0)
    else:
        print("\n❌ SE ENCONTRARON DISCREPANCIAS O FALLOS EN LA AUDITORÍA.")
        print("=" * 80)
        sys.exit(1)

if __name__ == "__main__":
    main()
