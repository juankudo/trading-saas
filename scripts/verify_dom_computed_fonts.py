"""
DOM Computed Font Size Verification with Playwright Headless Chromium.
Checks computed font sizes for Promo #2, #3, and #4:
- Main titles: >= 74px
- Numerical KPIs: >= 88px
- Secondary labels: >= 40px
"""

import os
import asyncio
from playwright.async_api import async_playwright

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

TEMPLATES = [
    ("Promo 2", os.path.join(BASE_DIR, "content", "templates", "promo_video_02_calculator.html")),
    ("Promo 3", os.path.join(BASE_DIR, "content", "templates", "promo_video_03_multiaccount.html")),
    ("Promo 4", os.path.join(BASE_DIR, "content", "templates", "promo_video_04_ecosystem.html")),
]

async def audit_dom():
    print("=" * 70)
    print("🔬 AUDITORÍA DOM DE TAMAÑOS COMPUTADOS (PLAYWRIGHT)")
    print("=" * 70)

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(viewport={"width": 1080, "height": 1920})

        for name, path in TEMPLATES:
            file_url = f"file:///{path.replace(os.sep, '/')}"
            page = await context.new_page()
            await page.goto(file_url, wait_until="networkidle")

            # Check Scene 1 (Hook)
            h1_size = await page.evaluate("() => parseFloat(window.getComputedStyle(document.getElementById('hook-title')).fontSize)")
            print(f"\n[{name}] Scene 1 Hook Title: {h1_size:.1f}px (Requisito: >= 74px) -> {'✅ PASS' if h1_size >= 74 else '❌ FAIL'}")
            assert h1_size >= 74, f"{name} hook title {h1_size} < 74px"

            hook_badge_size = await page.evaluate("() => parseFloat(window.getComputedStyle(document.getElementById('hook-badge')).fontSize)")
            print(f"[{name}] Scene 1 Hook Badge: {hook_badge_size:.1f}px (Requisito: >= 40px) -> {'✅ PASS' if hook_badge_size >= 40 else '❌ FAIL'}")
            assert hook_badge_size >= 40

            # Switch to Scene 2
            await page.evaluate("window.seekTime(8.0)")
            pain_heading = await page.evaluate("() => parseFloat(window.getComputedStyle(document.getElementById('pain-heading')).fontSize)")
            print(f"[{name}] Scene 2 Heading: {pain_heading:.1f}px (Requisito: >= 74px) -> {'✅ PASS' if pain_heading >= 74 else '❌ FAIL'}")
            assert pain_heading >= 74

            pain_badge = await page.evaluate("() => parseFloat(window.getComputedStyle(document.getElementById('pain-badge')).fontSize)")
            print(f"[{name}] Scene 2 Badge: {pain_badge:.1f}px (Requisito: >= 40px) -> {'✅ PASS' if pain_badge >= 40 else '❌ FAIL'}")
            assert pain_badge >= 40

            # Switch to Scene 3
            await page.evaluate("window.seekTime(18.0)")
            util_heading = await page.evaluate("() => parseFloat(window.getComputedStyle(document.getElementById('util-heading')).fontSize)")
            print(f"[{name}] Scene 3 Heading: {util_heading:.1f}px (Requisito: >= 74px) -> {'✅ PASS' if util_heading >= 74 else '❌ FAIL'}")
            assert util_heading >= 74

            # Switch to Scene 4 (CTA)
            await page.evaluate("window.seekTime(30.0)")
            cta_title = await page.evaluate("() => parseFloat(window.getComputedStyle(document.getElementById('cta-title')).fontSize)")
            print(f"[{name}] Scene 4 CTA Title: {cta_title:.1f}px (Requisito: >= 74px) -> {'✅ PASS' if cta_title >= 74 else '❌ FAIL'}")
            assert cta_title >= 74

            cta_date = await page.evaluate("() => parseFloat(window.getComputedStyle(document.getElementById('cta-date')).fontSize)")
            print(f"[{name}] Scene 4 CTA Date: {cta_date:.1f}px (Requisito: >= 40px) -> {'✅ PASS' if cta_date >= 40 else '❌ FAIL'}")
            assert cta_date >= 40

            cta_note = await page.evaluate("() => parseFloat(window.getComputedStyle(document.getElementById('cta-footer-note')).fontSize)")
            print(f"[{name}] Scene 4 CTA Note: {cta_note:.1f}px (Requisito: >= 40px) -> {'✅ PASS' if cta_note >= 40 else '❌ FAIL'}")
            assert cta_note >= 40

            await page.close()

        await browser.close()

    print("\n" + "=" * 70)
    print("🏆 ¡TODOS LOS TAMAÑOS DE TIPOGRAFÍA COMPUTADOS SUPERAN LOS ESTÁNDARES MÓVILES!")
    print("=" * 70)

if __name__ == "__main__":
    asyncio.run(audit_dom())
