#!/usr/bin/env python3
"""Capture 3 @2x white-label screenshots from `app.html` for AsTrade New Year Reel.

Uses 1320x820 viewport @2x (desktop lg: layout without horizontal table overflow)
and user-scoped IndexedDB keys (`u:usr_astrade_pro:...`) matching v3.9.34+:
  1. ny_dashboard_discipline.png (#section-dashboard: KPIs + equity curve + targets + session stats)
  2. ny_journal_notes.png        (#section-journal: 10-trade journal from Dec impulse to Jan discipline)
  3. ny_goals_rules.png          (#account-goal-panel: +8.00% target reached, 25.0% consistency, 1.0% max daily loss)
"""

from __future__ import annotations

import argparse
import functools
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import re
import threading
from typing import List, Tuple

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUT_DIR = REPO_ROOT / "remotion" / "public" / "screenshots" / "new_year"

USER_ID = "usr_astrade_pro"
ACCOUNT_ID = 1734000000001

_B_L = r"(?<![a-zA-ZáéíóúüñÁÉÍÓÚÜÑ])"
_B_R = r"(?![a-zA-ZáéíóúüñÁÉÍÓÚÜÑ])"

BANNED_WHITE_LABEL_PATTERNS: List[Tuple[str, str]] = [
    ("FTMO", rf"{_B_L}ftmo{_B_R}"),
    ("FundedNext", r"funded\s*next"),
    ("MyForexFunds", r"my\s*forex\s*funds"),
    ("The Funded Trader", r"the\s*funded\s*trader"),
    ("Topstep", r"top\s*step"),
    ("Apex", rf"{_B_L}apex{_B_R}"),
    ("Funding Pips", r"funding\s*pips"),
    ("E8 Funding", r"e8\s*funding"),
    ("MFF", rf"{_B_L}mff{_B_R}"),
]

FORBIDDEN_NUMBER_PATTERNS: List[Tuple[str, str]] = [
    ("6.66", r"(?<!\d)6[.,]66(?!\d)"),
    ("13", r"(?<!\d)13(?!\d)"),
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
    handler = functools.partial(QuietHandler, directory=str(REPO_ROOT))
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    port = server.server_address[1]
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()
    return server, port


def assert_clean_dom_text(section_label: str, text: str) -> None:
    for label, pat in FORBIDDEN_NUMBER_PATTERNS:
        if re.search(pat, text):
            raise AssertionError(f"Forbidden number '{label}' detected in {section_label} innerText!")
    for firm, pat in BANNED_WHITE_LABEL_PATTERNS:
        if re.search(pat, text, flags=re.IGNORECASE):
            raise AssertionError(f"Banned prop-firm name '{firm}' detected in {section_label} innerText!")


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
            "name": "Evaluación 10K · Plan Año Nuevo",
            "balance": 10000,
            "balanceActual": None,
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
                    "celebratedPhase": 1,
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
                    "maxDailyLossPct": 3,
                },
            },
        }
    ]

    # 10 rule-compliant trades (no 6.66 or 13 anywhere):
    # - Dec 2026 (4 trades): -$200 net (-2.0%), worst day -1.0% (<= 3.0% max daily loss)
    #   Gross Profit = +0.5% (+$50), Gross Loss = 2.5% (-$250)
    # - Jan 2027 (6 trades in New York 09:30-10:15): 5 Full TP (+$200 each) + 1 BE ($0) = +$1,000 (+10.0%)
    # - Total Net = +$800 (+8.00%), PF = 10.5 / 2.5 = 4.20, Best day = +$200 -> 25.0% consistency <= 30%
    trades_spec = [
        ("2026-12-08", "14:15", "GBPUSD", "Londres", "Market Sell", 20, 20, 1.0, 1.0, "SL", 0.50, "Año viejo · sin plan claro", "Impulso en Londres -$100"),
        ("2026-12-09", "15:10", "EURUSD", "Londres", "Market Buy", 15, 15, 1.0, 0.5, "Full TP", 0.35, "Entrada rápida por euforia", "+$50 sin bitácora"),
        ("2026-12-09", "15:45", "XAUUSD", "Londres", "Market Sell", 20, 20, 1.0, 1.0, "SL", 0.50, "Sobreoperando el mismo día", "Devolví ganancia -$100"),
        ("2026-12-10", "16:05", "GBPUSD", "Londres", "Market Buy", 15, 15, 1.0, 0.5, "SL", 0.35, "Sin respetar horario", "Otro cierre negativo -$50"),
        ("2027-01-04", "09:30", "XAUUSD", "New York", "Market Buy", 20, 40, 2.0, 1.0, "Full TP", 0.50, "Año Nuevo · plan NY 09:30", "Disciplina diaria +$200"),
        ("2027-01-05", "09:45", "EURUSD", "New York", "Market Buy", 20, 40, 2.0, 1.0, "Full TP", 0.50, "Riesgo fijo 1.0% · con plan", "Meta diaria cumplida +$200"),
        ("2027-01-06", "10:00", "XAUUSD", "New York", "Market Sell", 20, 40, 2.0, 1.0, "BE", 0.50, "Protección en Break Even", "Cero impulso · capital intacto"),
        ("2027-01-07", "09:30", "XAUUSD", "New York", "Market Buy", 20, 40, 2.0, 1.0, "Full TP", 0.50, "Bitácora al día · NY limpio", "Consistencia +$200"),
        ("2027-01-08", "09:45", "EURUSD", "New York", "Market Buy", 20, 40, 2.0, 1.0, "Full TP", 0.50, "Solo sesión ganadora NY", "Parar tras objetivo +$200"),
        ("2027-01-11", "10:15", "XAUUSD", "New York", "Market Buy", 20, 40, 2.0, 1.0, "Full TP", 0.50, "Meta 8% alcanzada con orden", "Ciclo roto +$200"),
    ]

    real_trades = [
        {
            "id": 1734010000001 + i,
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
        from playwright.sync_api import sync_playwright

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True, args=["--no-sandbox", "--disable-dev-shm-usage"])
            ctx = browser.new_context(viewport={"width": 1320, "height": 820}, device_scale_factor=2)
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

            # 1. Dashboard: KPIs + Curva real + Objetivos & Sesiones (#section-dashboard)
            page.evaluate(
                f"async () => {{ if (window.Chart) Chart.defaults.animation = false; await setMode('real'); enterGroup({ACCOUNT_ID}); switchTab('dashboard'); updateMetricsAndCharts(); }}"
            )
            page.wait_for_timeout(550)
            pf_text = page.locator("#target-stat-pf").inner_text().strip()
            assert pf_text != "—" and pf_text != "", f"Expected populated Profit Factor, got '{pf_text}'"
            dash_text = page.locator("#section-dashboard").inner_text()
            assert_clean_dom_text("#section-dashboard", dash_text)
            page.locator("#section-dashboard").screenshot(path=str(out_dir / "ny_dashboard_discipline.png"))
            print(f"  + Captured ny_dashboard_discipline.png (PF={pf_text})")

            # 2. Bitácora: 10 trades sin desbordamiento horizontal (#section-journal)
            page.evaluate("() => { switchTab('journal'); }")
            page.wait_for_timeout(450)
            rows_count = page.locator("#journal-table-body tr").count()
            assert rows_count >= 8, f"Expected >= 8 journal rows, got {rows_count}"
            overflow = page.evaluate(
                """() => {
                    const sec = document.getElementById('section-journal');
                    const wrap = sec ? sec.querySelector('.overflow-x-auto') : null;
                    return {
                        secScroll: sec ? sec.scrollWidth : 0,
                        secClient: sec ? sec.clientWidth : 0,
                        wrapScroll: wrap ? wrap.scrollWidth : 0,
                        wrapClient: wrap ? wrap.clientWidth : 0,
                    };
                }"""
            )
            assert overflow["secScroll"] <= overflow["secClient"], f"#section-journal horizontal overflow: {overflow}"
            assert overflow["wrapScroll"] <= overflow["wrapClient"], f"#section-journal table horizontal overflow: {overflow}"
            journal_text = page.locator("#section-journal").inner_text()
            assert_clean_dom_text("#section-journal", journal_text)
            page.locator("#section-journal").screenshot(path=str(out_dir / "ny_journal_notes.png"))
            print(f"  + Captured ny_journal_notes.png ({rows_count} rows, scrollWidth={overflow['wrapScroll']}<={overflow['wrapClient']})")

            # 3. Metas & Reglas (#account-goal-panel)
            page.evaluate(
                "() => { switchTab('goals'); const sg = document.getElementById('section-goals'); if (sg) sg.classList.remove('hidden'); }"
            )
            page.wait_for_timeout(450)
            goal_panel = page.locator("#account-goal-panel")
            goal_panel.wait_for(state="visible", timeout=5000)
            goals_text = goal_panel.inner_text()
            assert_clean_dom_text("#account-goal-panel", goals_text)
            goal_panel.screenshot(path=str(out_dir / "ny_goals_rules.png"))
            print("  + Captured ny_goals_rules.png")

            ctx.close()
            browser.close()
    finally:
        server.shutdown()


if __name__ == "__main__":
    main()
