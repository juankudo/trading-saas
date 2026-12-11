#!/usr/bin/env python3
"""Capture 3 @2x white-label screenshots from `app.html` for AsTrade Before/After Reel.

Uses user-scoped IndexedDB keys (`u:usr_astrade_pro:...`) matching v3.9.34+,
then executes `page.reload()` so `app.html` loads all accounts and trades cleanly:
  1. ba_dashboard_session.png (#section-dashboard: Efectividad por Sesión/Horario + Curva)
  2. ba_journal_errors.png    (#section-journal: Bitácora con notas de error/acierto y horas)
  3. ba_goals_limits.png      (#account-goal-panel: Reglas y límite diario para saber cuándo parar)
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
DEFAULT_OUT_DIR = REPO_ROOT / "remotion" / "public" / "screenshots" / "before_after"

USER_ID = "usr_astrade_pro"
ACCOUNT_ID = 1732800000001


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
        "id": USER_ID,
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
        localStorage.setItem('astrade_legacy_unscoped_purged_v1', '1');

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
            "name": "Evaluación 100K · Horario & Reglas",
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
                "rules": {"consistencyPct": 30, "minTradingDays": 4, "minProfitableDays": 3, "maxDailyLossPct": 3},
            },
        }
    ]

    trades_spec = [
        # Londres mistakes (error detected: off-plan morning chop)
        ("2026-11-02", "07:45", "GBPUSD", "Londres", "Market Sell", 20, 40, 2.0, 1.0, "SL", 2.5, "Sin esperar confirmación", "Error: entrada temprana en Londres"),
        ("2026-11-03", "08:15", "EURUSD", "Londres", "Market Buy", 20, 40, 2.0, 1.0, "SL", 2.5, "Intuición sin setup", "Error: operar fuera de horario"),
        # New York winning sessions (after AsTrade: clear edge + stops at daily limit)
        ("2026-11-04", "09:30", "XAUUSD", "New York", "Market Buy", 20, 40, 2.0, 1.0, "Full TP", 2.5, "Horario ganador NY 09:30", "Setup limpio +2.0%"),
        ("2026-11-05", "09:45", "EURUSD", "New York", "Market Buy", 20, 40, 2.0, 1.0, "Full TP", 2.5, "Con plan · Límite diario OK", "Disciplina +2.0%"),
        ("2026-11-06", "10:00", "XAUUSD", "New York", "Market Sell", 20, 40, 2.0, 1.0, "BE", 2.5, "Gestión BE protegida", "Parar tras 1 trade"),
        ("2026-11-09", "09:30", "XAUUSD", "New York", "Market Buy", 20, 40, 2.0, 1.0, "Full TP", 2.5, "Horario ganador NY 09:30", "+2.0% consistente"),
        ("2026-11-10", "09:30", "EURUSD", "New York", "Market Buy", 20, 40, 2.0, 1.0, "Full TP", 2.5, "Sin sobreoperar", "+2.0%"),
        ("2026-11-12", "09:45", "XAUUSD", "New York", "Market Buy", 20, 40, 2.0, 1.0, "Full TP", 2.5, "Con plan · Horario óptimo", "Meta diaria cumplida, parar"),
    ]

    real_trades = [
        {
            "id": 1732810000001 + i,
            "accountId": ACCOUNT_ID,
            "fecha": f,
            "hora": h,
            "par": par,
            "sesion": ses,
            "orden": ordn,
            "tendencia": "Favor",
            "pipsSL": sl,
            "pipsTP": tp,
            "rr": rr,
            "riesgo": riesgo,
            "estado": est,
            "lotaje": lot,
            "notaAntes": n_antes,
            "notaDespues": n_desp,
        }
        for i, (f, h, par, ses, ordn, sl, tp, rr, riesgo, est, lot, n_antes, n_desp) in enumerate(trades_spec)
    ]

    prefix = f"u:{USER_ID}:"
    return {
        f"{prefix}trading_journal_real_accounts": real_accounts,
        f"{prefix}trading_journal_data": real_trades,
        f"{prefix}trading_journal_real_balance_history": [],
        f"{prefix}trading_journal_account_groups": [],
        f"{prefix}trading_journal_backtesting_sessions": [],
        f"{prefix}trading_journal_backtesting_data": [],
        f"{prefix}trading_journal_global_metrics": [],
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
            ctx = browser.new_context(viewport={"width": 1100, "height": 880}, device_scale_factor=2)
            setup_isolation(ctx)
            ctx.add_init_script(build_init_script())
            page = ctx.new_page()

            page.goto(f"{base_url}/app.html", wait_until="domcontentloaded", timeout=30000)
            inject_indexeddb(page, build_mock_db())
            page.reload(wait_until="domcontentloaded", timeout=30000)
            try:
                page.wait_for_load_state("networkidle", timeout=8000)
            except Exception:
                pass
            page.wait_for_timeout(450)

            # 1. Dashboard: Efectividad por Sesión/Horario + Curva (#section-dashboard)
            page.evaluate(f"async () => {{ if (window.Chart) Chart.defaults.animation = false; await setMode('real'); enterGroup({ACCOUNT_ID}); switchTab('dashboard'); updateMetricsAndCharts(); }}")
            page.wait_for_timeout(550)
            pf_text = page.locator("#target-stat-pf").inner_text().strip()
            assert pf_text != "—" and pf_text != "", f"Expected populated Profit Factor, got '{pf_text}'"
            page.locator("#section-dashboard").screenshot(path=str(out_dir / "ba_dashboard_session.png"))
            print(f"  + Captured ba_dashboard_session.png (PF={pf_text})")

            # 2. Bitácora: Errores vs aciertos con notas y horarios (#section-journal)
            page.evaluate("() => { switchTab('journal'); }")
            page.wait_for_timeout(450)
            rows_count = page.locator("#journal-table-body tr").count()
            assert rows_count >= 6, f"Expected >= 6 journal rows, got {rows_count}"
            page.locator("#section-journal").screenshot(path=str(out_dir / "ba_journal_errors.png"))
            print(f"  + Captured ba_journal_errors.png ({rows_count} rows)")

            # 3. Metas/Reglas: Límite diario para saber cuándo parar (#account-goal-panel)
            page.evaluate("() => { switchTab('goals'); const sg = document.getElementById('section-goals'); if (sg) sg.classList.remove('hidden'); }")
            page.wait_for_timeout(450)
            goal_panel = page.locator("#account-goal-panel")
            goal_panel.wait_for(state="visible", timeout=5000)
            goal_panel.screenshot(path=str(out_dir / "ba_goals_limits.png"))
            print("  + Captured ba_goals_limits.png")

            ctx.close()
            browser.close()
    finally:
        server.shutdown()


if __name__ == "__main__":
    main()
