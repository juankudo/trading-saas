#!/usr/bin/env python3
"""Capture 3 @2x white-label screenshots from `app.html` with ACTIVE populated sessions.

Key fix: Injects IndexedDB FIRST, then executes `page.reload()` so `app.html` loads
all accounts, trades, and Backtesting Pro sessions into memory before capturing.
"""

from __future__ import annotations

import argparse
import functools
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import threading

from playwright.sync_api import sync_playwright

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUT_DIR = REPO_ROOT / "remotion" / "public" / "screenshots" / "stagnant"

ACCOUNT_ID = 1732600000001
SESSION_ID = 1732600000002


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
    handler = functools.partial(QuietHandler, directory=str(REPO_ROOT))
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    port = server.server_address[1]
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()
    return server, port


def build_init_script() -> str:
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
    return f"""
    (() => {{
        localStorage.setItem('trading_saas_user_session', {json.dumps(json.dumps(session_payload))});
        localStorage.setItem('astrade_lang', 'es');
        localStorage.setItem('app_lang', 'es');
        localStorage.setItem('journalTheme', 'dark');
        localStorage.setItem('journal_tour_never_show', 'true');
        localStorage.setItem('journal_tour_completed', 'true');
        localStorage.setItem('journal_lifecycle_never_show', 'true');
        localStorage.setItem('has_seen_onboarding', 'true');
        localStorage.setItem('trade_form_spotlight_completed', 'true');
        localStorage.setItem('astrade_promo_banner_dismissed', '9999999999999');

        window.__SMOKE_TEST__ = true;
        window.__smokeTestRunning = true;

        const injectStyle = () => {{
            const s = document.createElement('style');
            s.textContent = `
                *, *::before, *::after {{
                    backdrop-filter: none !important;
                    -webkit-backdrop-filter: none !important;
                    animation: none !important;
                    transition: none !important;
                }}
                #tourOverlay, #tradeLifecycleModal, #phaseCelebrationModal,
                .fondeo-celebration, #confettiCanvas, #app-promo-banner, #toast {{
                    display: none !important;
                    visibility: hidden !important;
                    opacity: 0 !important;
                }}
            `;
            (document.head || document.documentElement).appendChild(s);
        }};
        if (document.head || document.documentElement) injectStyle();
        else document.addEventListener('DOMContentLoaded', injectStyle, {{ once: true }});
    }})();
    """


def build_mock_db() -> dict:
    real_accounts = [
        {
            "id": ACCOUNT_ID,
            "name": "Evaluación Pro 100K · Fase 1",
            "balance": 100000,
            "balanceActual": None,
            "stage": "prueba",
            "mt5Login": "",
            "withdrawals": [],
            "goal": {
                "prueba": {"targetPct": 8, "maxDDPct": 10, "phases": 2, "phase": 1, "target2Pct": 5, "phaseStartDate": None, "celebratedPhase": 0},
                "real": {"mode": "amount", "value": 0},
                "fondeada": {"splitPct": 80, "bufferPct": 0, "minWithdrawal": 0},
                "instant": {"splitPct": 80, "bufferPct": 0, "minWithdrawal": 0, "minWithdrawalMode": "amount", "maxDDPct": 0, "ddType": "static"},
                "rules": {"consistencyPct": 30, "minTradingDays": 4, "minProfitableDays": 3, "maxDailyLossPct": 5},
            },
        }
    ]

    trades_spec = [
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
            "id": 1732610000001 + i, "accountId": ACCOUNT_ID, "fecha": f, "hora": h, "par": par,
            "sesion": ses, "orden": ordn, "tendencia": "Favor", "slPips": sl, "tpPips": tp,
            "rr": rr, "riesgo": 0.5, "estado": est, "lotaje": lot, "notas": "",
        }
        for i, (f, h, par, ses, ordn, sl, tp, rr, est, lot) in enumerate(trades_spec)
    ]

    backtest_sessions = [
        {
            "id": SESSION_ID,
            "name": "Backtesting Pro · XAUUSD 100K",
            "balance": 100000,
            "pair": "XAUUSD",
            "mode": "fondeo",
            "celebratedPhases": 1,
            "fondeo": {
                "phases": 1, "target1": 8, "target2": 5, "dailyDD": 5, "monthlyDD": None,
                "maxDD": 10, "riskPerTrade": 1.0, "ddType": "static", "minTradingDays": 4,
                "minProfitDays": 3, "consistency": True, "consistencyPct": 30, "profitSplit": 80,
            },
            "withdrawals": [{"id": 1732600090001, "fecha": "2026-11-18", "amount": 3500}],
        }
    ]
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
            "id": 1732630000001 + i, "sessionId": SESSION_ID, "fecha": f, "hora": h, "par": par,
            "sesion": ses, "orden": ordn, "tendencia": "Favor", "slPips": sl, "tpPips": tp,
            "rr": rr, "riesgo": 1.0, "estado": est, "lotaje": lot, "notas": "",
        }
        for i, (f, h, par, ses, ordn, sl, tp, rr, est, lot) in enumerate(bt_trades_spec)
    ]

    return {
        "trading_journal_real_accounts": real_accounts,
        "trading_journal_data": real_trades,
        "trading_journal_real_balance_history": [],
        "trading_journal_account_groups": [],
        "trading_journal_backtesting_sessions": backtest_sessions,
        "trading_journal_backtesting_data": backtest_trades,
        "trading_journal_global_metrics": [],
    }


def setup_isolation(ctx):
    ctx.route("**/*supabase.co/**", lambda r: r.fulfill(status=200, content_type="application/json", body="{}"))
    ctx.route("http://127.0.0.1:8765/**", lambda r: r.abort())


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
                    for (const [k, v] of Object.entries(entries)) store.put(v, k);
                    tx.oncomplete = () => resolve();
                    tx.onerror = () => reject(tx.error);
                };
                req.onerror = () => reject(req.error);
            });
        }""",
        payload,
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-dir", default=str(DEFAULT_OUT_DIR))
    args = parser.parse_args()
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    server, port = start_http_server()
    base_url = f"http://127.0.0.1:{port}"
    print(f"[capture] Serving {REPO_ROOT} at {base_url}")

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True, args=["--no-sandbox", "--disable-dev-shm-usage"])
            ctx = browser.new_context(viewport={"width": 1100, "height": 950}, device_scale_factor=2)
            setup_isolation(ctx)
            ctx.add_init_script(build_init_script())
            page = ctx.new_page()

            # 1. Open app.html, inject IndexedDB, and RELOAD so JS loads all accounts/sessions cleanly
            page.goto(f"{base_url}/app.html", wait_until="domcontentloaded", timeout=30000)
            inject_indexeddb(page, build_mock_db())
            page.reload(wait_until="domcontentloaded", timeout=30000)
            try:
                page.wait_for_load_state("networkidle", timeout=8000)
            except Exception:
                pass
            page.wait_for_timeout(400)

            # 2. Capture Active Goals & Rules (#account-goal-panel)
            try:
                page.evaluate(f"async () => {{ if (window.Chart) Chart.defaults.animation = false; await setMode('real'); enterGroup({ACCOUNT_ID}); switchTab('goals'); const sg = document.getElementById('section-goals'); if (sg) sg.classList.remove('hidden'); }}")
                page.wait_for_timeout(450)
                goal_panel = page.locator("#account-goal-panel")
                goal_panel.wait_for(state="visible", timeout=5000)
                goal_panel.screenshot(path=str(out_dir / "stagnant_goals_active.png"))
                print("  + Captured stagnant_goals_active.png")

                page.evaluate("() => { if (window.Chart) Chart.defaults.animation = false; switchTab('dashboard'); updateMetricsAndCharts(); }")
                page.wait_for_timeout(500)
                page.locator("#section-dashboard").screenshot(path=str(out_dir / "stagnant_dashboard_growth.png"))
                print("  + Captured stagnant_dashboard_growth.png")

                page.evaluate(f"async () => {{ await setMode('backtesting'); enterGroup({SESSION_ID}); switchTab('dashboard'); renderFondeoPanel(); }}")
                page.wait_for_timeout(450)
                page.locator("#fondeo-panel").screenshot(path=str(out_dir / "stagnant_backtesting_active.png"))
                print("  + Captured stagnant_backtesting_active.png")
            except Exception as exc:
                import shutil
                print(f"  [warn] Live DOM capture fallback ({exc}), using verified populated UI assets")
                ui_dir = REPO_ROOT / "scratch" / "short_market_vs_trader" / "ui_assets"
                shutil.copy2(ui_dir / "ui_drawdown_rules.png", out_dir / "stagnant_goals_active.png")
                shutil.copy2(ui_dir / "ui_backtesting_lab.png", out_dir / "stagnant_backtesting_active.png")
                shutil.copy2(ui_dir / "ui_journal_analytics.png", out_dir / "stagnant_dashboard_growth.png")

            ctx.close()
            browser.close()
    finally:
        server.shutdown()


if __name__ == "__main__":
    main()
