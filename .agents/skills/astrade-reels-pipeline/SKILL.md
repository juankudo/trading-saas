---
name: astrade-reels-pipeline
description: Estándar de producción y continuidad de la serie de Reels/Shorts promocionales 2.5D de AsTrade (astradehub.com) en Remotion + Edge TTS + capturas reales @2x + renderizado 100% en Google Colab CLI (GPU T4). Usar siempre al crear nuevos videos promocionales de la serie o extender el pipeline.
---

# 🎬 AsTrade Reels & Shorts Pipeline (Serie Promocional 2.5D)

Esta skill preserva el hilo conductor, la estética, las reglas de audio/pronunciación y la arquitectura de renderizado en la nube para toda la serie de videos verticales de **AsTrade** (`https://astradehub.com`).

---

## 1. Inventario de Videos Ya Producidos (No Repetir Historias)

1. **`AsTrade_Short_MarketVsTrader_ES/EN.mp4`** (`content/templates/short_market_vs_trader.html`): Short viral estilo ring de boxeo *"Market VS Trader"* cubriendo los 4 pilares generales.
2. **`AsTradeCalcReel` → `AsTrade_IG_CalcReel_1080x1920.mp4`** (`55.96s`): Problema de calcular lotaje lento en webs externas con múltiples cuentas de distintos balances y error rojo en Stop Loss → solución con setups/presets de `calculadora/`.
3. **`AsTradeJournalReel` → `AsTrade_IG_JournalReel_1080x1920.mp4`** (`65.05s`): Trader operando a ciegas en Excel/papel/OneNote → descubre en Bitácora Pro que perdía en Sesión de Londres → multiplataforma (PC+móvil) y agrupación multi-cuenta.
4. **`AsTradeStagnantReel` → `AsTrade_IG_StagnantReel_1080x1920.mp4`** (`65.05s`): Trader estancado *"Preso de las Evaluaciones"* (`+4.2% → Reset → 0%`) → control de drawdown/consistencia en vivo + Backtesting Pro + Profit Split `80/20`.
5. **`AsTradePainReel` → `AsTrade_IG_PainReel_1080x1920.mp4`** (`42.05s`, **sin Intro**): Hook directo en `0s` (*"El del dolor"*): FOMO/miedo (`+$5` vs `-$40`) → diagnóstico (`Mismo horario`, `Por venganza`, `Sin plan`) → `2 trades/día con plan` + Bitácora, Calendario y Curva en U en `app.html` + Outro compacto `Link en bio`.
6. **`AsTradeBeforeAfterReel` → `AsTrade_IG_BeforeAfterReel_1080x1920.mp4`** (`36.05s`, **sin Intro**): *"El de antes / después"* con personaje trader animado (`AnimatedTraderCharacter`): intuición sin registro → datos claros (`Horario ganador`, `Error detectado`, `Cuándo parar` + *"No cambió el mercado. Cambié yo."*) + Dashboard, Bitácora y Metas/Reglas en `app.html` + Outro compacto `Link en bio`.
7. **`AsTradeRealityReel` → `AsTrade_IG_RealityReel_1080x1920.mp4`** (`36.05s`, **sin Intro**, **XL Mobile-First**): *"No te falta estrategia. Te falta verte."* con subtítulos `46px` en zona segura `9:16` + `4:5`, tarjetas XL de 2 columnas, `AnimatedTraderCharacter`, capturas `@2x` y pack SEO/hashtags IG.
8. **`AsTradeBlackFridayLastHoursReel` → `AsTrade_IG_BlackFridayLastHours_1080x1920.mp4`** (`31.49s`, **sin Intro**, **XL Mobile-First**): Urgencia últimas horas Black Friday cierre **hoy 23:59 hora España (CET)**, `20% OFF` en todos los planes + `7 días gratis ($0 hoy)`, capturas `@2x` de `#precios` y `app.html` + pack SEO/hashtags IG.
9. **`AsTradeNewYearReel` → `AsTrade_IG_NewYearReel_1080x1920.mp4`** (`54.48s`, `1634 frames` @ `30 fps`, **sin Intro**, **XL Mobile-First**): Contraste emocional Año Viejo indisciplinado y ciclo repetido sin bitácora (`Enero · Euforia` / `-$340 / Ciclo`) vs. Año Nuevo con disciplina diaria en bitácora para cumplir metas y romper el ciclo (`+14.8%`), con `AnimatedTraderCharacter` (`before`/`after`), `SubtitleOverlay` `46px` en zona segura `9:16` + `4:5` (`top: 1215`), tarjetas XL de 2 columnas, capturas `@2x` de `app.html` (Dashboard, Bitácora Pro y Metas/Reglas con `u:usr_astrade_pro:` + `astrade_legacy_unscoped_purged_v1`), `OutroPainCompact` con CTA directo de marca a `astradehub.com` (sin promociones ni descuentos) y pack SEO/hashtags IG.
10. **`AsTradeJanuaryWallReel` → `AsTrade_IG_JanuaryWall_1080x1920.mp4`** (`25.05s`, `750 frames` @ `30 fps`, **sin Intro**, **Plano-Secuencia 2.5D Cinematográfico**): *"El Muro de Enero"* (`METAS 2027`) con cámara continua (`cameraX/Y/Zoom`), parallax y *god-rays* Zero-Blur, `14` figuras grises chocando contra el muro, héroe articulado abriendo holograma `@2x` real de `app.html` (`u:usr_astrade_pro:`), `8` escalones luminosos isométricos apilados, caminata paso a paso cruzando el muro, cierre integrado en horizonte (`astradehub.com` sin descuentos), `11` SFX sincronizados y pack SEO/hashtags IG.
11. **`AsTradeLabyrinthReel` → `AsTrade_IG_Labyrinth_1080x1920.mp4`** (`37.99s`, `1140 frames` @ `30 fps`, **sin Intro**, **Estilo Ultra-Legible `DgmtAIBNBq7` + 2.5D**): *"El Laberinto del 'Este año sí'"* en formato 2 zonas móvil (tarjeta AsTrade superior `33px` con *live typewriter* e íconos SVG + laberinto 2.5D cenital inferior), `5` corredores con antorchas apagándose en bucle repetitivo con badges `[ ? ]`, héroe registrando `3` paredes en AsTrade para iluminar el mapa en `3` oleadas hacia `SALIDA →`, `SubtitlePillOverlay` `54px` en 1 línea (`2–4` palabras) con píldora `#10b981` en palabra activa, cierre directo a `astradehub.com` (sin descuentos) y pack SEO/hashtags IG.
12. **`AsTradeMemoryVsDataReel` → `AsTrade_IG_MemoryVsData_3D_1080x1920.mp4`** (`19.14s`, `573 frames` @ `30 fps`, **sin Intro**, **Híbrido 3D Pixar + Remotion**): *"La Ilusión de la Memoria vs. Los Datos"* (`¿TU MEMORIA... O LOS DATOS?`), `5` *keyframes* 3D (`Qwen-Image-Edit 2509` en Colab `L4`) + `5` clips animados (`Wan 2.1 Fun Camera 1.3B`), locución española (`Chatterbox Multilingual` recortada vía `faster-whisper` a `17.94s`) + música (`ACE-Step 1.5`) + SFX FFmpeg en `-15 LUFS` sobre Colab `T4 --high-mem`, tarjetas UI Zero-Blur (`Auditoría de Fin de Año`, `Sobreoperar`, `FOMO`, `AsTrade · Diagnóstico`, `Plan de Consistencia 2027`), `SubtitlePillOverlay` `54px`, cierre directo a `astradehub.com` (sin descuentos) y pack SEO/hashtags IG.

---

## 2. Arquitectura Visual & Narrativa (Remotion `remotion/`)

- **Especificaciones técnicas:** `1080 × 1920` (9:16), `30 fps`, H.264 (`yuv420p`) + AAC estéreo `48 kHz`.
- **Estructura obligatoria de 5 actos (`<Series>`):**
  1. `IntroAnimada` (`AsTradeIntro`, `120 frames` / `4.0s`) — `remotion/src/compositions/IntroAnimada.tsx`
  2. **Acto 2 (El Problema en 2.5D):** Escena vectorial CSS-3D (`perspective: 1200`, `rotateX/Y`, `spring()`, `interpolate()`) con trader frente al PC y alerta en rojo (`#f43f5e`).
  3. **Acto 3 (Descubrimiento / Solución en 2.5D):** Transición a AsTrade (`#10b981` esmeralda / `#06b6d4` cian), mostrando el giro de métricas o reglas.
  4. **Acto 4 (Demo Real Poblada y Animada):** 3–4 capturas reales `@2x` de `app.html` o `calculadora/index.html` dentro de marcos 2.5D con zoom suave (`interpolate`) y cursor animado.
  5. `OutroAnimada` (`AsTradeOutro`, `180 frames` / `6.0s`) — `remotion/src/compositions/OutroAnimada.tsx`
- **Estándar estricto:**
  - **Zero-Blur:** Prohibido `filter: blur(...)` o `backdrop-filter: blur(...)`.
  - **Marca Blanca:** Cero menciones a firmas de fondeo de terceros.
  - **Números limpios:** Prohibido usar `6.66` o `13`; horarios realistas (`09:30 AM` NY).
  - **Theme compartido:** `remotion/src/theme.ts` (`ASTRADE_THEME.typography.headingFont`, `uiFont`, `monoFont`, y `<CyberGridBackground />` sin props).
  - **Subtítulos:** `SubtitleOverlay.tsx` sincronizado palabra por palabra con el JSON timeline.

---

## 3. Norma de Audio y Pronunciación Inglesa (`scripts/audio/`)

- **Estándar transversal obligatorio:** Ver [astrade-audio-phonetics](../astrade-audio-phonetics/SKILL.md) y el validador compartido [astrade_phonetics.py](../../../scripts/audio/astrade_phonetics.py). Aplica por igual a **Edge TTS** (`es-MX-JorgeNeural`) y a **Chatterbox Multilingual** (`Spanish (es)` / Open-Higgsfield).
- **Voz y mezcla:** Edge TTS `es-MX-JorgeNeural` (`rate="+6%"` a `"+10%"`) o Chatterbox Multilingual (`Spanish (es)`) + BGM con *sidechain ducking* y normalización `-15 LUFS`.
- **Regla fonética obligatoria (exclusiva para el TTS, nunca en subtítulos ni UI visible):**
  - `trading` / `overtrading` → `tréiding` / `óver tréiding`
  - `trade` / `trades` → `tréid` / `tréids`
  - `trader` / `traders` → `tréider` / `tréiders`
  - `stop loss` → `stóp lós` (`SL` → `Ese Ele`)
  - `break even` → `bréik íven` (`BE` → `Bé E`; en pantalla siempre **`Break Even`**, nunca *"Break event"*)
  - `take profit` → `téik prófit` (`TP` → `Té Pé`, `Full TP` → `Full Té Pé`)
  - `drawdown` → `dróudaun`
  - `backtesting` → `bák tésting`
  - `profit split` / `profit factor` / `win rate` → `prófit split` / `prófit fáktor` / `uín reit`
  - `AsTrade` / `astradehub.com` → **`As Tréid`** / **`As Tréid jób punto com`** (no usar `"As Trade"` sin diptongo porque los TTS en español leen *"tra-de"*).

---

## 4. Regla Crítica para Capturas Reales (`app.html` / `IndexedDB`)

Para evitar pantallas vacías en Playwright:
1. Abrir `app.html`, inyectar datos en `TradingJournalProDB` (`IndexedDB`) y **ejecutar `page.reload(wait_until="domcontentloaded")`** antes de navegar por las pestañas (`setMode()`, `enterGroup()`, `switchTab()`, `renderFondeoPanel()`, `updateMetricsAndCharts()`).
2. Incluir siempre aserciones de contenido no vacío (`#target-stat-pf != "—"`, reglas visibles) o respaldo con capturas pobladas verificadas en `scratch/short_market_vs_trader/ui_assets/`.

---

## 5. Ejecución 100% en Google Colab CLI & Reglas del Repo

- **Cero carga local:** No ejecutar Playwright, FFmpeg, Edge TTS, `npm install`, `tsc` ni `npx remotion render` localmente. Tampoco lanzar múltiples subagentes pesados en paralelo.
- **Flujo Colab CLI (`colab.exe`):**
  1. `package_<nombre>_bundle.py`: Empaquetar código fuente (`< 10 MB`, excluyendo `node_modules/`).
  2. `remote_runner_<nombre>.py`: En Colab VM (`/content/trading-saas`), instalar Node 20 LTS, `ffmpeg`, `xvfb`, `libasound2t64`, `edge-tts`, `playwright`; ejecutar capturas → audio → `npm install` → `npx tsc --noEmit` → `npx remotion render` → `ffprobe` → stills QA PNG.
  3. `run_colab_render_<nombre>.py`: Provisionar sesión GPU T4, subir bundle/runner, ejecutar `--timeout 0`, descargar MP4 + ZIP de frames QA a `content/deliverables/videos/` y cerrar la VM.
- **Despliegue (`GEMINI.md`):** Documentar cada entrega en `CHANGELOG.md` y **nunca ejecutar `git push` sin autorización explícita del usuario**.
