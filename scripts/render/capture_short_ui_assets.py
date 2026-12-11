#!/usr/bin/env python3
"""
White-Label UI Asset Capture for AsTrade "Market VS Trader" 9:16 Shorts
=======================================================================
Captures crisp @2x white-label screenshots directly from the real AsTrade
web applications (`app.html` and `calculadora/index.html`) using Playwright
Chromium over a local ephemeral HTTP server.

Outputs (ES canonical + EN localized):
  scratch/short_market_vs_trader/ui_assets/
    ui_drawdown_rules.png
    ui_calculator_pro.png
    ui_journal_analytics.png
    ui_backtesting_lab.png
  scratch/short_market_vs_trader/ui_assets/en/
    ui_drawdown_rules.png
    ui_calculator_pro.png
    ui_journal_analytics.png
    ui_backtesting_lab.png

Usage:
  python scripts/render/capture_short_ui_assets.py
  python scripts/render/capture_short_ui_assets.py --lang es
  python scripts/render/capture_short_ui_assets.py --lang en
  python scripts/render/capture_short_ui_assets.py --lang all
"""

import argparse
import functools
import json
import os
import sys
import threading
import time
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

BASE_DIR = Path(__file__).resolve().parents[2]
UI_ASSETS_DIR = BASE_DIR / "scratch" / "short_market_vs_trader" / "ui_assets"

ACCOUNT_ID = 1732400000001
SESSION_ID = 1732400000002

FORBIDDEN_WHITE_LABEL_TERMS = [
    "ftmo",
    "fundednext",
    "topstep",
    "apex",
    "myforexfunds",
    "mff",
    "e8",
    "fundingpips",
    "thefundedtrader",
    "6.66",
]


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def do_GET(self):
        if self.path == "/favicon.ico":
            self.send_response(204)
            self.end_headers()
            return
        super().do_GET()


def start_http_server():
    handler = functools.partial(QuietHandler, directory=str(BASE_DIR))
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, port


def build_init_script(lang: str) -> str:
    session_payload = {
        "id": "usr_astrade_pro",
        "email": "trader@astradehub.com",
        "name": "AsTrade Pro" if lang == "en" else "Trader Pro",
        "subscription": {
            "status": "active",
            "plan": "Pro",
            "plan_name": "Pro Membership" if lang == "en" else "Membresía Pro",
            "provider": "stripe",
            "current_period_end": "2030-12-31T23:59:59.000Z",
        },
    }
    presets = [
        {
            "id": 1732400100001,
            "group": "100K Evaluations" if lang == "en" else "Evaluaciones 100K",
            "name": "100K Eval · Phase 1" if lang == "en" else "Eval 100K · Fase 1",
            "balance": 100000,
            "riskPct": 1.0,
            "instKey": "gold",
            "instName": "XAUUSD",
            "quoteCurrency": "USD",
            "accountCurrency": "USD",
        },
        {
            "id": 1732400100002,
            "group": "100K Evaluations" if lang == "en" else "Evaluaciones 100K",
            "name": "100K Funded · Core" if lang == "en" else "Cuenta Fondeada 100K",
            "balance": 100000,
            "riskPct": 0.5,
            "instKey": "fx",
            "instName": "EURUSD",
            "quoteCurrency": "USD",
            "accountCurrency": "USD",
        },
        {
            "id": 1732400100003,
            "group": "100K Evaluations" if lang == "en" else "Evaluaciones 100K",
            "name": "50K Eval · NY Open" if lang == "en" else "Eval 50K · NY Open",
            "balance": 50000,
            "riskPct": 1.0,
            "instKey": "gold",
            "instName": "XAUUSD",
            "quoteCurrency": "USD",
            "accountCurrency": "USD",
        },
        {
            "id": 1732400100004,
            "group": "100K Evaluations" if lang == "en" else "Evaluaciones 100K",
            "name": "200K Eval · Swing" if lang == "en" else "Eval 200K · Swing",
            "balance": 200000,
            "riskPct": 0.5,
            "instKey": "fx",
            "instName": "GBPUSD",
            "quoteCurrency": "USD",
            "accountCurrency": "USD",
        },
    ]

    return f"""
    (() => {{
        localStorage.setItem('trading_saas_user_session', {json.dumps(json.dumps(session_payload))});
        localStorage.setItem('astrade_lang', {json.dumps(lang)});
        localStorage.setItem('app_lang', {json.dumps(lang)});
        localStorage.setItem('journalTheme', 'dark');
        localStorage.setItem('calcTheme', 'dark');
        localStorage.setItem('journal_tour_never_show', 'true');
        localStorage.setItem('journal_tour_completed', 'true');
        localStorage.setItem('journal_lifecycle_never_show', 'true');
        localStorage.setItem('has_seen_onboarding', 'true');
        localStorage.setItem('trade_form_spotlight_completed', 'true');
        localStorage.setItem('astrade_promo_banner_dismissed', '9999999999999');
        localStorage.setItem('hideGoldPipsTip', '1');
        localStorage.setItem('calculatorPanelCollapsed', '0');
        localStorage.setItem('last_calc_balance', '100000');
        localStorage.setItem('last_calc_risk', '1.0');
        localStorage.setItem('last_calc_inst', 'gold');
        localStorage.setItem('last_calc_currency', 'USD');
        localStorage.setItem('lot_calc_presets_v3', {json.dumps(json.dumps(presets))});
        localStorage.removeItem('lot_calc_collapsed_groups_v1');

        window.__SMOKE_TEST__ = true;
        window.__smokeTestRunning = true;

        const injectStyle = () => {{
            const s = document.createElement('style');
            s.id = 'astrade-capture-zero-blur';
            s.textContent = `
                *, *::before, *::after {{
                    backdrop-filter: none !important;
                    -webkit-backdrop-filter: none !important;
                    animation: none !important;
                    transition: none !important;
                }}
                #tourOverlay,
                #tradeLifecycleModal,
                #phaseCelebrationModal,
                .fondeo-celebration,
                #confettiCanvas,
                #app-promo-banner,
                #goldPipsModal,
                #saveSetupModal,
                #toast {{
                    display: none !important;
                    visibility: hidden !important;
                    opacity: 0 !important;
                }}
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


def build_white_label_mock_db(lang: str) -> dict:
    account_name = "100K Evaluation Account" if lang == "en" else "Cuenta de Evaluación 100K"
    session_name = "Backtesting Pro · XAUUSD 100K"

    real_accounts = [
        {
            "id": ACCOUNT_ID,
            "name": account_name,
            "balance": 100000,
            "balanceActual": None,
            "balanceActualAt": None,
            "stage": "prueba",
            "mt5Login": "",
            "withdrawals": [],
            "goal": {
                "prueba": {
                    "targetPct": 8,
                    "maxDDPct": 10,
                    "phases": 2,
                    "phase": 1,
                    "target2Pct": 5,
                    "phaseStartDate": None,
                    "celebratedPhase": 0,
                },
                "real": {"mode": "amount", "value": 0},
                "fondeada": {"splitPct": 80, "bufferPct": 0, "minWithdrawal": 0},
                "instant": {
                    "splitPct": 80,
                    "bufferPct": 0,
                    "minWithdrawal": 0,
                    "minWithdrawalMode": "amount",
                    "maxDDPct": 0,
                    "ddType": "static",
                },
                "rules": {
                    "consistencyPct": 30,
                    "minTradingDays": 4,
                    "minProfitableDays": 3,
                    "maxDailyLossPct": 5,
                },
            },
        }
    ]

    # 12 resolved trades: 8 Full TP (rr=2.0, +1.00% each), 3 SL (-0.50% each), 1 BE (0.00%)
    # Math:
    #   Total Return = +6.50% ($106,500.00), < 8% target so zero celebration modal triggers
    #   Win Rate = 8 / 12 = 66.7%
    #   Profit Factor = 8.00 / 1.50 = 5.33
    #   Avg R:R = 1:2.00
    #   Consistency = 1.00 / 6.50 = 15% <= 30%
    #   Max Daily Loss = 0.50% <= 5%
    #   Trading Days = 12 >= 4, Profitable Days = 8 >= 3
    real_trades_spec = [
        ("2026-11-02", "09:30", "EURUSD", "New York", "Market Buy", 20, 40, 2.0, "SL", 2.5),
        ("2026-11-03", "09:30", "EURUSD", "New York", "Market Buy", 20, 40, 2.0, "Full TP", 2.5),
        ("2026-11-04", "09:45", "XAUUSD", "New York", "Market Buy", 20, 40, 2.0, "Full TP", 2.5),
        ("2026-11-05", "08:15", "GBPUSD", "Londres", "Market Sell", 20, 40, 2.0, "Full TP", 2.5),
        ("2026-11-06", "09:30", "US30", "New York", "Market Buy", 25, 50, 2.0, "SL", 0.8),
        ("2026-11-09", "09:30", "XAUUSD", "New York", "Market Sell", 20, 40, 2.0, "Full TP", 2.5),
        ("2026-11-10", "10:00", "EURUSD", "New York", "Market Buy", 20, 40, 2.0, "BE", 2.5),
        ("2026-11-11", "09:30", "XAUUSD", "New York", "Market Buy", 20, 40, 2.0, "Full TP", 2.5),
        ("2026-11-12", "08:30", "GBPUSD", "Londres", "Market Buy", 20, 40, 2.0, "Full TP", 2.5),
        ("2026-11-16", "09:30", "US30", "New York", "Market Sell", 25, 50, 2.0, "SL", 0.8),
        ("2026-11-17", "09:30", "EURUSD", "New York", "Market Buy", 20, 40, 2.0, "Full TP", 2.5),
        ("2026-11-18", "10:00", "XAUUSD", "New York", "Market Buy", 20, 40, 2.0, "Full TP", 2.5),
    ]
    real_trades = [
        {
            "id": 1732410000001 + idx,
            "accountId": ACCOUNT_ID,
            "fecha": fecha,
            "hora": hora,
            "par": par,
            "sesion": sesion,
            "orden": orden,
            "tendencia": "Favor",
            "slPips": sl,
            "tpPips": tp,
            "rr": rr,
            "riesgo": 0.5,
            "estado": estado,
            "lotaje": lotaje,
            "notas": "",
        }
        for idx, (fecha, hora, par, sesion, orden, sl, tp, rr, estado, lotaje) in enumerate(real_trades_spec)
    ]

    # Single initial DD snapshot ($99,500 after trade #1) so Max Drawdown cushion shows $500 / $10,000 -> $9,500 remaining
    real_balance_history = [
        {
            "id": 1732420000001,
            "date": "2026-11-02",
            "recordedAt": "2026-11-02T14:30:00.000Z",
            "accounts": [
                {
                    "accountId": ACCOUNT_ID,
                    "accountName": account_name,
                    "initialBalance": 100000,
                    "balanceActual": 99500,
                    "informed": True,
                }
            ],
        }
    ]

    backtest_sessions = [
        {
            "id": SESSION_ID,
            "name": session_name,
            "balance": 100000,
            "pair": "XAUUSD",
            "mode": "fondeo",
            "celebratedPhases": 1,
            "fondeo": {
                "phases": 1,
                "target1": 8,
                "target2": 5,
                "dailyDD": 5,
                "monthlyDD": None,
                "maxDD": 10,
                "riskPerTrade": 1.0,
                "ddType": "static",
                "minTradingDays": 4,
                "minProfitDays": 3,
                "consistency": True,
                "consistencyPct": 30,
                "profitSplit": 80,
            },
            "withdrawals": [
                {
                    "id": 1732400090001,
                    "fecha": "2026-11-18",
                    "amount": 3500,
                }
            ],
        }
    ]

    # Phase 1 (Oct 2026, +8.50% -> passes Phase 1 on Oct 12 with 23.5% consistency <= 30%)
    # Funded (Nov 2026, +5.50% = +$5,500 minus $3,500 withdrawal -> $2,000 withdrawable, 80% = $1,600)
    bt_trades_spec = [
        ("2026-10-05", "09:30", "XAUUSD", "New York", "Market Buy", 20, 40, 2.0, "Full TP", 5.0),
        ("2026-10-06", "09:30", "XAUUSD", "New York", "Market Sell", 20, 40, 2.0, "Full TP", 5.0),
        ("2026-10-07", "09:45", "XAUUSD", "New York", "Market Buy", 20, 40, 2.0, "SL", 5.0),
        ("2026-10-08", "09:30", "XAUUSD", "New York", "Market Buy", 20, 40, 2.0, "Full TP", 5.0),
        ("2026-10-09", "09:30", "XAUUSD", "New York", "Market Sell", 20, 40, 2.0, "Full TP", 5.0),
        ("2026-10-12", "09:30", "XAUUSD", "New York", "Market Buy", 20, 30, 1.5, "Full TP", 5.0),
        ("2026-11-03", "09:30", "XAUUSD", "New York", "Market Buy", 20, 40, 2.0, "Full TP", 5.0),
        ("2026-11-05", "09:30", "XAUUSD", "New York", "Market Sell", 20, 40, 2.0, "SL", 5.0),
        ("2026-11-09", "09:30", "XAUUSD", "New York", "Market Buy", 20, 50, 2.5, "Full TP", 5.0),
        ("2026-11-12", "09:30", "XAUUSD", "New York", "Market Buy", 20, 40, 2.0, "Full TP", 5.0),
    ]
    backtest_trades = [
        {
            "id": 1732430000001 + idx,
            "sessionId": SESSION_ID,
            "fecha": fecha,
            "hora": hora,
            "par": par,
            "sesion": sesion,
            "orden": orden,
            "tendencia": "Favor",
            "slPips": sl,
            "tpPips": tp,
            "rr": rr,
            "riesgo": 1.0,
            "estado": estado,
            "lotaje": lotaje,
            "notas": "",
        }
        for idx, (fecha, hora, par, sesion, orden, sl, tp, rr, estado, lotaje) in enumerate(bt_trades_spec)
    ]

    return {
        "trading_journal_real_accounts": real_accounts,
        "trading_journal_data": real_trades,
        "trading_journal_real_balance_history": real_balance_history,
        "trading_journal_account_groups": [],
        "trading_journal_backtesting_sessions": backtest_sessions,
        "trading_journal_backtesting_data": backtest_trades,
        "trading_journal_global_metrics": [],
    }


def optimize_png(path: Path):
    with Image.open(path) as img:
        rgb = img.convert("RGB")
        rgb.save(path, format="PNG", optimize=True, compress_level=9)
        return rgb.size, path.stat().st_size


def verify_no_forbidden_terms(text: str, source_name: str):
    lowered = text.lower()
    for term in FORBIDDEN_WHITE_LABEL_TERMS:
        if term in lowered:
            raise RuntimeError(f"White-label / realism violation in {source_name}: found '{term}'")


def setup_network_isolation(context):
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
            body=json.dumps(
                {
                    "result": "success",
                    "rates": {
                        "USD": 1,
                        "EUR": 0.92,
                        "GBP": 0.79,
                        "JPY": 154.0,
                        "AUD": 1.52,
                        "CAD": 1.39,
                        "CHF": 0.88,
                    },
                }
            ),
        ),
    )


def inject_indexeddb(page, payload: dict):
    page.evaluate(
        """async (entries) => {
            await new Promise((resolve, reject) => {
                const req = indexedDB.open("TradingJournalProDB", 1);
                req.onupgradeneeded = (ev) => {
                    const db = ev.target.result;
                    if (!db.objectStoreNames.contains("app_data")) db.createObjectStore("app_data");
                    if (!db.objectStoreNames.contains("handles")) db.createObjectStore("handles");
                };
                req.onsuccess = () => {
                    const db = req.result;
                    const tx = db.transaction("app_data", "readwrite");
                    const store = tx.objectStore("app_data");
                    for (const [k, v] of Object.entries(entries)) {
                        store.put(v, k);
                    }
                    tx.oncomplete = () => resolve();
                    tx.onerror = () => reject(tx.error);
                };
                req.onerror = () => reject(req.error);
            });
        }""",
        payload,
    )


def capture_for_language(browser, base_url: str, lang: str, out_dir: Path) -> list:
    out_dir.mkdir(parents=True, exist_ok=True)
    results = []

    context = browser.new_context(
        viewport={"width": 900, "height": 1000},
        device_scale_factor=2,
    )
    setup_network_isolation(context)
    context.add_init_script(build_init_script(lang))
    page = context.new_page()

    # 1. Load app.html and inject white-label IndexedDB state
    page.goto(f"{base_url}/app.html", wait_until="domcontentloaded", timeout=30000)
    try:
        page.wait_for_load_state("networkidle", timeout=10000)
    except Exception:
        pass
    page.evaluate("() => document.fonts ? document.fonts.ready : Promise.resolve()")

    mock_db = build_white_label_mock_db(lang)
    inject_indexeddb(page, mock_db)

    # Ensure language & dark theme applied cleanly, then load data and enter Real Evaluation Account
    page.evaluate(
        f"""async () => {{
            if (window.i18n && typeof window.i18n.setLanguage === 'function') {{
                window.i18n.setLanguage({json.dumps(lang)});
            }}
            if (window.Chart) Chart.defaults.animation = false;
            await setMode('real');
            enterGroup({ACCOUNT_ID});
            switchTab('goals');
        }}"""
    )
    page.wait_for_timeout(350)

    # Tune viewport for ~1.4-1.65 aspect ratio on #account-goal-panel (sm:grid-cols-2)
    page.set_viewport_size({"width": 840, "height": 900})
    page.wait_for_timeout(200)
    goal_panel = page.locator("#account-goal-panel")
    goal_panel.wait_for(state="visible", timeout=10000)
    verify_no_forbidden_terms(goal_panel.inner_text(), f"ui_drawdown_rules ({lang})")
    p_drawdown = out_dir / "ui_drawdown_rules.png"
    goal_panel.screenshot(path=str(p_drawdown))
    dims, fsize = optimize_png(p_drawdown)
    results.append(("ui_drawdown_rules.png", dims, fsize))

    # 2. Capture ui_journal_analytics.png (KPI cards + Equity Chart + Objectives & Distribution)
    page.set_viewport_size({"width": 1100, "height": 950})
    page.evaluate(
        """() => {
            if (window.Chart) Chart.defaults.animation = false;
            switchTab('dashboard');
            updateMetricsAndCharts();
        }"""
    )
    page.wait_for_timeout(450)

    # Compute exact bounding box spanning KPI grid + Chart/Objectives grid (omitting top balance/filter bar)
    dash_bbox = page.evaluate(
        """() => {
            const kpiGrid = document.querySelector('#section-dashboard > div.grid.grid-cols-2');
            const chartGrid = document.querySelector('#section-dashboard > div.grid.grid-cols-1');
            if (!kpiGrid || !chartGrid) return null;
            const r1 = kpiGrid.getBoundingClientRect();
            const r2 = chartGrid.getBoundingClientRect();
            const left = Math.max(0, Math.floor(Math.min(r1.left, r2.left) - 10));
            const top = Math.max(0, Math.floor(r1.top - 10));
            const right = Math.ceil(Math.max(r1.right, r2.right) + 10);
            const bottom = Math.ceil(r2.bottom + 10);
            return { x: left, y: top, width: right - left, height: bottom - top };
        }"""
    )
    if not dash_bbox:
        raise RuntimeError("Could not locate dashboard KPI/chart bounding boxes")

    dash_section = page.locator("#section-dashboard")
    verify_no_forbidden_terms(dash_section.inner_text(), f"ui_journal_analytics ({lang})")
    # Verify Profit Factor is populated
    pf_text = page.locator("#target-stat-pf").inner_text().strip()
    if not pf_text or pf_text == "—":
        raise RuntimeError(f"Expected populated Profit Factor, got '{pf_text}'")

    page.evaluate("window.scrollTo(0, 0)")
    page.wait_for_timeout(150)
    # Recompute after scrollTo(0,0)
    dash_bbox = page.evaluate(
        """() => {
            const kpiGrid = document.querySelector('#section-dashboard > div.grid.grid-cols-2');
            const chartGrid = document.querySelector('#section-dashboard > div.grid.grid-cols-1');
            const r1 = kpiGrid.getBoundingClientRect();
            const r2 = chartGrid.getBoundingClientRect();
            const pad = 10;
            const left = Math.max(0, Math.floor(Math.min(r1.left, r2.left) - pad));
            const top = Math.max(0, Math.floor(r1.top - pad));
            const right = Math.ceil(Math.max(r1.right, r2.right) + pad);
            const bottom = Math.ceil(r2.bottom + pad);
            return { x: left, y: top, width: right - left, height: bottom - top };
        }"""
    )
    p_journal = out_dir / "ui_journal_analytics.png"
    page.screenshot(path=str(p_journal), clip=dash_bbox)
    dims, fsize = optimize_png(p_journal)
    results.append(("ui_journal_analytics.png", dims, fsize))

    # 3. Capture ui_backtesting_lab.png (#fondeo-panel in backtesting mode)
    page.set_viewport_size({"width": 1060, "height": 1050})
    page.evaluate(
        f"""async () => {{
            await setMode('backtesting');
            enterGroup({SESSION_ID});
            switchTab('dashboard');
            if (window.i18n && typeof window.i18n.setLanguage === 'function') {{
                window.i18n.setLanguage({json.dumps(lang)});
            }}
            renderFondeoPanel();
        }}"""
    )
    page.wait_for_timeout(300)
    fondeo_panel = page.locator("#fondeo-panel")
    fondeo_panel.wait_for(state="visible", timeout=10000)
    verify_no_forbidden_terms(fondeo_panel.inner_text(), f"ui_backtesting_lab ({lang})")
    p_bt = out_dir / "ui_backtesting_lab.png"
    fondeo_panel.screenshot(path=str(p_bt))
    dims, fsize = optimize_png(p_bt)
    results.append(("ui_backtesting_lab.png", dims, fsize))

    context.close()

    # 4. Capture ui_calculator_pro.png from calculadora/index.html
    calc_ctx = browser.new_context(
        viewport={"width": 1060, "height": 760},
        device_scale_factor=2,
    )
    setup_network_isolation(calc_ctx)
    calc_ctx.add_init_script(build_init_script(lang))
    calc_page = calc_ctx.new_page()

    calc_page.goto(f"{base_url}/calculadora/index.html", wait_until="domcontentloaded", timeout=30000)
    try:
        calc_page.wait_for_load_state("networkidle", timeout=10000)
    except Exception:
        pass
    calc_page.evaluate("() => document.fonts ? document.fonts.ready : Promise.resolve()")

    calc_page.evaluate(
        f"""() => {{
            if (window.i18n && typeof window.i18n.setLanguage === 'function') {{
                window.i18n.setLanguage({json.dumps(lang)});
            }}
            document.getElementById('balance').value = '100000';
            document.getElementById('riskPct').value = '1.0';
            document.getElementById('instrument').value = 'gold';
            document.getElementById('accountCurrency').value = 'USD';
            document.getElementById('slPips').value = '20';
            document.getElementById('presetSlPips').value = '20';
            calculateMain();
            selectAllPresets();
            calculateSelectedPresets();
        }}"""
    )
    calc_page.wait_for_timeout(300)

    lot_text = calc_page.locator("#resultLot").inner_text().strip()
    if lot_text != "5.00":
        raise RuntimeError(f"Expected Calculator lot size '5.00', got '{lot_text}'")

    calc_ws = calc_page.locator("#calculatorWorkspace")
    calc_ws.wait_for(state="visible", timeout=10000)
    verify_no_forbidden_terms(calc_ws.inner_text(), f"ui_calculator_pro ({lang})")
    p_calc = out_dir / "ui_calculator_pro.png"
    calc_ws.screenshot(path=str(p_calc))
    dims, fsize = optimize_png(p_calc)
    results.append(("ui_calculator_pro.png", dims, fsize))

    calc_ctx.close()
    return results


def main():
    parser = argparse.ArgumentParser(description="Capture white-label AsTrade UI assets for 9:16 Shorts.")
    parser.add_argument("--lang", choices=["es", "en", "all"], default="all", help="Language variant(s) to capture.")
    args = parser.parse_args()

    server, port = start_http_server()
    base_url = f"http://127.0.0.1:{port}"
    print(f"[capture] Serving {BASE_DIR} on {base_url}")

    langs = ["es", "en"] if args.lang == "all" else [args.lang]
    total_bytes = 0

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(
                headless=True,
                args=[
                    "--no-sandbox",
                    "--disable-dev-shm-usage",
                    "--background-color=0b0f19",
                ],
            )
            try:
                for lang in langs:
                    out_dir = UI_ASSETS_DIR if lang == "es" else (UI_ASSETS_DIR / "en")
                    print(f"[capture] Capturing lang={lang} -> {out_dir}")
                    rows = capture_for_language(browser, base_url, lang, out_dir)
                    for fname, (w, h), sz in rows:
                        ratio = w / h if h else 0
                        total_bytes += sz
                        print(f"  - {fname}: {w}x{h} (aspect {ratio:.2f}:1), {sz / 1024:.1f} KB")
            finally:
                browser.close()
    finally:
        server.shutdown()

    total_mb = total_bytes / (1024 * 1024)
    print(f"[capture] Total ui_assets size: {total_mb:.2f} MB ({total_bytes} bytes)")
    if total_mb >= 3.0:
        print(f"[capture] ERROR: Total size {total_mb:.2f} MB exceeds 3.0 MB limit!", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
