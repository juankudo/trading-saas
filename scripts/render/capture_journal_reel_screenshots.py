#!/usr/bin/env python3
"""Capture 4 @2x white-label screenshots from real `app.html` for AsTrade Bitácora Pro Reel.

Executed in Google Colab:
  1. journal_trade_entry.png      (#tradeModal form)
  2. journal_metrics_desktop.png  (#section-dashboard Desktop 1180x900)
  3. journal_metrics_mobile.png   (#section-dashboard Mobile 390x780)
  4. journal_multiaccount_groups.png (#section-sessions with grouped accounts & multiple balances)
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
DEFAULT_OUT_DIR = REPO_ROOT / "remotion" / "public" / "screenshots" / "journal"

ACC_1 = 1732500000001
ACC_2 = 1732500000002
ACC_3 = 1732500000003
GRP_1 = 1732500100001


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
    base_goal = {
        "prueba": {"targetPct": 8, "maxDDPct": 10, "phases": 2, "phase": 1, "target2Pct": 5, "phaseStartDate": None, "celebratedPhase": 0},
        "real": {"mode": "amount", "value": 0},
        "fondeada": {"splitPct": 80, "bufferPct": 0, "minWithdrawal": 0},
        "instant": {"splitPct": 80, "bufferPct": 0, "minWithdrawal": 0, "minWithdrawalMode": "amount", "maxDDPct": 0, "ddType": "static"},
        "rules": {"consistencyPct": 30, "minTradingDays": 4, "minProfitableDays": 3, "maxDailyLossPct": 5},
    }
    accounts = [
        {"id": ACC_1, "name": "Eval 100K · Fase 1", "balance": 100000, "balanceActual": None, "stage": "prueba", "mt5Login": "", "withdrawals": [], "goal": base_goal},
        {"id": ACC_2, "name": "Eval 50K · NY Open", "balance": 50000, "balanceActual": None, "stage": "prueba", "mt5Login": "", "withdrawals": [], "goal": base_goal},
        {"id": ACC_3, "name": "Cuenta Real 25K", "balance": 25000, "balanceActual": None, "stage": "real", "mt5Login": "", "withdrawals": [], "goal": base_goal},
    ]
    groups = [
        {"id": GRP_1, "name": "Evaluaciones Activas", "icon": "fa-layer-group", "accountIds": [ACC_1, ACC_2]},
    ]
    trades_spec = [
        (ACC_1, "2026-11-02", "08:15", "GBPUSD", "Londres", "Market Sell", 20, 40, 2.0, "SL", 2.5),
        (ACC_1, "2026-11-03", "08:30", "EURUSD", "Londres", "Market Buy", 20, 40, 2.0, "SL", 2.5),
        (ACC_1, "2026-11-05", "09:30", "XAUUSD", "New York", "Market Buy", 20, 40, 2.0, "Full TP", 2.5),
        (ACC_1, "2026-11-06", "09:30", "EURUSD", "New York", "Market Buy", 20, 40, 2.0, "Full TP", 2.5),
        (ACC_1, "2026-11-09", "09:45", "XAUUSD", "New York", "Market Sell", 20, 40, 2.0, "Full TP", 2.5),
        (ACC_1, "2026-11-10", "10:00", "EURUSD", "New York", "Market Buy", 20, 40, 2.0, "BE", 2.5),
        (ACC_1, "2026-11-12", "09:30", "XAUUSD", "New York", "Market Buy", 20, 40, 2.0, "Full TP", 2.5),
        (ACC_1, "2026-11-16", "09:30", "XAUUSD", "New York", "Market Buy", 20, 40, 2.0, "Full TP", 2.5),
        (ACC_2, "2026-11-12", "09:30", "XAUUSD", "New York", "Market Buy", 20, 40, 2.0, "Full TP", 1.25),
        (ACC_3, "2026-11-16", "09:30", "EURUSD", "New York", "Market Buy", 20, 40, 2.0, "Full TP", 0.65),
    ]
    trades = [
        {
            "id": 1732510000001 + i, "accountId": acc, "fecha": f, "hora": h, "par": par,
            "sesion": ses, "orden": ordn, "tendencia": "Favor", "slPips": sl, "tpPips": tp,
            "rr": rr, "riesgo": 0.5, "estado": est, "lotaje": lot, "notas": "",
        }
        for i, (acc, f, h, par, ses, ordn, sl, tp, rr, est, lot) in enumerate(trades_spec)
    ]
    return {
        "trading_journal_real_accounts": accounts,
        "trading_journal_data": trades,
        "trading_journal_real_balance_history": [],
        "trading_journal_account_groups": groups,
        "trading_journal_backtesting_sessions": [],
        "trading_journal_backtesting_data": [],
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

            # Desktop context
            ctx = browser.new_context(viewport={"width": 1180, "height": 900}, device_scale_factor=2)
            setup_isolation(ctx)
            ctx.add_init_script(build_init_script())
            page = ctx.new_page()
            page.goto(f"{base_url}/app.html", wait_until="domcontentloaded", timeout=30000)
            try:
                page.wait_for_load_state("networkidle", timeout=8000)
            except Exception:
                pass
            inject_indexeddb(page, build_mock_db())

            # 1. Multi-account & grouped accounts view (#section-sessions)
            page.evaluate("async () => { await setMode('real'); }")
            page.wait_for_timeout(500)
            page.locator("#section-sessions").screenshot(path=str(out_dir / "journal_multiaccount_groups.png"))
            print("  + Captured journal_multiaccount_groups.png")

            # 2. Dashboard Metrics Desktop
            page.evaluate(f"() => {{ if (window.Chart) Chart.defaults.animation = false; enterGroup({ACC_1}); switchTab('dashboard'); updateMetricsAndCharts(); }}")
            page.wait_for_timeout(500)
            page.locator("#section-dashboard").screenshot(path=str(out_dir / "journal_metrics_desktop.png"))
            print("  + Captured journal_metrics_desktop.png")

            # 3. Trade Entry Modal (#tradeModal)
            page.evaluate("""() => {
                openTradeModal();
                const setVal = (id, v) => { const el = document.getElementById(id); if (el) el.value = v; };
                setVal('trade-par', 'XAUUSD');
                setVal('trade-sesion', 'New York');
                setVal('trade-sl', '20');
                setVal('trade-tp', '40');
                setVal('trade-riesgo', '0.5');
                setVal('trade-estado', 'Full TP');
            }""")
            page.wait_for_timeout(350)
            modal_box = page.locator("#tradeModal > div").first
            modal_box.screenshot(path=str(out_dir / "journal_trade_entry.png"))
            print("  + Captured journal_trade_entry.png")
            ctx.close()

            # 4. Mobile context for Multiplatform view
            m_ctx = browser.new_context(viewport={"width": 390, "height": 780}, device_scale_factor=2)
            setup_isolation(m_ctx)
            m_ctx.add_init_script(build_init_script())
            m_page = m_ctx.new_page()
            m_page.goto(f"{base_url}/app.html", wait_until="domcontentloaded", timeout=30000)
            try:
                m_page.wait_for_load_state("networkidle", timeout=8000)
            except Exception:
                pass
            inject_indexeddb(m_page, build_mock_db())
            m_page.evaluate(f"async () => {{ if (window.Chart) Chart.defaults.animation = false; await setMode('real'); enterGroup({ACC_1}); switchTab('dashboard'); updateMetricsAndCharts(); }}")
            m_page.wait_for_timeout(500)
            m_page.screenshot(path=str(out_dir / "journal_metrics_mobile.png"))
            print("  + Captured journal_metrics_mobile.png")
            m_ctx.close()
            browser.close()
    finally:
        server.shutdown()


if __name__ == "__main__":
    main()
