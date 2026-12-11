#!/usr/bin/env python3
"""Playwright @2x White-Label Calculator Screenshot Capture for AsTradeCalcReel.

Captures 3 crisp dark-theme Spanish screenshots directly from `calculadora/index.html`
into `remotion/public/screenshots/` (designed for execution in Google Colab;
`--check` / `--dry-run` run locally with zero Playwright/Chromium or PIL calls):
1. calc_vertical_stack.png   (520x920 @2x, #calculatorWorkspace, NAS100 -> 40.00)
2. calc_setups_calculated.png (1060x780 @2x, #calculatorWorkspace, 6 setups -> 2.50, 0.10, 2.50, 5.00, 0.96, 1.16)
3. calc_setups_copied.png    (1060x620 @2x, .setups-column collapsed, 6 amber .copy-done pills)
"""

from __future__ import annotations

import argparse
import functools
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import re
import sys
import threading
from typing import Any, Dict, List, Optional, Sequence, Tuple

BASE_DIR = Path(__file__).resolve().parents[2]
DEFAULT_OUT_DIR = BASE_DIR / "remotion" / "public" / "screenshots"

REQUIRED_SOURCE_FILES: Tuple[str, ...] = (
    "calculadora/index.html",
    "calculadora/js/app.js",
    "calculadora/css/styles.css",
    "calculadora/js/theme.js",
    "js/auth.js",
    "js/i18n.js",
)

MOCK_EXCHANGE_RATES: Dict[str, float] = {
    "USD": 1.0,
    "EUR": 0.92,
    "GBP": 0.79,
    "JPY": 154.0,
    "AUD": 1.52,
    "CAD": 1.39,
    "CHF": 0.88,
}

# Mirrors INSTRUMENTS in calculadora/js/app.js
INSTRUMENTS_PIP_VAL: Dict[str, float] = {
    "fx": 10.0,
    "fx_jpy": 1000.0,
    "gold": 10.0,
    "silver": 50.0,
    "nas100": 1.0,
    "us30": 1.0,
    "dax": 1.0,
    "btc": 1.0,
    "eth": 1.0,
}

PRESETS: List[Dict[str, Any]] = [
    {
        "id": 1732400100001,
        "group": "Metales",
        "name": "Eval 50K · NY Open",
        "balance": 50000,
        "riskPct": 1.0,
        "instKey": "gold",
        "instName": "XAUUSD",
        "quoteCurrency": "USD",
        "accountCurrency": "USD",
    },
    {
        "id": 1732400100002,
        "group": "Metales",
        "name": "Cuenta 10K · Plata",
        "balance": 10000,
        "riskPct": 1.0,
        "instKey": "silver",
        "instName": "XAGUSD",
        "quoteCurrency": "USD",
        "accountCurrency": "USD",
    },
    {
        "id": 1732400100003,
        "group": "Forex Majors",
        "name": "Eval 100K · Fase 1",
        "balance": 100000,
        "riskPct": 0.5,
        "instKey": "fx",
        "instName": "EURUSD",
        "quoteCurrency": "USD",
        "accountCurrency": "USD",
    },
    {
        "id": 1732400100004,
        "group": "Forex Majors",
        "name": "Fondeada 200K · Core",
        "balance": 200000,
        "riskPct": 0.5,
        "instKey": "fx",
        "instName": "GBPUSD",
        "quoteCurrency": "USD",
        "accountCurrency": "USD",
    },
    {
        "id": 1732400100005,
        "group": "Forex Majors",
        "name": "Eval 25K · Tokyo",
        "balance": 25000,
        "riskPct": 0.5,
        "instKey": "fx_jpy",
        "instName": "USDJPY",
        "quoteCurrency": "JPY",
        "accountCurrency": "USD",
    },
    {
        "id": 1732400100006,
        "group": "Forex Crosses",
        "name": "Eval 15K · Londres",
        "balance": 15000,
        "riskPct": 1.0,
        "instKey": "fx_jpy",
        "instName": "GBPJPY",
        "quoteCurrency": "JPY",
        "accountCurrency": "USD",
    },
]

EXPECTED_MAIN_NAS100_LOT = "40.00"
EXPECTED_SETUP_LOTAGES: Tuple[str, ...] = ("2.50", "0.10", "2.50", "5.00", "0.96", "1.16")
EXPECTED_GROUPS: Tuple[str, ...] = ("Metales", "Forex Majors", "Forex Crosses")

_B_L = r"(?<![a-zA-ZáéíóúüñÁÉÍÓÚÜÑ])"
_B_R = r"(?![a-zA-ZáéíóúüñÁÉÍÓÚÜÑ])"

FORBIDDEN_PATTERNS: List[Tuple[str, str]] = [
    ("FTMO", rf"{_B_L}ftmo{_B_R}"),
    ("FundedNext", r"funded\s*next"),
    ("MyForexFunds", r"my\s*forex\s*funds"),
    ("The Funded Trader", r"the\s*funded\s*trader"),
    ("Topstep", r"top\s*step"),
    ("Apex", rf"{_B_L}apex{_B_R}"),
    ("Funding Pips", r"funding\s*pips"),
    ("E8 Funding", r"e8\s*funding"),
    ("MFF", rf"{_B_L}mff{_B_R}"),
    ("6.66", r"(?<!\d)6[.,]66(?!\d)"),
    ("13", r"(?<!\d)13(?!\d)"),
]


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args: Any) -> None:
        pass

    def do_GET(self) -> None:
        if self.path == "/favicon.ico":
            self.send_response(204)
            self.end_headers()
            return
        super().do_GET()


def start_http_server() -> Tuple[ThreadingHTTPServer, int]:
    handler = functools.partial(QuietHandler, directory=str(BASE_DIR))
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, port


def verify_no_forbidden_terms(text: str, source_name: str) -> None:
    if not text:
        return
    hits: List[str] = []
    for label, pat in FORBIDDEN_PATTERNS:
        m = re.search(pat, text, flags=re.IGNORECASE)
        if m:
            hits.append(f"{label} ({m.group(0)!r})")
    if hits:
        raise RuntimeError(
            f"White-label / forbidden-number violation in {source_name}: " + "; ".join(hits)
        )


def compute_lot_ieee754(
    balance: float,
    risk_pct: float,
    sl_pips: float,
    inst_key: str,
    quote_cur: str,
    acct_cur: str,
    rates: Dict[str, float],
) -> str:
    """Replicate exact JS float64 lotage calculation from calculadora/js/app.js."""
    risk_amount = balance * (risk_pct / 100.0)
    pip_val_quote = INSTRUMENTS_PIP_VAL[inst_key]
    if quote_cur == acct_cur:
        pip_val_acct = pip_val_quote
    else:
        pip_val_acct = (pip_val_quote / rates[quote_cur]) * rates[acct_cur]
    lot = risk_amount / (sl_pips * pip_val_acct)
    return f"{lot:.2f}"


def run_dry_checks() -> None:
    """Validate source files, white-label/number rules on presets, and exact IEEE-754 lotage math."""
    missing = [rel for rel in REQUIRED_SOURCE_FILES if not (BASE_DIR / rel).is_file()]
    if missing:
        raise FileNotFoundError("Missing required calculator file(s): " + ", ".join(missing))

    verify_no_forbidden_terms(json.dumps(PRESETS, ensure_ascii=False), "PRESETS payload")

    main_lot = compute_lot_ieee754(
        balance=100000.0,
        risk_pct=1.0,
        sl_pips=25.0,
        inst_key="nas100",
        quote_cur="USD",
        acct_cur="USD",
        rates=MOCK_EXCHANGE_RATES,
    )
    if main_lot != EXPECTED_MAIN_NAS100_LOT:
        raise AssertionError(f"NAS100 main lotage mismatch: {main_lot!r} != {EXPECTED_MAIN_NAS100_LOT!r}")

    computed_setups: List[str] = []
    for preset in PRESETS:
        lot_str = compute_lot_ieee754(
            balance=float(preset["balance"]),
            risk_pct=float(preset["riskPct"]),
            sl_pips=20.0,
            inst_key=str(preset["instKey"]),
            quote_cur=str(preset["quoteCurrency"]),
            acct_cur=str(preset["accountCurrency"]),
            rates=MOCK_EXCHANGE_RATES,
        )
        verify_no_forbidden_terms(lot_str, f"preset {preset['instName']}")
        computed_setups.append(lot_str)

    if tuple(computed_setups) != EXPECTED_SETUP_LOTAGES:
        raise AssertionError(
            f"Setup lotages mismatch: {tuple(computed_setups)!r} != {EXPECTED_SETUP_LOTAGES!r}"
        )

    print(
        "[check/dry-run] OK: all 6 calculator files exist, presets pass white-label & no-6.66/13 checks, "
        f"main NAS100={main_lot}, setups={', '.join(computed_setups)}."
    )


def build_init_script(collapsed: bool, unlock_presets_height: bool = False) -> str:
    session_payload = {
        "id": "usr_astrade_pro",
        "email": "trader@astradehub.com",
        "name": "Trader Pro",
        "subscription": {
            "status": "active",
            "plan": "Pro",
            "plan_name": "Membresía Pro",
            "provider": "stripe",
            "current_period_end": "2030-12-31T23:59:59.000Z",
        },
    }
    extra_css = (
        "#presetsGrid { max-height: none !important; overflow: visible !important; }"
        if unlock_presets_height
        else ""
    )

    return f"""
    (() => {{
        localStorage.setItem('trading_saas_user_session', {json.dumps(json.dumps(session_payload))});
        localStorage.setItem('astrade_lang', 'es');
        localStorage.setItem('app_lang', 'es');
        localStorage.setItem('calcTheme', 'dark');
        localStorage.setItem('hideGoldPipsTip', '1');
        localStorage.setItem('calculatorPanelCollapsed', {json.dumps('1' if collapsed else '0')});
        localStorage.setItem('last_calc_balance', '100000');
        localStorage.setItem('last_calc_risk', '1.0');
        localStorage.setItem('last_calc_inst', 'gold');
        localStorage.setItem('last_calc_currency', 'USD');
        localStorage.setItem('lot_calc_presets_v3', {json.dumps(json.dumps(PRESETS, ensure_ascii=False))});
        localStorage.removeItem('lot_calc_collapsed_groups_v1');

        try {{
            Object.defineProperty(navigator, 'clipboard', {{
                configurable: true,
                value: {{
                    writeText: async () => {{}},
                    readText: async () => ''
                }}
            }});
        }} catch (_e) {{
            if (navigator.clipboard) {{
                navigator.clipboard.writeText = async () => {{}};
            }}
        }}

        const injectStyle = () => {{
            if (document.getElementById('astrade-capture-zero-blur')) return;
            const s = document.createElement('style');
            s.id = 'astrade-capture-zero-blur';
            s.textContent = `
                *, *::before, *::after {{
                    backdrop-filter: none !important;
                    -webkit-backdrop-filter: none !important;
                    filter: none !important;
                    animation: none !important;
                    transition: none !important;
                }}
                #goldPipsModal,
                #saveSetupModal {{
                    display: none !important;
                    visibility: hidden !important;
                    opacity: 0 !important;
                }}
                {extra_css}
            `;
            (document.head || document.documentElement).appendChild(s);
        }};
        if (document.head || document.documentElement) {{
            injectStyle();
        }} else {{
            document.addEventListener('DOMContentLoaded', injectStyle, {{ once: true }});
        }}
    }})();
    """


def setup_network_isolation(context: Any) -> None:
    context.route(
        "**/*supabase.co/**",
        lambda route: route.fulfill(status=200, content_type="application/json", body="{}"),
    )
    context.route("http://127.0.0.1:8765/**", lambda route: route.abort())
    context.route(
        "https://open.er-api.com/**",
        lambda route: route.fulfill(
            status=200,
            content_type="application/json",
            body=json.dumps({"result": "success", "rates": MOCK_EXCHANGE_RATES}),
        ),
    )


def optimize_png(path: Path) -> Tuple[Tuple[int, int], int]:
    from PIL import Image  # Lazy import so --check/--dry-run require zero PIL

    with Image.open(path) as img:
        rgb = img.convert("RGB")
        rgb.save(path, format="PNG", optimize=True, compress_level=9)
        return rgb.size, path.stat().st_size


def assert_dom_white_label_clean(page: Any, target_locator: Any, label: str) -> None:
    verify_no_forbidden_terms(target_locator.inner_text(), f"{label} target.innerText")
    attr_text = target_locator.evaluate(
        """(el) => {
            const attrs = ['placeholder', 'title', 'aria-label', 'alt'];
            const vals = [];
            el.querySelectorAll('[placeholder],[title],[aria-label],[alt]').forEach((node) => {
                for (const a of attrs) {
                    const v = node.getAttribute(a);
                    if (v) vals.push(v);
                }
            });
            return vals.join(' | ');
        }"""
    )
    verify_no_forbidden_terms(attr_text, f"{label} target attributes")
    verify_no_forbidden_terms(page.evaluate("() => document.body.innerText || ''"), f"{label} body.innerText")


def open_calculator_page(
    browser: Any,
    base_url: str,
    viewport: Dict[str, int],
    collapsed: bool,
    unlock_presets_height: bool = False,
) -> Tuple[Any, Any]:
    context = browser.new_context(
        viewport=viewport,
        device_scale_factor=2,
        permissions=["clipboard-read", "clipboard-write"],
    )
    setup_network_isolation(context)
    context.add_init_script(build_init_script(collapsed=collapsed, unlock_presets_height=unlock_presets_height))
    page = context.new_page()

    page.goto(f"{base_url}/calculadora/index.html", wait_until="domcontentloaded", timeout=30000)
    try:
        page.wait_for_load_state("networkidle", timeout=10000)
    except Exception:
        pass
    page.evaluate("() => document.fonts ? document.fonts.ready : Promise.resolve()")
    page.locator("#apiStatus i.fa-bolt").wait_for(state="attached", timeout=10000)

    page.evaluate(
        """() => {
            if (window.i18n && typeof window.i18n.setLanguage === 'function') {
                window.i18n.setLanguage('es');
            }
            const setupGroup = document.getElementById('setupGroup');
            if (setupGroup) {
                setupGroup.setAttribute('placeholder', 'Ej: Cuentas de Evaluación');
            }
        }"""
    )
    return context, page


def capture_all_screenshots(out_dir: Path) -> List[Tuple[str, Tuple[int, int], int]]:
    from playwright.sync_api import sync_playwright  # Lazy import so --check/--dry-run need zero Playwright

    run_dry_checks()
    out_dir.mkdir(parents=True, exist_ok=True)

    server, port = start_http_server()
    base_url = f"http://127.0.0.1:{port}"
    print(f"[capture] Serving {BASE_DIR} on {base_url}")

    results: List[Tuple[str, Tuple[int, int], int]] = []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(
                headless=True,
                args=[
                    "--no-sandbox",
                    "--disable-dev-shm-usage",
                    "--background-color=0d1117",
                ],
            )
            try:
                # 1. calc_vertical_stack.png (520x920 @2x)
                ctx1, page1 = open_calculator_page(
                    browser,
                    base_url,
                    viewport={"width": 520, "height": 920},
                    collapsed=False,
                    unlock_presets_height=True,
                )
                try:
                    page1.evaluate(
                        """() => {
                            document.getElementById('instrument').value = 'nas100';
                            document.getElementById('accountCurrency').value = 'USD';
                            document.getElementById('balance').value = '100000';
                            document.getElementById('riskPct').value = '1.0';
                            document.getElementById('slPips').value = '25';
                            document.getElementById('presetSlPips').value = '20';
                            calculateMain();
                            selectAllPresets();
                            calculateSelectedPresets();
                        }"""
                    )
                    page1.wait_for_timeout(150)

                    unit_lbl = page1.locator("#unitLabel").inner_text().strip()
                    lot_val = page1.locator("#resultLot").inner_text().strip()
                    if unit_lbl.lower() != "puntos":
                        raise RuntimeError(f"Shot 1 expected #unitLabel=='Puntos', got {unit_lbl!r}")
                    if lot_val != EXPECTED_MAIN_NAS100_LOT:
                        raise RuntimeError(
                            f"Shot 1 expected #resultLot=={EXPECTED_MAIN_NAS100_LOT!r}, got {lot_val!r}"
                        )

                    ws1 = page1.locator("#calculatorWorkspace")
                    ws1.wait_for(state="visible", timeout=10000)
                    assert_dom_white_label_clean(page1, ws1, "calc_vertical_stack")
                    p1 = out_dir / "calc_vertical_stack.png"
                    ws1.screenshot(path=str(p1))
                    dims1, sz1 = optimize_png(p1)
                    results.append(("calc_vertical_stack.png", dims1, sz1))
                finally:
                    ctx1.close()

                # 2. calc_setups_calculated.png (1060x780 @2x)
                ctx2, page2 = open_calculator_page(
                    browser,
                    base_url,
                    viewport={"width": 1060, "height": 780},
                    collapsed=False,
                    unlock_presets_height=False,
                )
                try:
                    page2.evaluate(
                        """() => {
                            document.getElementById('instrument').value = 'gold';
                            document.getElementById('accountCurrency').value = 'USD';
                            document.getElementById('balance').value = '100000';
                            document.getElementById('riskPct').value = '1.0';
                            document.getElementById('slPips').value = '20';
                            document.getElementById('presetSlPips').value = '20';
                            calculateMain();
                            selectAllPresets();
                            calculateSelectedPresets();
                        }"""
                    )
                    page2.wait_for_timeout(150)

                    lot_gold = page2.locator("#resultLot").inner_text().strip()
                    if lot_gold != "5.00":
                        raise RuntimeError(f"Shot 2 expected gold #resultLot=='5.00', got {lot_gold!r}")

                    grid_text = page2.locator("#presetsGrid").inner_text()
                    for expected_group in EXPECTED_GROUPS:
                        if expected_group.upper() not in grid_text.upper():
                            print(f"[warn] Shot 2 group header {expected_group!r} not in #presetsGrid", flush=True)
                    for expected_lot in EXPECTED_SETUP_LOTAGES:
                        if expected_lot not in grid_text:
                            print(f"[warn] Shot 2 setup lotage {expected_lot!r} not in #presetsGrid", flush=True)

                    ws2 = page2.locator("#calculatorWorkspace")
                    ws2.wait_for(state="visible", timeout=10000)
                    assert_dom_white_label_clean(page2, ws2, "calc_setups_calculated")
                    p2 = out_dir / "calc_setups_calculated.png"
                    ws2.screenshot(path=str(p2))
                    dims2, sz2 = optimize_png(p2)
                    results.append(("calc_setups_calculated.png", dims2, sz2))
                finally:
                    ctx2.close()

                # 3. calc_setups_copied.png (1060x620 @2x, collapsed setups grid)
                ctx3, page3 = open_calculator_page(
                    browser,
                    base_url,
                    viewport={"width": 1060, "height": 620},
                    collapsed=True,
                    unlock_presets_height=False,
                )
                try:
                    page3.evaluate(
                        """() => {
                            document.getElementById('presetSlPips').value = '20';
                            selectAllPresets();
                            calculateSelectedPresets();
                        }"""
                    )
                    page3.wait_for_timeout(100)

                    copy_buttons = page3.locator('#presetsGrid .preset-card button[onclick*="copyLotage"]')
                    btn_count = copy_buttons.count()
                    if btn_count != len(PRESETS):
                        print(f"[warn] Shot 3 expected {len(PRESETS)} copy buttons, found {btn_count}", flush=True)
                    for i in range(btn_count):
                        copy_buttons.nth(i).click()
                    page3.wait_for_timeout(150)

                    done_count = page3.locator("#presetsGrid button.copy-done").count()
                    if done_count != len(PRESETS):
                        print(f"[warn] Shot 3 expected {len(PRESETS)} .copy-done buttons, got {done_count}", flush=True)

                    setups_col = page3.locator(".setups-column")
                    setups_col.wait_for(state="visible", timeout=10000)
                    assert_dom_white_label_clean(page3, setups_col, "calc_setups_copied")
                    p3 = out_dir / "calc_setups_copied.png"
                    setups_col.screenshot(path=str(p3))
                    dims3, sz3 = optimize_png(p3)
                    results.append(("calc_setups_copied.png", dims3, sz3))
                finally:
                    ctx3.close()
            finally:
                browser.close()
    finally:
        server.shutdown()

    return results


def parse_args(argv: Optional[Sequence[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Capture @2x white-label calculator screenshots from calculadora/index.html."
    )
    parser.add_argument(
        "--out-dir",
        type=str,
        default=str(DEFAULT_OUT_DIR),
        help=f"Output directory for PNG captures (default: {DEFAULT_OUT_DIR}).",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Validate files, presets, white-label/number rules, and IEEE-754 lotage math without Playwright.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Alias for --check: validate everything locally with zero Playwright/browser/file writes.",
    )
    return parser.parse_args(argv)


def main() -> None:
    args = parse_args()
    if args.check or args.dry_run:
        run_dry_checks()
        return

    rows = capture_all_screenshots(Path(args.out_dir))
    for fname, (w, h), sz in rows:
        print(f"  - {fname}: {w}x{h} ({sz / 1024:.1f} KB)")
    print(f"[capture] Completed {len(rows)} @2x screenshots -> {args.out_dir}")


if __name__ == "__main__":
    main()
