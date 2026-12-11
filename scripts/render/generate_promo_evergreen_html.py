"""
Generador del Template HTML/CSS/JS Motion Graphics para AsTrade Promo Evergreen
Recrea fielmente el estilo visual y animaciones de la referencia de YouTube Shorts (hnh6Vc-R570):
- Fondo técnico con cuadrícula milimetrada matemática (36x36px).
- Tipografía Plus Jakarta Sans / Inter en tercio superior con karaoke sincronizado y badges flotantes.
- Elementos 2.5D vectoriales: Caja fuerte con fajos de billetes, tarjetas con chip dorado,
  matriz 10x10 de estadísticas, calculadora esquemática con grupos de setups, curva de drawdown y CTA interactivo.
- Compatible con scrub determinístico Playwright (window.seekTime(seconds)) y vista previa interactiva.
"""

import os
import json

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
MANIFEST_PATH = os.path.join(BASE_DIR, "scratch", "promo_evergreen", "audio", "manifest_promo_evergreen.json")
OUTPUT_HTML = os.path.join(BASE_DIR, "content", "templates", "promo_evergreen_style.html")

os.makedirs(os.path.dirname(OUTPUT_HTML), exist_ok=True)

with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
    manifest = json.load(f)

manifest_json_str = json.dumps(manifest, ensure_ascii=False)

html_content = f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=1080, height=1920, initial-scale=1.0">
  <title>AsTrade — Promo Evergreen (Estilo de Referencia 71s)</title>
  
  <!-- Tailwind CSS CDN -->
  <script src="https://cdn.tailwindcss.com"></script>
  
  <!-- GSAP Animation Library -->
  <script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.2/gsap.min.js"></script>
  
  <!-- FontAwesome Icons -->
  <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
  
  <!-- Google Fonts: Plus Jakarta Sans, Inter, JetBrains Mono -->
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;600;700;800;900&family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@600;700;800&display=swap" rel="stylesheet">

  <style>
    * {{
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }}
    
    body {{
      width: 1080px;
      height: 1920px;
      background-color: #f8fafc;
      background-image: 
        linear-gradient(to right, rgba(0, 0, 0, 0.045) 1.5px, transparent 1.5px),
        linear-gradient(to bottom, rgba(0, 0, 0, 0.045) 1.5px, transparent 1.5px);
      background-size: 36px 36px;
      color: #0f172a;
      font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
      overflow: hidden;
      user-select: none;
      -webkit-font-smoothing: antialiased;
      position: relative;
    }}

    /* Subtítulos Karaoke Dinámicos */
    .karaoke-container {{
      position: absolute;
      top: 130px;
      left: 70px;
      right: 70px;
      min-height: 250px;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      text-align: center;
      z-index: 50;
    }}

    .karaoke-text {{
      font-size: 58px;
      font-weight: 800;
      line-height: 1.35;
      letter-spacing: -0.02em;
      color: #94a3b8;
      display: flex;
      flex-wrap: wrap;
      justify-content: center;
      align-items: center;
      gap: 16px 22px;
    }}

    .word-wrapper {{
      display: inline-flex;
      align-items: center;
      margin: 0 10px;
    }}

    .word-span {{
      display: inline-block;
      transition: color 0.1s ease, transform 0.1s ease;
      color: #94a3b8;
    }}

    .word-spoken {{
      color: #0f172a;
      font-weight: 900;
    }}

    .word-active {{
      color: #000000;
      font-weight: 900;
      transform: scale(1.08);
      text-shadow: 0 4px 16px rgba(0, 0, 0, 0.10);
    }}

    /* Badges flotantes en palabras clave */
    .pill-badge {{
      display: inline-flex;
      align-items: center;
      justify-content: center;
      padding: 4px 22px;
      border-radius: 9999px;
      font-weight: 900;
      color: #ffffff !important;
      box-shadow: 0 8px 20px rgba(0, 0, 0, 0.12);
      transform: translateY(-2px);
    }}

    .pill-blue {{ background-color: #2563eb; }}
    .pill-green {{ background-color: #00a86b; }}
    .pill-orange {{ background-color: #f59e0b; }}
    .pill-red {{ background-color: #ef4444; }}

    /* Escenario Central */
    .stage-container {{
      position: absolute;
      top: 450px;
      left: 0;
      width: 1080px;
      height: 1300px;
      display: flex;
      align-items: center;
      justify-content: center;
      z-index: 20;
    }}

    .scene-view {{
      position: absolute;
      width: 100%;
      height: 100%;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      transition: opacity 0.25s ease, transform 0.25s ease;
    }}

    /* Tarjetas de Trading Estilizadas (Estilo Referencia) */
    .trading-card {{
      width: 440px;
      height: 270px;
      border-radius: 28px;
      background: linear-gradient(145deg, #1e2430 0%, #11151c 100%);
      border: 3.5px solid #3b82f6;
      box-shadow: 0 25px 60px -10px rgba(0, 0, 0, 0.25), 0 0 35px rgba(59, 130, 246, 0.20);
      position: relative;
      padding: 30px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      color: #ffffff;
    }}

    .card-chip {{
      width: 54px;
      height: 40px;
      border-radius: 10px;
      background: linear-gradient(135deg, #fbbf24 0%, #d97706 100%);
      box-shadow: inset 0 2px 4px rgba(255, 255, 255, 0.4), 0 4px 10px rgba(0, 0, 0, 0.3);
      position: relative;
    }}
    .card-chip::after {{
      content: '';
      position: absolute;
      top: 13px;
      left: 0;
      right: 0;
      height: 14px;
      border-top: 1.5px solid rgba(0,0,0,0.25);
      border-bottom: 1.5px solid rgba(0,0,0,0.25);
    }}

    /* Bóveda / Caja Fuerte Estilo Referencia */
    .safe-vault {{
      width: 580px;
      height: 600px;
      border-radius: 44px;
      background: linear-gradient(180deg, #2b3342 0%, #191f2b 100%);
      border: 6px solid #475569;
      box-shadow: 0 40px 90px rgba(0, 0, 0, 0.35);
      position: relative;
      padding: 30px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
    }}

    .safe-shelf {{
      width: 100%;
      height: 120px;
      background: #e2e8f0;
      border-radius: 16px;
      display: flex;
      align-items: center;
      justify-content: space-around;
      padding: 10px 16px;
      box-shadow: inset 0 4px 10px rgba(0, 0, 0, 0.15);
      border-bottom: 4px solid #cbd5e1;
    }}

    .money-stack {{
      width: 80px;
      height: 95px;
      background: repeating-linear-gradient(
        0deg,
        #00a86b,
        #00a86b 8px,
        #ffffff 8px,
        #ffffff 11px
      );
      border-radius: 8px;
      border: 2px solid #008756;
      box-shadow: 0 6px 14px rgba(0, 0, 0, 0.18);
    }}

    /* Matriz 10x10 (100 Celdas Estilo Referencia) */
    .matrix-grid {{
      display: grid;
      grid-template-columns: repeat(10, 1fr);
      gap: 12px;
      width: 620px;
      height: 620px;
      margin: 0 auto;
    }}

    .matrix-cell {{
      width: 50px;
      height: 50px;
      border-radius: 12px;
      background-color: #cbd5e1;
      transition: background-color 0.2s ease, transform 0.2s ease;
    }}

    .matrix-cell.active-green {{
      background-color: #00a86b;
      box-shadow: 0 4px 14px rgba(0, 168, 107, 0.45);
      transform: scale(1.05);
    }}

    /* Controles de reproducción interactiva */
    .playback-hud {{
      position: absolute;
      bottom: 40px;
      left: 50%;
      transform: translateX(-50%);
      background: rgba(15, 23, 42, 0.85);
      backdrop-filter: blur(12px);
      border: 1.5px solid rgba(255, 255, 255, 0.15);
      border-radius: 9999px;
      padding: 12px 32px;
      display: flex;
      align-items: center;
      gap: 20px;
      color: #ffffff;
      z-index: 100;
      box-shadow: 0 20px 40px rgba(0, 0, 0, 0.25);
    }}
  </style>
</head>
<body>

  <!-- Audio elements -->
  <audio id="audio-voice" preload="auto"></audio>
  <audio id="audio-music" loop preload="auto"></audio>

  <!-- Subtítulos Dinámicos de Estilo Referencia -->
  <div class="karaoke-container">
    <div id="karaoke-text" class="karaoke-text">
      <!-- Inyectado dinámicamente palabra por palabra -->
    </div>
  </div>

  <!-- Escenario Central (Stage) -->
  <div class="stage-container">

    <!-- ========================================== -->
    <!-- ESCENA 1: EL HOOK (0s a ~13s) -->
    <!-- ========================================== -->
    <div id="scene-1" class="scene-view">
      <!-- Badge de Prop Firm -->
      <div class="mb-6">
        <span class="pill-badge pill-orange text-2xl py-2 px-8 uppercase tracking-wider">PROP FIRM</span>
      </div>

      <!-- Bóveda Segura de Referencia -->
      <div class="safe-vault">
        <div class="safe-shelf">
          <div class="money-stack"></div>
          <div class="money-stack"></div>
          <div class="money-stack"></div>
          <div class="money-stack"></div>
          <div class="money-stack"></div>
        </div>
        <div class="safe-shelf">
          <div class="money-stack"></div>
          <div class="money-stack"></div>
          <div class="money-stack"></div>
          <div class="money-stack"></div>
          <div class="money-stack"></div>
        </div>
        <div class="safe-shelf">
          <div class="money-stack"></div>
          <div class="money-stack"></div>
          <div class="money-stack"></div>
          <div class="money-stack"></div>
          <div class="money-stack"></div>
        </div>
      </div>

      <!-- Tarjeta Flotante Inclinada con Chip -->
      <div id="card-burned" class="absolute -bottom-8 right-16 transform rotate-6 trading-card" style="border-color: #ef4444; box-shadow: 0 25px 60px rgba(239, 68, 68, 0.35);">
        <div class="flex justify-between items-center">
          <div class="card-chip"></div>
          <span class="pill-badge pill-red text-xl py-1 px-4">QUEMADA</span>
        </div>
        <div class="my-auto">
          <div class="text-4xl font-extrabold tracking-tight">50K EVAL</div>
          <div class="text-sm font-semibold text-gray-400 mt-1 uppercase tracking-widest">ERROR DE CÁLCULO</div>
        </div>
        <div class="flex justify-between items-center text-xs text-gray-400 font-mono">
          <span>ASTRADE RISK LAB</span>
          <span class="text-red-400 font-bold">-2,500 $</span>
        </div>
      </div>

      <!-- Contador Digital 00:03 -->
      <div class="mt-12 bg-white/90 backdrop-blur border-2 border-red-200 rounded-3xl py-4 px-12 shadow-xl flex items-center gap-6">
        <div class="w-5 h-5 rounded-full bg-red-500 animate-ping"></div>
        <div class="text-3xl font-extrabold text-red-600 font-mono tracking-wider">TIEMPO: <span id="countdown-timer">00:03</span>s</div>
      </div>
    </div>

    <!-- ========================================== -->
    <!-- ESCENA 2: EL DUELO A vs B (13s a ~27s) -->
    <!-- ========================================== -->
    <div id="scene-2" class="scene-view hidden">
      <!-- Comparativa de dos traders -->
      <div class="text-center mb-8">
        <span class="pill-badge pill-blue text-2xl py-2 px-8 uppercase tracking-widest">MISMA ENTRADA</span>
      </div>

      <div class="flex gap-10 items-center justify-center">
        <!-- Trader A: Manual / A ojo -->
        <div class="w-[440px] bg-white rounded-3xl border-4 border-amber-500 p-8 shadow-2xl flex flex-col items-center text-center">
          <span class="pill-badge pill-orange text-lg py-1 px-5 mb-4">TRADER A</span>
          <div class="w-24 h-24 rounded-2xl bg-amber-50 flex items-center justify-center text-amber-500 text-5xl mb-4">
            <i class="fa-solid fa-calculator"></i>
          </div>
          <h3 class="text-3xl font-extrabold text-gray-900 mb-2">Cálculo Manual</h3>
          <p class="text-lg text-gray-500 mb-6 font-medium">Calculadora web o a ojo</p>

          <div class="w-full bg-red-50 border border-red-200 rounded-2xl p-4 mb-4">
            <div class="text-xs uppercase font-bold text-red-600 tracking-wider">Tiempo Perdido</div>
            <div class="text-3xl font-black text-red-600 font-mono">45 Segundos</div>
          </div>

          <div class="w-full bg-gray-50 rounded-2xl p-4 border border-gray-200">
            <div class="text-xs text-gray-500 uppercase font-bold">Lotaje Estimado</div>
            <div class="text-2xl font-black text-gray-800 line-through">2.50 Lotes</div>
            <div class="text-xs font-bold text-red-600 mt-1">SOBREAPALANCADO ⚠️</div>
          </div>
        </div>

        <!-- Trader B: Con AsTrade -->
        <div class="w-[440px] bg-slate-900 rounded-3xl border-4 border-emerald-500 p-8 shadow-2xl flex flex-col items-center text-center text-white">
          <span class="pill-badge pill-green text-lg py-1 px-5 mb-4">TRADER B</span>
          <div class="w-24 h-24 rounded-2xl bg-emerald-500/10 border border-emerald-500/30 flex items-center justify-center text-emerald-400 text-5xl mb-4">
            <i class="fa-solid fa-bolt"></i>
          </div>
          <h3 class="text-3xl font-extrabold text-white mb-2">Con AsTrade</h3>
          <p class="text-lg text-emerald-300 mb-6 font-medium">Setups en Grupo</p>

          <div class="w-full bg-emerald-950/60 border border-emerald-500/40 rounded-2xl p-4 mb-4">
            <div class="text-xs uppercase font-bold text-emerald-400 tracking-wider">Tiempo de Cálculo</div>
            <div class="text-3xl font-black text-emerald-300 font-mono">0.8 Segundos</div>
          </div>

          <div class="w-full bg-slate-800 rounded-2xl p-4 border border-slate-700">
            <div class="text-xs text-gray-400 uppercase font-bold">Lotaje Milimétrico</div>
            <div class="text-3xl font-black text-emerald-400">1.15 Lotes</div>
            <div class="text-xs font-bold text-emerald-300 mt-1">1.0% RIESGO EXACTO ✅</div>
          </div>
        </div>
      </div>
    </div>

    <!-- ========================================== -->
    <!-- ESCENA 3: CALCULADORA CON SETUPS EN GRUPO (27s a ~42s) -->
    <!-- ========================================== -->
    <div id="scene-3" class="scene-view hidden">
      <div class="w-[880px] bg-slate-950 rounded-3xl border-4 border-emerald-500 p-10 shadow-2xl text-white">
        <!-- Header de la calculadora -->
        <div class="flex justify-between items-center pb-6 border-b border-slate-800">
          <div class="flex items-center gap-4">
            <div class="w-12 h-12 rounded-xl bg-emerald-500 flex items-center justify-center text-black text-2xl font-black">A</div>
            <div>
              <h2 class="text-3xl font-extrabold tracking-tight">AsTrade Calculator</h2>
              <p class="text-sm text-emerald-400 font-semibold">Cálculo Institucional de Lotaje</p>
            </div>
          </div>
          <span class="pill-badge pill-green text-xl py-2 px-6">2 SEGUNDOS</span>
        </div>

        <!-- Selector de Grupos de Setups -->
        <div class="mt-8">
          <div class="text-sm font-bold uppercase tracking-wider text-gray-400 mb-3">Grupos de Activos y Setups</div>
          <div class="flex gap-4">
            <div class="flex-1 py-4 px-6 rounded-2xl bg-emerald-500/20 border-2 border-emerald-500 text-center font-extrabold text-xl text-emerald-300 shadow-lg">
              <i class="fa-solid fa-chart-line mr-2"></i> FOREX MAJORS
            </div>
            <div class="flex-1 py-4 px-6 rounded-2xl bg-slate-900 border border-slate-800 text-center font-bold text-xl text-gray-400">
              <i class="fa-solid fa-bolt mr-2"></i> ÍNDICES NY
            </div>
            <div class="flex-1 py-4 px-6 rounded-2xl bg-slate-900 border border-slate-800 text-center font-bold text-xl text-gray-400">
              <i class="fa-brands fa-bitcoin mr-2"></i> CRYPTO PRO
            </div>
          </div>
        </div>

        <!-- Parámetros dinámicos -->
        <div class="grid grid-cols-3 gap-6 mt-8">
          <div class="bg-slate-900 rounded-2xl p-5 border border-slate-800">
            <div class="text-xs uppercase font-bold text-gray-400 mb-1">Balance de Cuenta</div>
            <div class="text-3xl font-black text-white font-mono">$100,000</div>
          </div>
          <div class="bg-slate-900 rounded-2xl p-5 border border-slate-800">
            <div class="text-xs uppercase font-bold text-gray-400 mb-1">Riesgo por Trade</div>
            <div class="text-3xl font-black text-blue-400 font-mono">1.0% ($1,000)</div>
          </div>
          <div class="bg-slate-900 rounded-2xl p-5 border border-slate-800">
            <div class="text-xs uppercase font-bold text-gray-400 mb-1">Stop Loss en Pips</div>
            <div class="text-3xl font-black text-amber-400 font-mono">15.0 Pips</div>
          </div>
        </div>

        <!-- Resultado Instantáneo -->
        <div class="mt-8 bg-gradient-to-r from-emerald-950 to-slate-900 border-2 border-emerald-500 rounded-3xl p-8 flex items-center justify-between">
          <div>
            <div class="text-sm font-bold uppercase tracking-widest text-emerald-400">Lotaje Milimétrico Calculado</div>
            <div class="text-6xl font-black text-emerald-300 font-mono mt-1">1.33 LOTES</div>
          </div>
          <div class="text-right">
            <span class="pill-badge pill-green text-2xl py-3 px-8">RIESGO BLINDADO</span>
            <div class="text-xs text-gray-400 font-mono mt-2">Pérdida Máxima: -$1,000.00 USD</div>
          </div>
        </div>
      </div>
    </div>

    <!-- ========================================== -->
    <!-- ESCENA 4: BITÁCORA MULTICUENTA Y DRAWDOWN (42s a ~58s) -->
    <!-- ========================================== -->
    <div id="scene-4" class="scene-view hidden">
      <!-- Cuentas separadas: Capital Real vs Fondeo -->
      <div class="flex gap-8 mb-8">
        <div class="w-[420px] bg-white rounded-3xl border-4 border-blue-600 p-6 shadow-xl">
          <div class="flex justify-between items-center mb-3">
            <span class="pill-badge pill-blue text-sm py-1 px-4">CAPITAL PROPIO</span>
            <span class="text-xs font-mono font-bold text-blue-600">CUENTA REAL</span>
          </div>
          <div class="text-3xl font-black text-gray-900 font-mono">$12,450.00</div>
          <div class="text-sm font-bold text-emerald-600 mt-1">+14.2% Ganancia Neta</div>
        </div>

        <div class="w-[420px] bg-slate-900 rounded-3xl border-4 border-purple-500 p-6 shadow-xl text-white">
          <div class="flex justify-between items-center mb-3">
            <span class="pill-badge pill-orange text-sm py-1 px-4">100K FONDEO</span>
            <span class="text-xs font-mono font-bold text-purple-400">EVALUACIÓN</span>
          </div>
          <div class="text-3xl font-black text-white font-mono">$106,850.00</div>
          <div class="text-sm font-bold text-purple-300 mt-1">Objetivo: $108,000 | 85.6%</div>
        </div>
      </div>

      <!-- Matriz 10x10 de 100 Cuadros de Rendimiento (Estilo Referencia) -->
      <div class="bg-white rounded-3xl border-2 border-slate-200 p-6 shadow-xl flex flex-col items-center">
        <div class="matrix-grid" id="matrix-grid">
          <!-- 100 celdas generadas dinámicamente -->
        </div>
        <div class="mt-6 flex items-center justify-between w-full px-6">
          <div class="text-2xl font-black text-emerald-600">
            <span id="matrix-counter">84</span> de 100 Trades en Regla
          </div>
          <span class="pill-badge pill-blue text-lg py-1 px-6">DRAWDOWN SEGURO</span>
        </div>
      </div>
    </div>

    <!-- ========================================== -->
    <!-- ESCENA 5: FILOSOFÍA Y CTA EVERGREEN (58s a 75s) -->
    <!-- ========================================== -->
    <div id="scene-5" class="scene-view hidden">
      <!-- Badge de Filosofía -->
      <div class="mb-8">
        <span class="pill-badge pill-green text-3xl py-3 px-10 uppercase tracking-widest">MATEMÁTICA > EMOCIÓN</span>
      </div>

      <!-- Tarjeta Principal de AsTrade -->
      <div class="w-[860px] bg-white rounded-3xl border-4 border-slate-900 p-12 shadow-2xl flex flex-col items-center text-center">
        <div class="w-32 h-32 rounded-3xl bg-slate-900 flex items-center justify-center text-emerald-400 text-6xl font-black mb-6 shadow-xl">
          A
        </div>
        <h1 class="text-5xl font-black text-slate-900 tracking-tight">AsTrade Hub</h1>
        <p class="text-2xl font-semibold text-slate-500 mt-2">La Plataforma Definitiva para Traders Profesionales</p>

        <!-- Botón Interactivo con Cursor de Ratón -->
        <div class="relative mt-10">
          <button class="bg-emerald-500 hover:bg-emerald-600 text-white font-black text-3xl py-6 px-16 rounded-full shadow-2xl tracking-wide uppercase">
            Empieza Tu Prueba Gratuita
          </button>
          <!-- Puntero de ratón flotante -->
          <div class="absolute -bottom-6 -right-6 text-slate-900 text-5xl filter drop-shadow-lg transform -rotate-12 animate-bounce">
            <i class="fa-solid fa-arrow-pointer"></i>
          </div>
        </div>

        <!-- Enlace Web Limpio -->
        <div class="mt-12 pt-8 border-t-2 border-slate-100 w-full flex items-center justify-center gap-4">
          <i class="fa-solid fa-globe text-3xl text-emerald-500"></i>
          <span class="text-4xl font-extrabold text-slate-900 font-mono tracking-tight">astradehub.com</span>
        </div>
      </div>
    </div>

  </div>

  <!-- HUD de Control Interactivo -->
  <div class="playback-hud">
    <button id="btn-play" onclick="window.togglePlayback()" class="text-2xl hover:text-emerald-400 transition">
      <i id="btn-play-icon" class="fa-solid fa-play"></i>
    </button>
    <span id="timer-display" class="font-mono text-xl font-bold">00:00 / 01:15</span>
    <button onclick="window.switchLanguage('es')" class="px-3 py-1 bg-slate-800 rounded-lg text-sm font-bold text-white hover:bg-slate-700">ES</button>
    <button onclick="window.switchLanguage('en')" class="px-3 py-1 bg-slate-800 rounded-lg text-sm font-bold text-white hover:bg-slate-700">EN</button>
  </div>

  <script>
    // Inyección del manifest bilingüe
    const MANIFEST = {manifest_json_str};

    // Parámetros de URL
    const urlParams = new URLSearchParams(window.location.search);
    let currentLang = urlParams.get('lang') || 'es';
    let langData = MANIFEST[currentLang === 'en' ? 'english' : 'spanish'];
    let duration = langData.total_duration;

    const elVoice = document.getElementById('audio-voice');
    const elMusic = document.getElementById('audio-music');
    const elKaraoke = document.getElementById('karaoke-text');
    const elTimer = document.getElementById('timer-display');
    const elBtnPlayIcon = document.getElementById('btn-play-icon');
    const elCountdown = document.getElementById('countdown-timer');
    const elMatrix = document.getElementById('matrix-grid');

    let isPlaying = false;
    let currentActiveIndex = -1;

    // Inicializar audio paths
    elVoice.src = '../../scratch/promo_evergreen/audio/' + langData.master_audio;
    elMusic.src = '../../scratch/audio/ambient_tech_loop.mp3';

    // Generar las 100 celdas de la matriz 10x10
    if (elMatrix) {{
      elMatrix.innerHTML = '';
      for (let i = 0; i < 100; i++) {{
        const cell = document.createElement('div');
        cell.className = 'matrix-cell';
        cell.id = `cell-${{i}}`;
        elMatrix.appendChild(cell);
      }}
    }}

    // Cambiar idioma dinámicamente
    window.switchLanguage = function(lang) {{
      currentLang = lang;
      langData = MANIFEST[currentLang === 'en' ? 'english' : 'spanish'];
      duration = langData.total_duration;
      elVoice.src = '../../scratch/promo_evergreen/audio/' + langData.master_audio;
      currentActiveIndex = -1;
      updateTick(0.0);
    }};

    // Sincronización palabra por palabra del Karaoke y Escenas
    function updateTick(currentTime) {{
      const t = Math.min(currentTime, duration);
      const min = Math.floor(t / 60).toString().padStart(2, '0');
      const sec = Math.floor(t % 60).toString().padStart(2, '0');
      elTimer.textContent = `${{min}}:${{sec}} / 01:${{Math.floor(duration % 60).toString().padStart(2, '0')}}`;

      // Encontrar la frase activa
      let activeItemIndex = 0;
      for (let i = 0; i < langData.items.length; i++) {{
        if (t >= langData.items[i].start) {{
          activeItemIndex = i;
        }}
      }}

      const item = langData.items[activeItemIndex];

      // Actualizar texto si cambió la frase activa
      if (activeItemIndex !== currentActiveIndex) {{
        currentActiveIndex = activeItemIndex;
        renderKaraokeSentence(item);
        switchScene(item.scene);
      }}

      // Actualizar estado de las palabras (karaoke)
      updateKaraokeWords(item, t);

      // Micro-animaciones según el tiempo de la escena
      handleSceneMicroAnimations(item.scene, t);
    }}

    function renderKaraokeSentence(item) {{
      elKaraoke.innerHTML = '';
      
      // Parsear badge_word a lista de palabras limpias exactas
      const targetBadgeWords = (item.badge_word || '')
        .toLowerCase()
        .split(/\s+/)
        .map(w => w.replace(/[^a-zA-Z0-9%]/g, ''))
        .filter(w => w.length > 0);

      item.words.forEach((wObj, idx) => {{
        const wrapper = document.createElement('div');
        wrapper.className = 'word-wrapper';

        const span = document.createElement('span');
        span.className = 'word-span';
        span.id = `word-${{idx}}`;

        const cleanCurrentWord = wObj.word.toLowerCase().replace(/[^a-zA-Z0-9%]/g, '');
        const isBadge = targetBadgeWords.includes(cleanCurrentWord);

        if (isBadge) {{
          span.classList.add('pill-badge', `pill-${{item.badge_color || 'blue'}}`);
        }}

        span.textContent = wObj.word;
        wrapper.appendChild(span);
        elKaraoke.appendChild(wrapper);
      }});
    }}

    function updateKaraokeWords(item, t) {{
      item.words.forEach((wObj, idx) => {{
        const span = document.getElementById(`word-${{idx}}`);
        if (!span) return;

        if (t >= wObj.end) {{
          span.classList.add('word-spoken');
          span.classList.remove('word-active');
        }} else if (t >= wObj.start && t < wObj.end) {{
          span.classList.add('word-active', 'word-spoken');
        }} else {{
          span.classList.remove('word-active', 'word-spoken');
        }}
      }});
    }}

    function switchScene(sceneNum) {{
      for (let s = 1; s <= 5; s++) {{
        const el = document.getElementById(`scene-${{s}}`);
        if (!el) continue;
        if (s === sceneNum) {{
          el.classList.remove('hidden');
          gsap.fromTo(el, {{ opacity: 0, scale: 0.96 }}, {{ opacity: 1, scale: 1, duration: 0.22, ease: 'power2.out' }});
        }} else {{
          el.classList.add('hidden');
        }}
      }}
    }}

    function handleSceneMicroAnimations(sceneNum, t) {{
      if (sceneNum === 1) {{
        // Cuenta regresiva 3, 2, 1
        const remaining = Math.max(0, 3 - Math.floor(t % 4));
        if (elCountdown) {{
          elCountdown.textContent = `00:0${{remaining}}`;
        }}
      }} else if (sceneNum === 4) {{
        // Iluminar progresivamente hasta 84 celdas en la matriz
        const progress = Math.min(1.0, Math.max(0.0, (t - 42) / 8));
        const activeCells = Math.floor(progress * 84);
        for (let i = 0; i < 100; i++) {{
          const cell = document.getElementById(`cell-${{i}}`);
          if (cell) {{
            if (i < activeCells) {{
              cell.classList.add('active-green');
            }} else {{
              cell.classList.remove('active-green');
            }}
          }}
        }}
      }}
    }}

    window.togglePlayback = function() {{
      if (isPlaying) {{
        elVoice.pause();
        elMusic.pause();
        isPlaying = false;
        elBtnPlayIcon.className = "fa-solid fa-play";
      }} else {{
        elMusic.volume = 0.16;
        elVoice.volume = 1.0;
        elVoice.play().catch(e => console.log(e));
        elMusic.play().catch(e => console.log(e));
        isPlaying = true;
        elBtnPlayIcon.className = "fa-solid fa-pause";

        function step() {{
          if (!isPlaying) return;
          updateTick(elVoice.currentTime);
          if (elVoice.currentTime >= duration || elVoice.ended) {{
            isPlaying = false;
            elBtnPlayIcon.className = "fa-solid fa-play";
            return;
          }}
          requestAnimationFrame(step);
        }}
        requestAnimationFrame(step);
      }}
    }};

    // Hook público para grabación determinística fotograma por fotograma en Playwright
    window.seekTime = function(targetSeconds) {{
      updateTick(targetSeconds);
    }};

    // Render inicial
    updateTick(0.0);
  </script>
</body>
</html>
"""

with open(OUTPUT_HTML, "w", encoding="utf-8") as f:
    f.write(html_content)

print(f"✅ Template HTML Motion Graphics actualizado en: {OUTPUT_HTML}")
