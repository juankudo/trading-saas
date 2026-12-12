# 📜 Registro de Versiones (Changelog) — AsTrade

Todas las modificaciones, mejoras y correcciones notables de AsTrade están documentadas en este archivo.
El formato se basa en [Keep a Changelog](https://keepachangelog.com/es-ES/1.0.0/) y adhiere al versionado semántico.

---

## [v3.9.49] - 2026-12-12

### Changed
- **Auditoría visual en vivo de `@astradehub` y recalibración exacta `41/100 -> 88/100` (`ig-profile`):**
  - Inspeccionado el perfil público `https://www.instagram.com/astradehub/` en modo solo lectura mediante el navegador integrado (verificando avatar, bio visible, falta de posts fijados, destacadas y Stories activas, más recorte/solapamiento de titulares con el ícono ▶ de Reels en el grid).
  - Recalibrado [AsTrade_IG_Profile_Optimization.md](file:///e:/Users/Juan/Desktop/trading-saas/content/deliverables/social/AsTrade_IG_Profile_Optimization.md) reemplazando las 5 estimaciones conservadoras por puntajes visuales reales (`photo 5/6`, `grid_legibility 5/8`, `pinned_three 0/10`, `highlights 0/8`, `story_presence 0/6`; total **`41/100`** reales y proyección **`88/100`**).

---

## [v3.9.48] - 2026-12-11

### Added
- **Paquete completo de optimización, auditoría y planificación semanal para `@astradehub` (`ig-profile`, `ig-audit`, `ig-plan`, `ig-human`):**
  - Perfil de voz maestro creado en `~/.claude/instagram/voice.md` y respaldado en [AsTrade_IG_Voice_Profile.md](file:///e:/Users/Juan/Desktop/trading-saas/content/deliverables/social/AsTrade_IG_Voice_Profile.md) (voz *faceless* directa, estricta Marca Blanca, CTA palabra clave `DATOS`, oferta `7 días gratis ($0 hoy)` en `https://astradehub.com`).
  - Auditoría de perfil `/100` (`45/100 → 84/100` proyectado) y textos listos para copiar (Campo Nombre `≤ 30` chars, Bio `≤ 150` chars, enlace HTTPS, `3` Reels fijados, `4` Destacadas y regla de portadas `4:5`) en [AsTrade_IG_Profile_Optimization.md](file:///e:/Users/Juan/Desktop/trading-saas/content/deliverables/social/AsTrade_IG_Profile_Optimization.md).
  - Auditoría cuantitativa real de las `20` publicaciones actuales leídas vía Zapier (solo lectura) en [AsTrade_IG_Content_Audit.md](file:///e:/Users/Juan/Desktop/trading-saas/content/deliverables/social/AsTrade_IG_Content_Audit.md) + bitácora inicial en `~/.claude/instagram/log.md`.
  - Plan editorial semanal y ronda diaria de `20` min validados con `caption.py`, `detect.py` y `hookscore.py` en `~/.claude/instagram/plan.md` y [AsTrade_IG_Weekly_Plan.md](file:///e:/Users/Juan/Desktop/trading-saas/content/deliverables/social/AsTrade_IG_Weekly_Plan.md).

---

## [v3.9.47] - 2026-12-11

### Added
- **Instalación idempotente de `Jakeschincariol/instagram-agent-skill` (`13` Agent Skills MIT para Instagram):**
  - Nuevo instalador stdlib-only [install_instagram_skills.py](file:///e:/Users/Juan/Desktop/trading-saas/scripts/setup/install_instagram_skills.py) (con soporte `--dry-run`, `--global`, `--target` y detección estricta de colisiones antes de copiar).
  - Instaladas las `13` skills modulares en [.agents/skills/](file:///e:/Users/Juan/Desktop/trading-saas/.agents/skills) (`commit d03c56bb598be770c60b201f94237e5d1a4268a6`): `ig-audit`, `ig-caption`, `ig-carousel`, `ig-comment`, `ig-dm`, `ig-human`, `ig-plan`, `ig-profile`, `ig-reel`, `ig-reply`, `ig-repurpose`, `ig-story` e `ig-viral`, incluyendo sus `6` scripts CLI Python stdlib (`hookscore.py`, `beats.py`, `caption.py`, `detect.py`, `humanize.py`, `swipe.py`), plantillas JSON (`hooks.json`, `slop.json`, `rubric.json`) y la referencia [voice.template.md](file:///e:/Users/Juan/Desktop/trading-saas/.agents/skills/ig-reel/references/voice.template.md).
  - Inventario upstream registrado en [.instagram-skills-upstream.json](file:///e:/Users/Juan/Desktop/trading-saas/.agents/skills/.instagram-skills-upstream.json) con `0` colisiones respecto a las `50` skills previas del workspace.

---

## [v3.9.46] - 2026-12-11

### Added
- **Skill Transversal Obligatoria de Pronunciación Inglesa y Validador Pre-TTS (`astrade-audio-phonetics`):**
  - Nueva skill [astrade-audio-phonetics/SKILL.md](file:///e:/Users/Juan/Desktop/trading-saas/.agents/skills/astrade-audio-phonetics/SKILL.md) fijando la pronunciación inglesa en locuciones TTS en español (Edge TTS y Chatterbox Multilingual / Open-Higgsfield): `trading` (`tréiding`), `trade`/`trades` (`tréid`/`tréids`), `trader`/`traders` (`tréider`/`tréiders`), `AsTrade` (`As Tréid`), `astradehub.com` (`As Tréid jób punto com`), `Break Even` (`bréik íven`), `Stop Loss` (`stóp lós`), `Take Profit` (`téik prófit`), `Drawdown`, `Backtesting`, `Win Rate`, `Profit Factor`, `Profit Split` y siglas en español, separando estrictamente audio fonético vs. subtítulos/UI ortográficos.
  - Nuevo módulo compartido stdlib-only con pruebas unitarias [astrade_phonetics.py](file:///e:/Users/Juan/Desktop/trading-saas/scripts/audio/astrade_phonetics.py) (`to_phonetic_spanish_tts()`, `assert_no_unadapted_english_tts()`, `assert_no_phonetic_leak_display()`).

### Changed
- **Persistencia en Skills y Compuertas Pre-GPU:**
  - Actualizada Sección 3 de [astrade-reels-pipeline/SKILL.md](file:///e:/Users/Juan/Desktop/trading-saas/.agents/skills/astrade-reels-pipeline/SKILL.md) (`trade`/`trades`, `As Tréid`, alcance Chatterbox), [open-higgsfield-colab/SKILL.md](file:///e:/Users/Juan/Desktop/trading-saas/.agents/skills/open-higgsfield-colab/SKILL.md) (regla ES+EN pre-Chatterbox y `--only-jobs`) y [audio_phonetics_guide.md](file:///e:/Users/Juan/Desktop/trading-saas/.agents/skills/astrade-tutorial-video/references/audio_phonetics_guide.md) (corrección de `trades`, `AsTrade`, `trading`, `trader`).
  - Integrada compuerta automática `validate_manifest_phonetics_es` y selector `--only-jobs` en [run_colab_open_higgsfield.py](file:///e:/Users/Juan/Desktop/trading-saas/scripts/cloud/open_higgsfield/run_colab_open_higgsfield.py) y [remote_runner_open_higgsfield.py](file:///e:/Users/Juan/Desktop/trading-saas/scripts/cloud/open_higgsfield/remote_runner_open_higgsfield.py).
- **Audio y Re-render de `AsTradeMemoryVsDataReel`:**
  - Actualizado [memory_vs_data.manifest.json](file:///e:/Users/Juan/Desktop/trading-saas/content/productions/memory_vs_data_3d/memory_vs_data.manifest.json) (`los tréids ganadores`, `en As Tréid`, videos `done`), integrado `astrade_phonetics.py` en [build_memory_vs_data_timeline.py](file:///e:/Users/Juan/Desktop/trading-saas/scripts/audio/build_memory_vs_data_timeline.py) (con alias Whisper) y [package_memory_vs_data_reel_bundle.py](file:///e:/Users/Juan/Desktop/trading-saas/scripts/cloud/package_memory_vs_data_reel_bundle.py).
  - Regenerada exclusivamente la locución `voiceover` con **Chatterbox Multilingual** en Colab T4 (`--only-jobs voiceover`) y re-renderizado [AsTrade_IG_MemoryVsData_3D_1080x1920.mp4](file:///e:/Users/Juan/Desktop/trading-saas/content/deliverables/videos/AsTrade_IG_MemoryVsData_3D_1080x1920.mp4) (`19.14s`, `8.2 MB`, `573 frames`).

---

## [v3.9.45] - 2026-12-11

### Added
- **Nuevo Reel Vertical 3D Híbrido `AsTradeMemoryVsDataReel` (*"2. La Ilusión de la Memoria vs. Los Datos"* — Open-Higgsfield + Remotion):**
  - Nueva composición registrada en [Root.tsx](file:///e:/Users/Juan/Desktop/trading-saas/remotion/src/Root.tsx) (`1080×1920`, `30 fps`, `573 frames` / `19.14s`, **sin Intro**, Zero-Blur, White-Label, CTA directo a `astradehub.com` sin descuentos).
  - **Fase 1 & 2A en Google Colab (`mojomast/open-higgsfield-skills` · Stack Apache-2.0/MIT sin `HF_TOKEN`):**
    - `5` *keyframes* verticales `9:16` estilo 3D Pixar (`752×1328`) en GPU `L4` con `Qwen-Image-Edit 2509` ([memory_vs_data.manifest.json](file:///e:/Users/Juan/Desktop/trading-saas/content/productions/memory_vs_data_3d/memory_vs_data.manifest.json), [bible.md](file:///e:/Users/Juan/Desktop/trading-saas/content/productions/memory_vs_data_3d/bible.md)).
    - `5` clips 3D animados (`vd_cam_00001..00005.mp4`, `Wan 2.1 Fun Camera 1.3B`), música electrónica (`ACE-Step 1.5`) y locución en español (`Chatterbox Multilingual`) renderizados en Google Colab `T4 --high-mem`.
  - **Fase 2B Híbrida Remotion + FFmpeg ([build_memory_vs_data_timeline.py](file:///e:/Users/Juan/Desktop/trading-saas/scripts/audio/build_memory_vs_data_timeline.py) + [SceneMemoryVsDataCinematic.tsx](file:///e:/Users/Juan/Desktop/trading-saas/remotion/src/components/SceneMemoryVsDataCinematic.tsx)):**
    - Recorte automático de locución mediante `faster-whisper` (`small`, decodificación PCM `16 kHz` vía FFmpeg con corte limpio a `17.94s`, `67` palabras), *sidechain ducking* (`asplit=2[vo_sc][vo_mix]`), `4` SFX sintetizados y normalización `-15 LUFS`.
    - Tarjetas UI de alto contraste (`¿TU MEMORIA... O LOS DATOS?`, `Auditoría de Fin de Año`, `Sobreoperar`, `FOMO`, `AsTrade · Diagnóstico`, `Plan de Consistencia 2027`), subtítulos móviles 1-línea `54px` (`SubtitlePillOverlay`), beats contiguos y ajuste dinámico de `playbackRate` (`0.48–0.76`) para cero fotogramas negros.
  - **Entregables finales:** [AsTrade_IG_MemoryVsData_3D_1080x1920.mp4](file:///e:/Users/Juan/Desktop/trading-saas/content/deliverables/videos/AsTrade_IG_MemoryVsData_3D_1080x1920.mp4) (`8.2 MB`), fotogramas QA en [audit_frames_memory_vs_data_reel](file:///e:/Users/Juan/Desktop/trading-saas/content/deliverables/videos/audit_frames_memory_vs_data_reel) y pack SEO en [AsTrade_IG_MemoryVsData_SEO_Copy.md](file:///e:/Users/Juan/Desktop/trading-saas/content/deliverables/social/AsTrade_IG_MemoryVsData_SEO_Copy.md).

---

## [v3.9.44] - 2026-12-11

### Added
- **Ecosistema `mojomast/open-higgsfield-skills` + Skill puente `open-higgsfield-colab`:**
  - Instalador idempotente [install_open_higgsfield_skills.py](file:///e:/Users/Juan/Desktop/trading-saas/scripts/setup/install_open_higgsfield_skills.py) que despliega las `37` *Agent Skills* oficiales en [.agents/skills/](file:///e:/Users/Juan/Desktop/trading-saas/.agents/skills) (commit `5a1a2d4925`) sin colisiones con las `11` skills personalizadas previas, registrando inventario en [.open-higgsfield-upstream.json](file:///e:/Users/Juan/Desktop/trading-saas/.agents/skills/.open-higgsfield-upstream.json).
  - Nueva skill personalizada [open-higgsfield-colab/SKILL.md](file:///e:/Users/Juan/Desktop/trading-saas/.agents/skills/open-higgsfield-colab/SKILL.md) y guía [colab-troubleshooting.md](file:///e:/Users/Juan/Desktop/trading-saas/.agents/skills/open-higgsfield-colab/references/colab-troubleshooting.md): configuración por defecto en GPU `L4` (`24 GB`, tier `standard`) con soporte para `T4`/`A100`/`H100`, caché persistente en Google Drive, compuerta obligatoria de compute units (`--yes`), protección de `HF_TOKEN` en runtime y advertencias de licencias comerciales (`FLUX.2 Klein 4B` Apache-2.0 vs. `FLUX.2 Klein 9B` restringido local y `LTX-2` Lightricks Community License no OSI).
  - Scripts puente para `google-colab-cli`: [run_colab_open_higgsfield.py](file:///e:/Users/Juan/Desktop/trading-saas/scripts/cloud/open_higgsfield/run_colab_open_higgsfield.py) (`check`, `estimate`, `run`, `tunnel`) y [remote_runner_open_higgsfield.py](file:///e:/Users/Juan/Desktop/trading-saas/scripts/cloud/open_higgsfield/remote_runner_open_higgsfield.py) (instalación de ComfyUI al commit fijado en `nodes.lock.json` filtrando paquetes `torch*`, descarga por tier, enlace con Drive y empaquetado de `outputs`).
  - Exclusión de artefactos temporales en [.gitignore](file:///e:/Users/Juan/Desktop/trading-saas/.gitignore) (`dist/open_higgsfield/`, `.open-higgsfield-tmp/`).

---

## [v3.9.43] - 2026-12-10

### Added
- **Nuevo Reel Vertical `AsTradeLabyrinthReel` (*"1. El Laberinto del 'Este año sí'"* — Estilo Ultra-Legible `DgmtAIBNBq7` + 2.5D):**
  - Nueva composición registrada en [Root.tsx](file:///e:/Users/Juan/Desktop/trading-saas/remotion/src/Root.tsx) (`1080x1920`, `30 fps`, duración `37.99s`, **sin Intro**, Zero-Blur, White-Label).
  - [SceneLabyrinthCinematic.tsx](file:///e:/Users/Juan/Desktop/trading-saas/remotion/src/components/SceneLabyrinthCinematic.tsx): layout de 2 zonas de altísimo contraste móvil con tarjeta AsTrade gigante superior (*live typewriter* + íconos SVG sin *tofu boxes*) y laberinto cenital isométrico 2.5D inferior (`5` corredores con antorchas que se apagan en bucle carmesí con badges `[ ? ]`, registro progresivo de `3` muros en AsTrade con marcadores `[ × ]`, iluminación en `3` oleadas hacia `SALIDA →` y cierre CTA directo a `astradehub.com` sin descuentos).
  - [SubtitlePillOverlay.tsx](file:///e:/Users/Juan/Desktop/trading-saas/remotion/src/components/SubtitlePillOverlay.tsx): subtítulos móviles de `54px` en 1 sola línea (`2–4` palabras por bloque) con píldora sólida esmeralda `#10b981` en la palabra activa.
  - Pipeline de voz y render en la nube: [generate_labyrinth_reel_audio.py](file:///e:/Users/Juan/Desktop/trading-saas/scripts/audio/generate_labyrinth_reel_audio.py) (`es-MX-JorgeNeural`), [package_labyrinth_reel_bundle.py](file:///e:/Users/Juan/Desktop/trading-saas/scripts/cloud/package_labyrinth_reel_bundle.py), [remote_runner_labyrinth_reel.py](file:///e:/Users/Juan/Desktop/trading-saas/scripts/cloud/remote_runner_labyrinth_reel.py) y [run_colab_render_labyrinth_reel.py](file:///e:/Users/Juan/Desktop/trading-saas/scripts/cloud/run_colab_render_labyrinth_reel.py).
  - Video final `AsTrade_IG_Labyrinth_1080x1920.mp4` renderizado en Google Colab GPU T4 (`522.2s`), auditado frame por frame y acompañado del pack SEO/hashtags en [AsTrade_IG_Labyrinth_SEO_Copy.md](file:///e:/Users/Juan/Desktop/trading-saas/content/deliverables/social/AsTrade_IG_Labyrinth_SEO_Copy.md).

---

## [v3.9.42] - 2026-12-09

### 🧱 Nuevo Short Cinematográfico 2.5D (`AsTradeJanuaryWallReel` — *"El Muro de Enero"*) & Pack SEO IG
- **Plano-Secuencia Cinematográfico 2.5D (`remotion/src/components/SceneJanuaryWallCinematic.tsx`, `remotion/src/compositions/AsTradeJanuaryWallReel.tsx`, `Root.tsx`):**
  - Nuevo Short vertical de `25.05s` (`1080×1920`, `30 fps`, `introFrames: 0`, Zero-Blur, marca blanca) con rig de cámara continua (`cameraX`, `cameraY`, `cameraZoom`, parallax atmosférico, rayos volumétricos SVG *god-rays* y sacudida amortiguada en impactos).
  - **Arco visual continuo:** Multitud de `14` figuras grises articuladas saltando y chocando contra el monolito `METAS 2027` (`"El 90% va a repetir el mismo año otra vez."`) → *push-in* hacia el personaje héroe que abre su bitácora holográfica real `@2x` de `app.html` (`january_wall_journal.png`) materializando `8` escalones isométricos luminosos (`NY`, `RR`, `SL`, `PLAN`, `DATA`, `LOG`, `EDGE`, `2027`) → caminata articulada paso a paso subiendo la escalera y cruzando la cornisa de `METAS 2027` → elevación hacia el horizonte esmeralda con cierre CTA directo (`AsTradeLogoMark` + `LINK EN BIO · astradehub.com`, sin descuentos).
- **Audio Cinematográfico, Capturas `@2x` y Render en Google Colab GPU T4 (`scripts/audio/generate_january_wall_audio.py`, `scripts/render/capture_january_wall_screenshot.py`, `scripts/cloud/*_january_wall.py`):**
  - Narración continua desde `0:00` con `es-MX-JorgeNeural` (`+6%`), BGM con *sidechain ducking* (`-15 LUFS`) y `11` cues SFX sincronizados (golpes contra el muro, campana de enfoque, materialización rítmica de escalones y cruce de cima).
  - Captura `@2x` de `app.html` con claves IndexedDB `u:usr_astrade_pro:` (`v3.9.34+`) y validación DOM no vacía (`PF != "—"`).
  - Renderizado completo en Google Colab GPU T4 (`535.2s`) y auditado visualmente en `11` frames PNG QA → `content/deliverables/videos/AsTrade_IG_JanuaryWall_1080x1920.mp4`.
- **Pack SEO IG & Inventario (`content/deliverables/social/AsTrade_IG_JanuaryWall_SEO_Copy.md`, `.agents/skills/astrade-reels-pipeline/SKILL.md`):**
  - Portada `4:5`, caption SEO y bloque de `12` hashtags; añadida entrada `#10` en `.agents/skills/astrade-reels-pipeline/SKILL.md`.

---

## [v3.9.41] - 2026-12-08

### 🎬 Nuevo Reel 2.5D de Año Nuevo (`AsTradeNewYearReel` — *"Rompe el ciclo este año"*) & Pack SEO IG
- **Composición Remotion y Escenas 2.5D (`remotion/src/compositions/AsTradeNewYearReel.tsx`, `remotion/src/Root.tsx`):**
  - Nuevo Reel vertical XL Mobile-First (`1080×1920`, `30 fps`, `54.48s`, `1634 frames`) con arranque directo en `frame 0` (`introFrames: 0`, sin `IntroAnimada`), Zero-Blur, marca blanca y CTA directo de marca a `astradehub.com` (sin promociones ni descuentos).
  - Escenas de contraste emocional y demostración real: `SceneNewYearOldCycle25D.tsx` (año viejo indisciplinado y ciclo repetido sin registro) → `SceneNewYearDiscipline25D.tsx` (año nuevo con bitácora y disciplina diaria para cumplir metas) → `SceneNewYearShowcase.tsx` (3 capturas `@2x` de `app.html`: Dashboard de disciplina/curva, Bitácora Pro y Metas/Reglas con `objectFit: "contain"` sin recortes) → `OutroPainCompact.tsx`.
  - Uso de `AnimatedTraderCharacter.tsx` (`mode="before"` / `"after"`), tarjetas XL de 2 columnas y `SubtitleOverlay.tsx` (`46px` en `top: 1215`, compatible con zonas seguras `9:16` y `4:5`).
- **Audio, Capturas `@2x` y Render en Google Colab GPU T4 (`scripts/audio/generate_new_year_reel_audio.py`, `scripts/render/capture_new_year_reel_screenshots.py`, `scripts/cloud/*_new_year_reel.py`):**
  - Narración en español neutro con `es-MX-JorgeNeural` (`+10%`), BGM con *sidechain ducking*, SFX sincronizados y normalización `loudnorm` (`-16.10 LUFS` medidos en `ebur128`, AAC estéreo `48 kHz`).
  - Capturas `@2x` de `app.html` con aislamiento `IndexedDB` prefijado (`u:usr_astrade_pro:`), `astrade_legacy_unscoped_purged_v1` y `page.reload()` + auditoría dinámica del DOM.
  - Renderizado completo en Google Colab (`Tesla T4`) y auditado visualmente frame a frame → `content/deliverables/videos/AsTrade_IG_NewYearReel_1080x1920.mp4` (`8.61 MB`, H.264 `yuv420p`, `54.485s` `ffprobe`) y stills QA en `content/deliverables/videos/audit_frames_new_year_reel/`.
- **Pack SEO IG & Inventario (`content/deliverables/social/AsTrade_IG_NewYearReel_SEO_Copy.md`, `.agents/skills/astrade-reels-pipeline/SKILL.md`):**
  - Portadas `4:5`, caption SEO de contraste Año Viejo vs. Año Nuevo con CTA directo a `astradehub.com`, bloque de 12 hashtags segmentados y checklist de publicación.
  - Añadida entrada #9 en el inventario de `.agents/skills/astrade-reels-pipeline/SKILL.md`.

---

## [v3.9.41] - 2026-12-09

### 💳 Nuevos Enlaces de Stripe Post-Black Friday y Tarifas Regulares Vigentes
- **Stripe Payment Links (`js/payments.js`):**
  - Actualizados los 4 enlaces LIVE de Stripe a las tarifas regulares vigentes (`month`: `$25/mes`, `quarter`: `3M → $25/mes`, `semester`: `6M → $25/mes`, `year`: `12M → $25/mes`).
  - Confirmado que NOWPayments (`create-nowpayments-invoice` v6) ya genera facturas dinámicamente a precios regulares (`$25 / $70 / $135 / $250` USDT) tras el vencimiento de `PROMO_END_MS`.
- **Blindaje del Webhook Stripe (`supabase/functions/stripe-webhook/index.ts`):**
  - Protegido `customer.subscription.updated` para que nunca degrade de `'active'` a `'trialing'` una suscripción ya pagada o cuyo `trial_end` diferido supere los 14 días (esquema pack inicial 3M/6M/12M + suscripción mensual diferida a `$25/mes`).
  - Redesplegada la Edge Function `stripe-webhook` (v7) en Supabase.
- **Landings Públicas, Checkout y Traducciones (`index.html`, `en.html`, `js/auth.js`, `js/payments.js`, `js/i18n.js`, `app.html`, `calculadora/index.html`):**
  - Actualizados Hero, pestañas, tarjetas de precios y `PRICING_PLANS_DATA` a tarifas regulares (`$25 / $70 / $135 / $250`) retirando badges y avisos expirados de Black Friday (`20% OFF`).
  - Alineados los textos de planes 3M, 6M y 12M (ES/EN) para indicar que tras el pack inicial la membresía continúa automáticamente a `$25 USD/mes` (cancelable en cualquier momento).
  - Actualizado el cache-busting de scripts modificados a `?v=3.9.41`.

---

## [v3.9.40] - 2026-12-07

### 🛡️ Corrección Fiel de Planes y Vencimientos en Webhooks, Supabase y Cuentas
- **Webhook Stripe & Catálogo Compartido (`supabase/functions/stripe-webhook/index.ts`, `supabase/functions/_shared/pricing.ts`, `supabase/functions/nowpayments-webhook/index.ts`):**
  - Eliminado el cortocircuito `if (session.mode === "subscription") return "month";` en `resolvePlanIntervalFromSession()` que forzaba a 1 mes (`30 días`) los pagos realizados mediante Payment Links de 3, 6 y 12 meses (`$56–$70`, `$108–$135`, `$200–$250`).
  - Añadido `resolvePlanIntervalFromAmountCents()` en `_shared/pricing.ts` evaluando `amount_subtotal` (con fallback a `amount_total`) para no degradar el plan si se aplican cupones de descuento.
  - Corregido `invoice.paid` para no sobrescribir `plan_interval` a `'month'` en renovaciones, inferir el ciclo desde duración de período (`resolvePlanIntervalFromDurationDays`) o monto, usar `PLAN_CATALOG[resolvedInterval].days` como fallback en lugar de `+30 días` fijos, y atribuir `user_id`/`amount_usd` en `payment_events` incluso en `subscription_create`.
  - Protegido `customer.subscription.updated` para que nunca acorte un `current_period_end` mayor ya otorgado (preservando días bonus de prueba gratuita).
  - Redesplegadas en Supabase las Edge Functions `stripe-webhook` (v6) y `nowpayments-webhook` (v5).
- **Corrección Histórica en Supabase (`public.subscriptions`):**
  - Actualizado `rociojeffers@gmail.com` (`$108 USD`) de `month` (`2027-01-09`) a `semester` (`2027-06-08 03:07:10.389+00`, 180 días + 7 días restantes de prueba).
  - Actualizado `beto20asz@gmail.com` (`$200 USD`) de `month` (`2027-01-07`) a `year` (`2027-12-08 12:24:15.527+00`, 365 días + 1 día restante de prueba).
- **Visualización de Plan/Vencimiento y Textos Comerciales (`js/auth.js`, `js/payments.js`, `js/app.js`, `js/i18n.js`, `app.html`, `index.html`, `en.html`):**
  - Eliminada la sobrescritura de `#app-user-badge` en `js/app.js` al cambiar idioma (`languageChanged`) que borraba la fecha de vencimiento.
  - Centralizado `getSubscriptionPlanMeta()` en `js/auth.js` para mostrar el plan real y vencimiento en el badge del header (`Pro 1M/3M/6M/12M · fecha` o `Pro Lifetime`) y añadido el resumen `#checkout-current-plan-summary` dentro del modal `#checkoutModal` en `app.html`.
  - Alineados los textos de planes 3M/6M/12M en `index.html`, `en.html`, `js/payments.js` y `js/i18n.js` para reflejar renovación automática según el ciclo elegido en Stripe y pago único sin renovación en NOWPayments.
  - Actualizado cache-busting de scripts modificados a `?v=3.9.40`.

---

## [v3.9.39] - 2026-12-07

### 🔥 Extensión de Promociones Black Friday (-20% OFF) hasta las 00:00 CET
- **Landings Públicas (`index.html`, `en.html`):**
  - Extendida la constante `PROMO_END` de `2026-12-06T23:59:59+01:00` a `2026-12-07T23:59:59+01:00` (medianoche de España / 00:00 del 8 de diciembre).
  - Actualizado el banner superior en fase activa con el aviso **"Extendido · Últimas horas"** / **"Extended · Last hours"**, el badge del Hero (**Solo Hoy hasta 00:00 CET**) y el texto de la sección de precios al **7 de Diciembre (23:59 CET)**.
- **Checkout & Pagos (`js/payments.js`, `js/i18n.js`, `app.html`, `supabase/functions/_shared/pricing.ts`):**
  - Extendida `PROMO_END_MS` a `2026-12-07T23:59:59+01:00` tanto en el cliente (`js/payments.js`) como en el catálogo compartido de Edge Functions (`pricing.ts`).
  - Actualizado el banner promocional del modal de Checkout (`app.html` + `js/i18n.js` ES/EN) para indicar **"20% OFF extendido solo por hoy (hasta las 00:00 CET)"**.
  - Actualizado el cache-busting de `js/payments.js` y `js/i18n.js` en `app.html` a `?v=3.9.39`.

---

## [v3.9.38] - 2026-12-07

### 🎬 Nuevo Reel XL Mobile-First (`AsTradeRealityReel` — *"Te falta verte"*) & Pack SEO IG
- **Optimización Mobile-First y Compatibilidad IG (`SubtitleOverlay.tsx`, `SceneReality*.tsx`):**
  - Subtítulos ampliados de `38px` a `46px` y reposicionados a `top: 1215` para lectura cómoda en móviles pequeños y visibilidad total en **Reels 9:16** y **Feed/Grid 4:5**.
  - Escenas XL de 2 columnas (`>= 23–38px` en tarjetas, `52px` en titulares) con `AnimatedTraderCharacter` en estados `"before"` (montaña rusa `+$320` / `-$340`) y `"after"` (sin señales, datos reales).
- **Composición y Pipeline (`AsTradeRealityReel.tsx`, `Root.tsx`, `scripts/audio/generate_reality_reel_audio.py`, `scripts/render/capture_reality_reel_screenshots.py`):**
  - Nuevo Short/Reel (`1080×1920`, `30 fps`, `36.05s`, sin Intro, `es-MX-JorgeNeural`) renderizado en Google Colab GPU T4 → `content/deliverables/videos/AsTrade_IG_RealityReel_1080x1920.mp4`.
- **SEO & Copywriting IG (`content/deliverables/social/AsTrade_IG_RealityReel_SEO_Copy.md`):**
  - Descripción optimizada para buscador de Instagram, textos de portada 4:5 y bloques de hashtags segmentados.

---

## [v3.9.37] - 2026-12-06

### 🎬 Nuevo Reel 2.5D (`AsTradeBeforeAfterReel` — *"El de antes / después"*, sin Intro & Trader Animado)
- **Personaje Trader Animado (`remotion/src/components/AnimatedTraderCharacter.tsx`):**
  - Nuevo componente vectorial articulado en Remotion (`mode="before" | "after"`) con postura, cejas/ojos, expresión facial, manos activas sobre escritorio/mouse y reflejo de luz del monitor sobre lentes y auriculares (100% determinista y Zero-Blur).
- **Composición Remotion (`remotion/src/compositions/AsTradeBeforeAfterReel.tsx`, `Root.tsx`):**
  - Nuevo Short/Reel vertical 9:16 (`1080×1920`, `30 fps`, `36.05s`) sin Intro animada (`introFrames: 0`): `SceneBefore25D.tsx` → `SceneAfter25D.tsx` → `SceneBeforeAfterRealShowcase.tsx` (3 capturas `@2x` de `app.html`: Dashboard por sesión, Bitácora con errores/notas y Metas/Reglas de límite diario) → `OutroPainCompact.tsx`.
- **Audio & Capturas (`scripts/audio/generate_before_after_reel_audio.py`, `scripts/render/capture_before_after_reel_screenshots.py`):**
  - Narración `es-MX-JorgeNeural` en español neutro, BGM con *sidechain ducking* (`-15 LUFS`) y SFX.
  - Capturas `@2x` con claves IndexedDB aisladas (`u:usr_astrade_pro:...`).
  - Entregable generado en `content/deliverables/videos/AsTrade_IG_BeforeAfterReel_1080x1920.mp4`.

---

## [v3.9.36] - 2026-12-04

### 🎬 Nuevo Reel 2.5D (`AsTradePainReel` — *"El del dolor"*, sin Intro) & Acondicionamiento Colab CLI
- **Composición Remotion (`remotion/src/compositions/AsTradePainReel.tsx`, `Root.tsx`):**
  - Nuevo Reel vertical 9:16 (`1080×1920`, `30 fps`, `42.05s`) que arranca **directamente en el frame `0` con el hook de dolor** (`introFrames: 0`, sin `IntroAnimada`), seguido de `ScenePainProblem25D.tsx` (`+$5` miedo vs `-$40` FOMO), `ScenePainDiagnosis25D.tsx` (`Mismo Horario` / `Por Venganza` / `Sin Plan` → `2 trades/día con plan`), `ScenePainRealShowcase.tsx` (3 capturas `@2x` de `app.html`: Bitácora, Calendario Diario y Dashboard con curva en U) y `OutroPainCompact.tsx` (`4.0s`, `Link en bio · astradehub.com`).
- **Audio & Capturas (`scripts/audio/generate_pain_reel_audio.py`, `scripts/render/capture_pain_reel_screenshots.py`):**
  - Narración `es-MX-JorgeNeural` en español neutro, BGM con *sidechain ducking* (`-15 LUFS`) y SFX.
  - Capturas `@2x` compatibles con aislamiento `u:<user_id>:` (`v3.9.34+`).
- **Infraestructura Google Colab CLI (`scripts/cloud/`):**
  - Instalado `google-colab-cli` y actualizados los orquestadores `run_colab_render_*.py` para detectar `colab.exe` dinámicamente sin rutas fijas de usuario.
  - Entregable generado en `content/deliverables/videos/AsTrade_IG_PainReel_1080x1920.mp4`.

---

## [v3.9.35] - 2026-12-01

### 🏆 Backtesting Fondeo — Aislamiento Estricto entre Fases (Fase 1 / Fase 2 / Fondeada)
- **Asignación de Fase por Operación únicamente en Backtesting Fondeo (`app.html`, `js/app.js`):**
  - Añadido el selector `#tradeFondeoPhaseContainer` (`#inputFondeoPhase`) en `#tradeModal`, visible exclusivamente en sesiones de Backtesting con modo `Fondeo` (`F1`, `F2`, `Fondeada`). Permite etiquetar automáticamente cada nueva operación en su fase activa y reasignar manualmente operaciones históricas al editarlas.
- **Reinicio Limpio de Balance en `simulateFondeo()` (`js/app.js`):**
  - Preservado el orden cronológico por fecha/hora dentro de cada fase, respetando `trade.fondeoPhase` para que ninguna operación registrada en Fase 1 (aunque tenga fecha posterior, como la fecha por defecto de creación) pueda filtrarse hacia la Fase 2 ni restarle balance al pasar de fase.
  - Al superar la Fase 1, la Fase 2 inicia exactamente en el balance base (`0.00%`) sin contabilizar entradas anteriores de la Fase 1.
- **Filtro y Distinción Visual en Dashboard y Tabla de Backtesting (`js/app.js`):**
  - `getBaseTrades()` en modo `backtesting` `fondeo` muestra por defecto únicamente la **Fase actual** (reiniciando KPIs, gráfico de evolución y tabla al iniciar Fase 2), con un selector rápido en el panel (`Fase actual` / `Fase 1` / `Fase 2` / `Fondeada` / `Todas las fases`).
  - Añadidas etiquetas de fase (`F1` / `F2` / `Fondeada`) en cada fila de la tabla de operaciones en sesiones de Backtesting Fondeo.
  - **Cuentas Reales intactas:** Sin modificaciones ni impacto sobre la sección, cálculos, métricas o metas de Cuentas Reales (`currentMode === 'real'`).

---

## [v3.9.34] - 2026-12-01

### 🔒 Aislamiento Estricto Multi-Usuario en Caché Local (`user_id`) y Sincronización Cloud
- **Aislamiento de Claves en `IndexedDB` y `localStorage` por `user_id` (`js/auth.js`, `js/app.js`, `calculadora/js/app.js`):**
  - Añadidos `getCurrentUserId()` y `getScopedStorageKey(baseKey)` para prefijar todas las colecciones locales con `u:<user_id>:` (evitando que al iniciar sesión con otra cuenta en la misma PC se carguen cuentas, operaciones, sesiones de backtesting, balances o presets de un usuario previo).
  - Conservado el caché offline aislado por `user_id` al cerrar sesión (`logout()`), mientras se desvinculan la sesión local, la intención de checkout pendiente y el token de Supabase Auth (`signOut()`).
  - Purga automática única de claves heredadas globales sin `user_id` (`cleanupLegacyUnscopedStorage()`) para evitar cualquier fuga previa al parche; cada usuario recupera su estado desde Supabase al autenticarse.
  - Aislados también por `user_id` los manejadores de carpeta de respaldo JSON (`handles`), preferencias del Dashboard (grupos colapsados, estado de guías) y todos los presets/últimos parámetros de la Calculadora de Lotaje (`calculadora/js/app.js`).
- **Prevención de Fuga y Sobrescritura en la Nube (`js/cloud-storage.js`):**
  - Corregido `loadFromCloud(userId)` para aplicar de forma autoritativa la respuesta de Supabase incluso cuando las listas regresan vacías (`length === 0`), reiniciando selecciones huérfanas (`activeRealAccountId`, `activeAccountGroupId`, `activeSessionId`) y verificando que `getCurrentUser().id` no haya cambiado durante peticiones asíncronas.
  - Reemplazada la subida automática incondicional en `initCloudSync()` por un marcador por usuario (`trading_journal_pending_cloud_sync`), evitando que un usuario nuevo suba accidentalmente registros residuales de otra cuenta hacia Supabase.
- **Cache-Busting (`index.html`, `en.html`, `app.html`, `calculadora/index.html`):**
  - Actualizados los parámetros de versión a `?v=3.9.34` en los scripts modificados.

---

## [v3.9.33] - 2026-11-29

### 💸 NOWPayments — Comisiones cubiertas por el comprador
- **Edge Function (`supabase/functions/create-nowpayments-invoice/index.ts`):**
  - Agregado `is_fee_paid_by_user: true` al generar facturas en NOWPayments (`/v1/invoice`) para que el sistema sume automáticamente el fee de servicio y red cripto al total del comprador y el comercio reciba el 100% del monto neto del plan.

---

## [v3.9.32] - 2026-11-28

### 💳 Adaptación de Stripe a 4 Payment Links + Webhook sin `sk_live_`
- **Frontend Checkout (`js/payments.js`, `js/i18n.js`):**
  - Agregado `PAYMENTS_CONFIG.stripePaymentLinks` para mapear los 4 enlaces directos de Stripe (`month`, `quarter`, `semester`, `year`).
  - `handleStripeCheckout()` redirige al Payment Link del plan seleccionado adjuntando `client_reference_id` (UUID del usuario) y `prefilled_email`, eliminando la dependencia de cupones automáticos y `create-stripe-checkout`.
  - Actualizados textos y traducciones ES/EN para reflejar que **1 Mes** es suscripción mensual recurrente (`$20` 1er mes → `$25/mes`) y **3, 6 y 12 Meses** son pagos únicos sin renovación automática.
- **Webhook Stripe (`supabase/functions/stripe-webhook/index.ts`):**
  - Implementada verificación nativa HMAC-SHA256 (`verifyStripeWebhookSignature`) usando solo `STRIPE_WEBHOOK_SECRET` (`whsec_...`), sin requerir `STRIPE_SECRET_KEY`.
  - Soporte completo para `checkout.session.completed` en modo `subscription` (1M) y `payment` (3M/6M/12M pago único), detectando el plan por `STRIPE_LINK_*` o `amount_total` y sumando días de trial restantes.

---

## [v3.9.34] - 2026-12-03

### 🎬 Reel Promocional Narrado 2.5D "Preso de las Evaluaciones" (Remotion + Google Colab T4)
- **Composición Continua en Remotion (`remotion/src/compositions/AsTradeStagnantReel.tsx`):**
  - Integración fluida de `AsTradeIntro` (4s) + escena 2.5D del trader estancado (`SceneStagnantProblem25D.tsx`: bucle `+4.2% → Reset 0%` por reglas invisibles rotas de drawdown/consistencia) + radiografía y giro con `astradehub.com` (`SceneStagnantBreakthrough25D.tsx`: alertas en vivo y Backtesting Pro) + demostración real con capturas `@2x` pobladas y animadas (`SceneStagnantRealShowcase.tsx`: zoom suave + cursor animado sobre `#account-goal-panel`, `#fondeo-panel` Backtesting Pro y `#section-dashboard`) + `AsTradeOutro` (6s).
- **Audio Narrado y Pronunciación Inglesa (`scripts/audio/generate_stagnant_reel_audio.py`):**
  - Locución en español con Edge TTS (`es-MX-JorgeNeural`, `+6%`) y normalización fonética inglesa para `trader`, `trading`, `stop loss`, `break even`, `take profit`, `drawdown`, `backtesting` y `profit split`, mezclada con música BGM con *sidechain ducking* y SFX sincronizados.
- **Kit Instagram & Pipeline Cloud Colab CLI (`content/deliverables/copies/stagnant_evals_reel_instagram_kit.md`, `scripts/cloud/`):**
  - Guion completo, descripción lista para publicar y 3 bloques de hashtags segmentados.
  - Pipeline 100% en la nube (`package_stagnant_reel_bundle.py`, `remote_runner_stagnant_reel.py`, `run_colab_render_stagnant_reel.py`) ejecutado sin carga de CPU/RAM local.
- **Entregable Final (`content/deliverables/videos/AsTrade_IG_StagnantReel_1080x1920.mp4`):**
  - Video vertical `1080×1920`, `30 fps`, `65.05s`, H.264 + AAC estéreo (`48 kHz`), junto con fotogramas de auditoría QA en `content/deliverables/videos/audit_frames_stagnant_reel/`.

---

## [v3.9.33] - 2026-12-02

### 🎬 Reel Promocional Narrado 2.5D "Bitácora Pro Multiplataforma" (Remotion + Google Colab T4)
- **Composición Continua en Remotion (`remotion/src/compositions/AsTradeJournalReel.tsx`):**
  - Integración fluida de `AsTradeIntro` (4s) + escena 2.5D del problema (`SceneJournalProblem25D.tsx`: trader operando a ciegas con hojas de Excel, papel y OneNote y cuentas cayendo) + descubrimiento de fuga en Sesión de Londres y giro alcista (`SceneJournalDiscovery25D.tsx`) + demostración con 4 capturas reales `@2x` de `app.html` (`SceneJournalRealShowcase.tsx`: ingreso de entradas `#tradeModal`, métricas `#section-dashboard` en marco multiplataforma PC + móvil y agrupación/múltiples balances `#section-sessions`) + `AsTradeOutro` (6s).
- **Audio Narrado y Pronunciación Inglesa (`scripts/audio/generate_journal_reel_audio.py`):**
  - Locución en español con Edge TTS (`es-MX-JorgeNeural`, `+6%`) con fonética anglosajona calibrada para `trader`, `trading`, `stop loss`, `break even` y `take profit`, mezclada con música BGM con *sidechain ducking* y SFX sincronizados.
- **Kit Instagram & Pipeline Cloud Colab CLI (`content/deliverables/copies/journal_reel_instagram_kit.md`, `scripts/cloud/`):**
  - Guion completo, caption listo para Instagram Reels y 3 bloques de hashtags segmentados.
  - Pipeline 100% en la nube (`package_journal_reel_bundle.py`, `remote_runner_journal_reel.py`, `run_colab_render_journal_reel.py`) ejecutado sin consumo de cómputo pesado local.
- **Entregable Final (`content/deliverables/videos/AsTrade_IG_JournalReel_1080x1920.mp4`):**
  - Video vertical `1080×1920`, `30 fps`, `65.05s`, H.264 + AAC estéreo (`48 kHz`), junto con fotogramas de auditoría QA en `content/deliverables/videos/audit_frames_journal_reel/`.

---

## [v3.9.32] - 2026-12-01

### 🎬 Reel Promocional Narrado 2.5D "Calculadora Pro Multi-Cuenta" (Remotion + Google Colab T4)
- **Composición Continua en Remotion (`remotion/src/compositions/AsTradeCalcReel.tsx`):**
  - Integración fluida de `AsTradeIntro` (4s) + escena 2.5D del trader frente al PC (`SceneProblem25D.tsx`: cálculo manual lento en múltiples cuentas y pantalla en rojo por error en Stop Loss) + transición a setups de AsTrade (`SceneSolutionSetups25D.tsx`) + demostración con capturas `@2x` reales de `calculadora/` (`SceneRealAppShowcase.tsx`) + `AsTradeOutro` (6s).
  - Subtítulos dinámicos sincronizados (`SubtitleOverlay.tsx`) y estándar **Zero-Blur** / **Marca Blanca**.
- **Audio Narrado y Mezcla Profesional (`scripts/audio/generate_calc_reel_audio.py`):**
  - Locución en español con Edge TTS (`es-MX-JorgeNeural`), música BGM con *sidechain ducking* y SFX sincronizados (teclado, alertas y transiciones).
- **Pipeline 100% Cloud en Google Colab CLI (`scripts/cloud/`):**
  - Añadidos `package_calc_reel_bundle.py`, `remote_runner_calc_reel.py` y `run_colab_render_calc_reel.py` para capturar pantallas, sintetizar audio, compilar TypeScript y renderizar el MP4 final en la nube sin carga de CPU/RAM local.
- **Entregable Final (`content/deliverables/videos/AsTrade_IG_CalcReel_1080x1920.mp4`):**
  - Video vertical `1080×1920`, `30 fps`, `55.96s`, H.264 + AAC estéreo (`48 kHz`), junto con fotogramas de auditoría QA en `content/deliverables/videos/audit_frames_calc_reel/`.

---

## [v3.9.31] - 2026-11-28

### 🎬 Kit Evergreen de Instagram, Animaciones Remotion (Intro/Outro) y Pipeline Cloud Colab T4
- **Guion Promocional Evergreen y Copy de Instagram (`content/deliverables/copies/promo_evergreen_instagram_kit.md`):**
  - Diseñado guion completo atemporal (evergreen) en español para formato **9:16 Vertical Reels (`1080×1920`, `30 fps`, `60 segundos`: 4s Intro + 50s Cuerpo + 6s Outro)** con compatibilidad de cuadrícula `4:5` y política estricta de **Marca Blanca** (sin menciones a firmas de fondeo de terceros ni ofertas temporales).
  - Aborda dolores reales de traders en cuentas de fondeo y cuentas reales, presentando los cuatro pilares de AsTrade (**Control de Drawdown y Reglas Prop Firm en vivo**, **Calculadora de Lotaje Profesional `< 2s`**, **Bitácora / Trade Journal Analytics** y **Laboratorio de Backtesting Pro**), junto con descripción lista para publicar, CTAs hacia `astradehub.com` (**7 días gratis · $0 hoy**) y bloques de hashtags segmentados por alcance y nicho.
- **Arquitectura de Animación de Logo en Remotion v4 (`remotion/`):**
  - Creado workspace modular TypeScript/React en `remotion/` (`package.json`, `tsconfig.json`, `remotion.config.ts`, `src/Root.tsx`, `src/theme.ts`, `public/logo/astrade-mark.svg`) con estándar **Zero-Blur** (`#0b0f19`, `#10b981`, `#34d399`).
  - Implementados `CyberGridBackground.tsx` y `AsTradeLogoMark.tsx` con la geometría vectorial canónica de 2 trazos de `assets/logo/astrade-mark.svg` y animaciones 100% deterministas basadas en `useCurrentFrame()`, `spring()` e `interpolate()` con `clamp`.
  - Registradas las composiciones verticales `AsTradeIntro` (`120 frames`, 4.0s) y `AsTradeOutro` (`180 frames`, 6.0s) en `1080×1920` a `30 fps`.
- **Pipeline de Renderizado 100% Cloud en Google Colab GPU T4 (`scripts/cloud/`):**
  - Añadidos `package_remotion_intro_outro_bundle.py`, `remote_runner_remotion_intro_outro.py` y `run_colab_render_remotion_intro_outro.py` para empaquetar código fuente ligero (`< 10 MB`), instalar Node 20 LTS, dependencias de Chromium y Remotion en Google Colab vía `colab.exe`, verificar `tsc --noEmit`, y renderizar los MP4 y fotogramas de auditoría sin carga de cómputo en local.

---

## [v3.9.30] - 2026-11-27

### 📱 Corrección de Nombre PWA en Android ("astrade-mark" → "AsTrade") e Íconos en Raíz
- **Corrección del Web App Manifest (`site.webmanifest`, `assets/logo/dist/site.webmanifest`):**
  - Reemplazado `"name": "astrade-mark"` (nombre heredado del archivo de isotipo) por `"short_name": "AsTrade"` y `"name": "AsTrade — Trading Journal"`, evitando el agregado `"mark"` en el lanzador de Android e iOS.
  - Configurados `"id": "/"`, `"start_url": "/app.html"` y `"scope": "/"` para abrir directamente el Dashboard Pro al iniciar la PWA instalada.
- **Publicación de Íconos PWA en Raíz (`icon-192.png`, `icon-512.png`, `maskable-512.png`):**
  - Copiados desde `assets/logo/dist/` hacia la raíz pública del sitio para eliminar errores 404 al instalar la aplicación en Android.
- **Metadatos Móviles y Revalidación de Caché (`index.html`, `en.html`, `app.html`, `calculadora/index.html`, `_headers`):**
  - Añadidas etiquetas `application-name`, `apple-mobile-web-app-title` (`AsTrade`), `apple-mobile-web-app-capable` y parámetro de caché `site.webmanifest?v=3.9.30`.
  - Actualizado `_headers` para servir `/site.webmanifest` con `Cache-Control: public, max-age=0, must-revalidate`.

---

## [v3.9.29] - 2026-11-26

### 🛠️ Flujo de Autenticación, Modal Black Friday y Ofertas No Invasivas
- **Flujo de Inicio de Sesión y Activación del Modal de Membresía (`js/auth.js`, `js/payments.js`, `index.html`, `en.html`):**
  - Separada la intención explícita de compra directa (`openDirectCheckout`) del inicio de sesión y registro normal (`openAuthModal(..., false)`), limpiando `direct_checkout_after_login` y ocultando `#auth-plan-intent-badge` al abrir el modal normalmente o al cerrarlo (`closeAuthModal`, clic en backdrop o `Escape`).
  - Preservada la intención de plan únicamente al cambiar de vista dentro del modal de autenticación (`openAuthModal(..., 'preserve')`), y limpiado el parámetro `?open_checkout=` de la URL mediante `history.replaceState` tras consumirse en `initPaymentsAutoCheckout()`.
  - Corregido el espaciado de `#auth-plan-intent-badge` (`mt-9 sm:mt-8` y `flex-wrap gap-2`) para evitar que el botón de cerrar (`.auth-close-btn` / `X`) se superponga sobre el banner en escritorio y móvil, manteniendo el diseño compacto cuando el banner está oculto.
  - Garantizado que cuentas vigentes sin intención de compra previa ingresen directamente a `app.html` sin abrir `#checkoutModal`, mientras cuentas vencidas activan el bloqueo Paywall obligatorio (`applyPaywallLockdown`).
- **Anuncio Explícito de Black Friday y Descuentos por Plan (`app.html`, `js/payments.js`, `js/i18n.js`, `css/styles.css`):**
  - Añadido el anuncio explícito de **Black Friday** (`#checkout-black-friday-banner`) y el distintivo `-20% Black Friday` dentro de `#checkoutModal` en español e inglés.
  - Reemplazadas todas las menciones residuales de `"Oferta Lanzamiento"` / `"Launch Offer"` dentro del modal de membresía (`app.html`, `js/payments.js`, `js/i18n.js`) por textos explícitos de **Black Friday**.
  - Actualizados dinámicamente los 4 selectores de plan (`1 Mes`, `3 Meses`, `6 Meses`, `12 Meses`) para reflejar `-20%` durante Black Friday y mostrar en la tarjeta de precio el descuento aplicado, el ahorro en USD, el precio promocional (`$20`, `$56`, `$108`, `$200 USD`) y el precio regular/de referencia tachado (`$25`, `$70`, `$135`, `$250 USD`).
- **Eliminación de Banners Promocionales y Avisos Invasivos Dentro de la App (`app.html`, `js/payments.js`, `js/cloud-storage.js`, `css/styles.css`, `js/i18n.js`):**
  - Eliminado el banner promocional superior dentro de la app (`#app-promo-banner`, `initAppPromoBanner`, `dismissAppPromoBanner` y estilos `.app-promo-*`), manteniendo las ofertas visibles únicamente al abrir el modal de membresía.
  - Eliminados dentro de la app los avisos y píldoras flotantes de vencimiento/renovación a 7 días y 1 día (`#renewal-reminder-banner`, `#renewal-reminder-pill`, `getRenewalReminderMeta`, `initRenewalReminderBanner`, `toggleRenewalReminderCollapse`, `dismissRenewalReminder` y claves `reminder.*`), sin alterar la landing pública ni las Edge Functions de `supabase/`.
- **Cache-Busting (`index.html`, `en.html`, `app.html`):**
  - Actualizados los parámetros de versión de estilos y scripts a `?v=3.9.29`.

---

## [v3.9.28] - 2026-11-26

### 💳 Infraestructura de Pasarelas de Pago Live (Stripe Mixed Cart + NOWPayments) y Endurecimiento RLS
- **Edge Functions y Webhooks Autenticados (`supabase/functions/`):**
  - Desplegadas 4 Supabase Edge Functions en el proyecto (`create-stripe-checkout`, `stripe-webhook`, `create-nowpayments-invoice`, `nowpayments-webhook`) junto a utilidades compartidas de precios autoritativos (`_shared/pricing.ts`) y CORS estricto (`_shared/cors.ts`).
  - **Stripe "Mixed Cart" con transición mensual automática:** El plan Mensual (`$25/mes` con cupón del 20% "Once" a `$20` hasta el `06/12/2026`) y los packs iniciales (3M `$56`/`$70`, 6M `$108`/`$135`, 12M `$200`/`$250`) cobran el período inicial hoy —acumulando días restantes de prueba gratuita en `trial_period_days`— y transicionan automáticamente a `$25 USD/mes`.
  - **NOWPayments Hosted Invoice + IPN HMAC SHA-512:** Generación server-side de facturas oficiales USDT/Crypto (`invoice_url`) con verificación criptográfica estricta `x-nowpayments-sig`, tolerancia anti-underpayment y protección de idempotencia mediante tabla `public.payment_events`.
- **Seguridad PostgreSQL y Políticas RLS (`supabase/migrations/20261126003000_payments_webhooks_and_rls.sql`, `supabase_schema.sql`):**
  - Añadida unicidad `uq_subscriptions_user_id`, bloqueos restrictivos `AS RESTRICTIVE` para escritura sobre cuentas/trades/grupos/backtests/snapshots cuando `has_active_subscription(auth.uid())` (`SECURITY INVOKER`) es falso, tabla `public.payment_events` solo para `service_role`, fijación de `search_path = public` en `handle_new_user()` y aislamiento estricto por carpeta en `storage.objects`.
- **Checkout Live, Paywall Completo, Transparencia y Recordatorios (`js/payments.js`, `js/auth.js`, `js/cloud-storage.js`, `app.html`, `index.html`, `en.html`, `js/i18n.js`):**
  - Integración directa con las Edge Functions (JWT + spinners + manejo de errores + polling post-checkout en retorno Stripe/NOWPayments).
  - Endurecido el Paywall obligatorio para bloquear estados `past_due`, `canceled`, `expired` y `read_only` y refrescar suscripción en cada carga desde nube (`initCloudSync`).
  - Añadidas notas transparentes de continuación mensual a `$25 USD/mes` en las tarjetas de precios (`index.html`, `en.html`, `#checkoutModal`), banner colapsable y descartable de aviso de renovación/transición (`#renewal-reminder-banner` / `#renewal-reminder-pill`), y corregido el `ReferenceError` de `updateUserNavBadge` al cambiar de idioma.

---

## [v3.9.27] - 2026-11-25

### 🎬 Lanzamiento de YouTube Short Publicitario Bilingüe "Market VS Trader" (100% Cloud Render en Google Colab GPU T4)
- **Producción y Renderizado Automatizado en la Nube (`scripts/cloud/`, `scripts/render/`):**
  - Desarrollado el pipeline de renderizado 100% en la nube a través de Google Colab CLI (`colab.exe`) con aceleración GPU Tesla T4, garantizando cero carga de CPU/RAM en la máquina local.
  - Generado el empaquetador ligero `package_short_market_vs_trader_bundle.zip` (5.33 MB, 49 archivos) que transfiere a la nube el escenario HTML, logos, tipografías y audios sin dependencias pesadas locales.
  - Ejecución remota automatizada mediante `remote_runner_short_market_vs_trader.py` con Playwright headless (Chromium 60 FPS determinista), entorno virtual Xvfb y codificación con FFmpeg.
- **Entregables Bilingües Finales 9:16 (`content/deliverables/videos/`):**
  - `AsTrade_Short_MarketVsTrader_ES.mp4`: Video vertical en español (1080x1920, 60 FPS, 34.37s, 3.37 MB) con voz ultra-natural `es-MX-JorgeNeural` (+12% de velocidad), subtítulos dinámicos estilo karaoke por palabra, efectos de sonido sincronizados (golpes Kenney y campana de ring) y música de fondo con audio-ducking y normalización loudnorm (`I=-15`, `TP=-1.5`).
  - `AsTrade_Short_MarketVsTrader_EN.mp4`: Video vertical en inglés (1080x1920, 60 FPS, 34.54s, 3.32 MB) con voz nativa `en-US-ChristopherNeural` (+8% de velocidad) y paridad visual total.
  - Paquete de fotogramas de auditoría QA en `content/deliverables/videos/audit_frames/` verificando zonas seguras (safe zone 9:16: `x: 60..940px, y: 180..1310px`) y cero-blur visual (`filter: none !important`).
- **Concepto Creativo Viral "Market VS Trader" (`content/templates/short_market_vs_trader.html`):**
  - Adaptación del meme viral del mercado golpeando al trader novato ("New Account" en bucle), pasando de la frustración al dominio técnico gracias a los 4 pilares de AsTrade:
    1. Control de Drawdown y Reglas de Cuentas de Fondeo en Vivo.
    2. Calculadora de Lotaje Profesional con gestión de riesgo precisa.
    3. Trade Journal Analytics y detección de fugas emocionales.
    4. Laboratorio de Backtesting Pro para validar estrategias antes de arriesgar capital.
- **Suite de Auditoría y Verificación Fonética (`scripts/audit/`, `scripts/audio/`):**
  - Suite de pruebas fonéticas `short_mvt_phonetics.py` (11/11 tests PASS) que garantiza la pronunciación nativa de términos de trading en español (`tréider`, `tréiding`, `dróudaun`, `stóp-los`, `téik-prófit`, `bák-tésting`, `prófit-split`, `As Trade`).
  - Script de auditoría técnica `audit_short_market_vs_trader.py` validando resolución 1080x1920, 60 FPS, códecs H.264/AAC y ausencia de nombres de empresas de fondeo de terceros (marca blanca estricta).

---

## [v3.9.26] - 2026-11-24

### 📐 Reducción de Fuente en Aviso Mensual y Cache-Busting de Estilos
- **Ajuste Tipográfico del Aviso Promocional Mensual (`css/styles.css`, `index.html`, `en.html`):**
  - Reducido el tamaño de fuente de `.bf-monthly-note` a `9.5px` con `line-height: 1.3` y `margin-top: 3px`, añadiendo además clases utilitarias defensivas (`text-[9.5px] leading-[1.3]`) directamente sobre el contenedor en ambos idiomas para garantizar encaje perfecto tanto en vista de PC como en dispositivos móviles.
- **Invalidación Inmediata de Caché CSS (`index.html`, `en.html`, `_headers`):**
  - Incorporado el parámetro de versión `css/styles.css?v=3.9.26` en las páginas de aterrizaje en español e inglés para forzar a navegadores y nodos de Cloudflare CDN a descargar inmediatamente las reglas actualizadas de la baraja 3D y de `.bf-monthly-note`.
  - Reducido el `max-age` de `/css/*` y `/js/*` en `_headers` de `86400` s (24h) a `3600` s (1h) con `stale-while-revalidate=86400`.

---

## [v3.9.25] - 2026-11-24

### 🛡️ Auditoría Integral de Seguridad Pre-Lanzamiento y Endurecimiento Defensivo
- **Eliminación Total de Bypasses de Monetización y Pago en Cliente (`js/payments.js`, `app.html`):**
  - Deshabilitada la activación de suscripciones en cliente mediante manipulación de parámetros URL (`payment_success=true` / `order_status=paid`). La aplicación ahora limpia la URL de forma segura con `window.history.replaceState` y delega la verificación exclusivamente al backend mediante `apiFetchSubscription(user.id)`.
  - Eliminadas las herramientas de prueba, botones y simulaciones en cliente (`simulateTrialExpired`, `simulateRestoreTrial`, `simulateCryptoPaymentSuccess`, `simulateCardPaymentSuccess`).
  - Eliminadas las direcciones de prueba hardcodeadas de criptomonedas (TRC-20 / BEP-20 / Polygon) y referencias a claves API de comercios en el alcance de ventana (`window.ENV_NOWPAYMENTS_KEY`).
  - Restringido el modo de pagos a `'live'` de forma predeterminada para producción comercial.
- **Endurecimiento de Políticas de Base de Datos y Row Level Security (`supabase_schema.sql`):**
  - Sustituido el DDL destructivo `DROP TABLE IF EXISTS ... CASCADE;` por sentencias seguras e idempotentes `CREATE TABLE IF NOT EXISTS`.
  - Añadida restricción `UNIQUE` en la columna `user_id` de la tabla `public.subscriptions` para prevenir inconsistencias y condiciones de carrera en suscripciones.
  - Asegurada la función con privilegios elevados `public.handle_new_user()` configurando explícitamente `SET search_path = public` y revocando permisos de ejecución de roles públicos no confiables (`REVOKE EXECUTE FROM PUBLIC`).
  - Implementada la función de seguridad con privilegios `public.has_active_subscription(check_user_id)` con `search_path = public` fijado.
  - Optimizadas todas las cláusulas RLS envolviendo las llamadas de contexto en subconsultas escalares `(SELECT auth.uid())` para maximizar el rendimiento en PostgreSQL.
  - Separadas las políticas de lectura (`SELECT`) de las de modificación (`INSERT`, `UPDATE`, `DELETE`) en `trades` y `accounts`, aplicando estrictamente la verificación de suscripción activa o período de prueba vigente a nivel de base de datos antes de permitir cualquier mutación.
  - Endurecida la política de carga en el bucket de almacenamiento `trade-screenshots`, forzando que la ruta del archivo comience con el UUID autenticado del usuario `(name LIKE (SELECT auth.uid())::text || '/%')`.
- **Protección contra Cross-Site Scripting (XSS) y Sanitización del DOM (`js/app.js`, `calculadora/js/app.js`):**
  - Reemplazada la interpolación de cadenas en manejadores `onclick` de imágenes (`openLightbox('${src}')`) por el acceso directo a la propiedad del DOM `onclick="openLightbox(this.src)"` con atributos `src` sanitizados mediante `escapeGalleryHtml()`, eliminando vectores de inyección por comillas o payloads maliciosos.
  - Sanitizadas e indexadas de forma segura las variables de la tabla y galería de trades (`t.hora`, `t.par`, `t.sesion`, `formatTradeTrend(t.tendencia)`, etc.).
  - Corregida la calculadora de presets (`calculadora/js/app.js`) implementando `escapeCalcHtml()` y cambiando los atributos inline a selectores DOM seguros `data-group-name` con `this.getAttribute()`.
  - Añadida validación de tipo y restricción estricta de tamaño máximo (50 MB) en la rutina de importación de respaldos JSON (`importData`), mapeando y sanitizando cada cuenta individualmente antes de asignarla al estado global.
- **Cabeceras HTTP de Seguridad en Servidor (`_headers`):**
  - Configurada la cabecera `Strict-Transport-Security` (HSTS) con `max-age=31536000; includeSubDomains; preload`.
  - Implementada una directiva robusta de `Content-Security-Policy` (CSP) que restringe los orígenes de conexión y script autorizados (Supabase, Stripe, NOWPayments, APIs de tipos de cambio).
- **Suite de Pruebas y Herramientas Automatizadas de Auditoría Offline:**
  - Creado el informe maestro `SECURITY_AUDIT_REPORT.md` (24 vulnerabilidades categorizadas con matrices de riesgo CVSS v3.1).
  - Desarrollada la herramienta de análisis estático `scripts/offline_security_scanner.py` para auditorías recurrentes pre-despliegue con 0 dependencias externas.
  - Diseñado el conjunto de reglas Semgrep `semgrep_rules.yml` y la suite de pruebas pgTAP `tests/test_rls_subscriptions.sql` para validación de políticas PostgreSQL.

---

## [v3.9.24] - 2026-11-24

### 📐 Corrección de Desbordamiento en Tarjetas de Precios y Optimización Móvil
- **Eliminación Total del Desbordamiento en Tarjeta Mensual y Baraja 3D (`css/styles.css`):**
  - Calibrada la altura del viewport de tarjetas (`.pricing-stack-viewport`) a `470px` (y stage a `min-height: 505px;`) en todas las resoluciones (móvil, tablet y escritorio).
  - Rediseñado el aviso legal de renovación (`.bf-monthly-note`) a micro-pill tipográfico compacto (`font-size: 10px; line-height: 1.35; padding: 3px 6px; border-radius: 6px;`) con fondo y bordes armónicos para Modo Oscuro (`rgba(251, 191, 36, 0.08)`) y Modo Claro (`#fef3c7`).
  - Compactado el espaciado interno de las 4 tarjetas (`p-4 sm:p-5`, lista de beneficios `pt-2 mb-2 space-y-1 text-[11px] sm:text-xs`, botón `py-2 sm:py-2.5`, notas inferiores `text-[9.5px]`).
  - Todo el contenido (título, precio con descuento, aviso de renovación, beneficios, botón CTA, subtítulo "$0 hoy" y enlace de compra directa) queda 100% resguardado dentro del marco redondeado de la tarjeta con más de 17px de margen interior y 22.4px de separación limpia respecto a los puntos de navegación (`#pricing-stack-dots`).
- **Selector Segmentado de Pestañas Móvil-First (`index.html` & `en.html`):**
  - Ajustados los botones del selector segmentado superior con `flex-shrink: 0;` para prevenir compresión y corte de texto.
  - En móviles (`< sm`), las etiquetas de las 4 pestañas muestran limpiamente el nombre del plan (`Mensual`, `Trimestral`, `Semestral`, `Anual` / `Monthly`, `Quarterly`, `Semi-Annual`, `Annual`) con los badges de descuento desplegados en tablet y escritorio (`hidden sm:inline-flex`), garantizando que las 4 opciones encajen sin scroll ni cortes en pantallas de 360px a 375px.
- **Sincronización Bilingüe y Dual-Theme:**
  - Cambios aplicados simétricamente a la landing en español (`index.html`) y en inglés (`en.html`).
  - Verificado visual y programáticamente en Modo Oscuro y Modo Claro (`html.light`).

---

## [v3.9.23] - 2026-11-24

### 💰 Corrección de Balance Actual Opcional Vacío por Defecto y Cálculo Dinámico
- **Campo "Actual (Opcional)" Vacío por Defecto:**
  - Corregido `parseOptionalBalance` para tratar valores vacíos o menores/iguales a 0 como no informados (`null`).
  - Al abrir el modal de creación de cuenta (`openSessionModal`) o de edición (`editGroup`), el campo "Actual (Opcional)" permanece completamente vacío en lugar de precargarse con 0.
  - Al cambiar de cuenta en el dashboard (`enterGroup`), el campo `#dashboardBalanceActual` se muestra vacío (mostrando el placeholder `"Auto"`) cuando la cuenta no tiene un balance actual manual.
- **Cálculo Dinámico del Balance Efectivo y Rendimiento:**
  - En cuentas sin balance actual manual fijado, el balance efectivo se calcula automáticamente sumando el P&L neto de las operaciones cerradas (`Full TP`, `SL`, `Parcial`, etc.) al balance inicial configurado.
  - El indicador de KPI "Retorno Total" refleja fielmente el rendimiento positivo o real acumulado de las operaciones cerradas sin caer en porcentajes erróneos (como -97% o -100%) por asumir balance 0.
  - La gráfica "Evolución de la Cuenta ($)" finaliza de forma suave y continua en el balance acumulado real, eliminando la caída vertical artificial a $0.
  - Se mantiene la prioridad del usuario: si se introduce manualmente un balance actual positivo, dicho valor prevalece sobre la proyección dinámica automática.
- **Sincronización en la Nube y Migración Retroactiva (`js/cloud-storage.js` y `supabase_schema.sql`):**
  - Actualizado el esquema en Supabase para que las columnas `balance_actual` y `balance_actual_at` en `public.accounts` sean anulables (`DEFAULT NULL`), eliminando la coerción automática a 0.
  - Ajustadas las rutinas de carga y sincronización en la nube para mapear cuentas sin balance fijado a `null`.
  - Añadida rutina en `migrateLegacyBalanceActualDates()` para sanear de inmediato cuentas preexistentes en almacenamiento local que tuvieran balance 0 residual.

---

## [v3.9.22] - 2026-11-24

### 💳 Flujo Completo de Compra Directa desde Tarjetas de Precios y Redirección Checkout
- **Activación de Enlaces de Compra Directa en Landing Pages (`index.html` & `en.html`):**
  - Conectados todos los enlaces `"o comprar directamente con 20% OFF →"` / `"or purchase directly with 20% OFF →"` bajo cada tarjeta de precios (Mensual, Trimestral, Semestral y Anual) mediante la función `openDirectCheckout(periodKey)`.
  - Mantenida la diferenciación limpia con el botón principal `"Comenzar 7 Días con 20% OFF"` (`selectPlanAndRegister`), el cual permite registrarse para la prueba gratuita de $0 sin forzar checkout.
- **Distintivo Dinámico de Intención de Compra en Modal de Autenticación (`#auth-plan-intent-badge`):**
  - Inyectado un badge elegante y animado en la cabecera del modal de autenticación que comunica al usuario exactamente qué plan seleccionó (ej. *"Adquiriendo: Plan Trimestral — $56 USD (20% OFF)"*).
  - El distintivo persiste de forma inteligente al alternar entre las pestañas "Crear Cuenta" e "Iniciar Sesión" para no perder la intención de compra.
  - Al cerrar el modal o al interactuar con el registro estándar de 7 días gratis, el distintivo se oculta y la intención de compra directa se limpia automáticamente.
- **Apertura Automática del Modal de Pago en la Aplicación (`app.html` & `js/payments.js`):**
  - Implementado el parámetro URL `?open_checkout=[period]` y sincronización con `localStorage` (`direct_checkout_after_login`).
  - Al iniciar sesión o completar el registro tras hacer clic en compra directa (o si el usuario ya contaba con sesión activa), el sistema redirige instantáneamente a `app.html` y despliega de forma automática el modal de checkout (`#checkoutModal`) con el plan preseleccionado (Trimestral a $56 USD, Semestral a $108 USD, etc.) y los botones de pago listos para procesar la suscripción.
  - Corregida la condición de cierre forzado en `applyPaywallLockdown(false)` para evitar que descarte aperturas voluntarias de checkout en cuentas con prueba activa.
- **Verificación Integral Automatizada con Playwright:**
  - Validados al 100% los flujos en español e inglés, la preservación del badge de intención entre pestañas, la limpieza en el flujo de prueba gratuita y la auto-apertura del checkout modal en `app.html` con precio y período exactos.

---

## [v3.9.21] - 2026-11-23

### 🌐 Configuración de Dominio Oficial astradehub.com, Cloudflare Pages y Correo de Soporte Corporativo
- **Soporte de Dominio y Producción en Cloudflare Pages:**
  - Creado archivo `CNAME` apuntando al dominio raíz `astradehub.com`.
  - Creado archivo de configuración `_headers` con políticas de seguridad avanzadas (`X-Frame-Options: SAMEORIGIN`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: strict-origin-when-cross-origin`, `Permissions-Policy`) y directivas de caché optimizadas para Cloudflare Edge (revalidación inmediata para documentos HTML y caché eficiente con `stale-while-revalidate` para assets CSS, JS y multimedia).
- **Indexación, Canonicidad y SEO Internacional:**
  - Creado `robots.txt` permitiendo rastreo público completo y referenciando el mapa del sitio oficial.
  - Creado `sitemap.xml` con soporte bilingüe (`hreflang` para `es`, `en` y `x-default`) para `/`, `/en.html` y `/calculadora/`.
  - Inyectadas meta-etiquetas canónicas, meta-descripciones profesionales, etiquetas Open Graph (Facebook/LinkedIn) y Twitter Cards en `index.html` y `en.html` con base en `https://astradehub.com/`.
- **Identidad de Marca y Correo Oficial de Soporte:**
  - Actualizado el canal de soporte y dudas legales en las landing pages a `soporte@astradehub.com` (`index.html` y `en.html`).
  - Actualizada la barra simulada de navegación en el showcase interactivo a `app.astradehub.com`.

---

## [v3.9.20] - 2026-11-23

### 🔐 Remoción Completa de Google OAuth y Modales de Autenticación 100% Directos
- **Limpieza de Modales de Inicio de Sesión y Registro (`index.html` & `en.html`):**
  - Eliminados por completo los botones de autenticación con Google (*"Continuar con Google"* / *"Continue with Google"* y *"Registrarse con Google"* / *"Sign up with Google"*) en las vistas `#auth-view-login` y `#auth-view-register`.
  - Removidos los divisores intermedios (*"o con tu correo"* / *"or with email"*), permitiendo que los usuarios accedan de forma directa, ágil y limpia a los campos de correo y contraseña.
  - Eliminada la función JavaScript `handleGoogleSignIn()` en ambos idiomas.
- **Depuración de Estilos CSS (`css/styles.css`):**
  - Removidas las clases huérfanas `.btn-google-auth`, `html.light .btn-google-auth` y sus variantes `:hover`.
  - Removidas las clases de divisores `.auth-divider-line` y `.auth-divider-text`.
- **Desacoplamiento en Cliente Supabase y Aplicación (`js/supabase-client.js` & `app.html`):**
  - Eliminadas las funciones `apiSignInWithGoogle()` y `apiHandleOAuthCallback()` de `js/supabase-client.js`, eliminando código muerto y dependencias no utilizadas en el frontend.
  - Removida la rutina de resolución de OAuth callback en el listener `DOMContentLoaded` de `app.html`.
- **Verificación Automatizada Dual-Theme & Bilingüe (Playwright):**
  - Verificados los modales de login y registro en español e inglés, en modo oscuro y claro, confirmando la ausencia total de botones de terceros o divisores y el funcionamiento perfecto del formulario.

---

## [v3.9.19] - 2026-11-22

### 🎬 Producción Promo Evergreen Estilo Referencia (TikTok & Instagram Reels) y Renderizado 100% Cloud
- **Producción Audiovisual Evergreen Bilingüe (2 Videos Finales a 60 FPS):**
  - **Replicación Exacta del Estilo Visual de Referencia ([YouTube Short hnh6Vc-R570](https://www.youtube.com/shorts/hnh6Vc-R570)):**
    - Fondo técnico ultra-limpio con cuadrícula milimetrada matemática fintech (36x36px).
    - Tipografía geométrica gruesa *Plus Jakarta Sans* en tercio superior con **efecto karaoke sincronizado palabra por palabra** (palabras habladas en negro profundo `#0f172a`, palabras en espera en gris suave `#94a3b8`).
    - Badges dinámicos tipo píldora (`.pill-badge`) en palabras clave: azul, verde esmeralda, naranja y rojo carmín.
    - Componentes vectoriales 2.5D: Caja fuerte de prop firm con estantes y fajos de billetes, tarjeta 50K flotante con chip metálico dorado y alerta de cuenta quemada, matriz de 100 celdas (10x10) para consistencia estadística, calculadora interactiva con selector de grupos de setups y gráfico de drawdown con suelo fijo.
  - **Enfoque Narrativo Evergreen / A Largo Plazo (Cero referencias a Black Friday ni lanzamientos puntuales):**
    - **Hook (0-13s):** El 90% de los traders quema cuentas por un error de cálculo mental de 3 segundos bajo presión.
    - **Duelo A vs B (13-27s):** Trader manual (calculadora web lenta, 45 segundos perdidos, sobreapalancamiento) vs Trader con AsTrade (grupos organizados, cálculo instantáneo de 0.8s, 1% de riesgo exacto).
    - **Calculadora con Setups en Grupo (27-42s):** Demostración interactiva de setups preconfigurados, stop loss en pips y lotaje exacto milimétrico de 1.33 lotes con riesgo blindado.
    - **Bitácora Multicuenta y Drawdown (42-58s):** Separación real de capital propio vs cuentas de fondeo, matriz de 84/100 trades en regla y control de drawdown en tiempo real.
    - **Filosofía y CTA Atemporal (58-75s):** *"Menos adivinar y más matemática. Entra en astradehub.com y empieza tu prueba gratuita"*.
- **Síntesis de Audio Neuronal y Manifiesto de Marcas de Tiempo:**
  - **Español (`es-MX-JorgeNeural`):** Locución calibrada a +12% con normalización fonética estricta (`to_phonetic_spanish()`: *tréiders*, *tréiding*, *sétaps*, *As Trade*, *estóp los*, *dróudaun*). Duración: 75.23 segundos.
  - **Inglés (`en-US-ChristopherNeural`):** Locución institucional a +7% de velocidad. Duración: 77.18 segundos.
  - Manifiesto JSON estructurado (`scratch/promo_evergreen/audio/manifest_promo_evergreen.json`) con marcas de tiempo relativas por palabra para el motor de subtítulos.
- **Plantilla HTML5 / CSS / GSAP Motion Graphics:**
  - Creada en `content/templates/promo_evergreen_style.html` con resolución vertical 1080x1920 (9:16).
  - Incluye hook determinista `window.seekTime(seconds)` para grabación cuadro por cuadro en Chromium.
- **Pipeline Cloud 100% en Google Colab con GPU Tesla T4:**
  - Empaquetado automático en `astrade_promo_evergreen_bundle.zip` (5.82 MB).
  - Aprovisionamiento, subida y ejecución remota con `colab.exe` (0% carga de CPU/GPU local).
  - Multiplexado en FFmpeg con audio ducking (-20dB música ambiental bajo voz principal).
- **Entregables Finales:**
  - `content/deliverables/videos/AsTrade_Promo_Evergreen_ES.mp4` (75s, 1080x1920 @ 60 FPS).
  - `content/deliverables/videos/AsTrade_Promo_Evergreen_EN.mp4` (77s, 1080x1920 @ 60 FPS).
- **Auditoría DOM y Fotogramas Visuales:**
  - 5/5 aserciones superadas con veredicto `VICTORY CONFIRMED`.
  - Fotogramas de auditoría almacenados en `content/audit_frames/promo_evergreen/`.

---

## [v3.9.18] - 2026-11-22

### 🔗 Corrección del Enlace Oficial de Instagram en Footer de la Plataforma
- **Actualización de Enlace Social (`index.html` & `en.html`):**
  - Actualizada la URL del perfil oficial de Instagram en la sección de canales y comunidad oficial del pie de página a `https://www.instagram.com/journalprotrading/` (reemplazando la dirección anterior).
  - Localizado el encabezado descriptivo en `en.html` a *"Official Channels & Community:"*.

---

## [v3.9.17] - 2026-11-22

### 🎬 Producción Audiovisual Bilingüe, Renderizado Cloud en GPU y Motor de Auditoría Visual — Promos #2, #3 y #4 (TikTok, Reels & Shorts)
- **Producción Integral de Nuevas Promociones Audiovisuales (6 Videos Finales):**
  - **Promo #2 — Calculadora de Lotaje & Gestión de Riesgo (`AsTrade_Promo_02_{ES,EN}_Motion.mp4`):**
    - Enfoque en velocidad de cálculo instantánea (0.01s), gestión estricta de riesgo ante sobreapalancamiento y la ventaja de crear grupos con setups guardados para múltiples cuentas simultáneas.
  - **Promo #3 — Bitácora Multicuenta, Metas de Fondeo & Capital Real (`AsTrade_Promo_03_{ES,EN}_Motion.mp4`):**
    - Foco en la eliminación del caos de hojas de cálculo, panel unificado con aislamiento de cuentas reales vs cuentas de evaluación/fondeo y protección en tiempo real del colchón de drawdown.
  - **Promo #4 — Ecosistema Integral AsTrade (All-in-One Suite) (`AsTrade_Promo_04_{ES,EN}_Motion.mp4`):**
    - Foco en la suite unificada frente a herramientas fragmentadas: cálculo de riesgo, bitácora visual antes/después, auditoría de sesiones y control de drawdown de nivel institucional.
- **Síntesis de Audio Bilingüe y Estándar Fonético Institucional:**
  - **Locución en Español (`es-MX-JorgeNeural`):** Aplicación estricta de normalización fonética anglosajona mediante `to_phonetic_spanish()` (`traders` ➔ "tréiders", `trading` ➔ "tréiding", `setups` ➔ "sétaps", `AsTrade` ➔ "As Trade", `P&L` ➔ "Pé y Ele", `drawdown` ➔ "dróudaun", `Black Friday` ➔ "Black Fráidei", `hub` ➔ "jób").
  - **Locución en Inglés (`en-US-ChristopherNeural`):** Síntesis a velocidad calibrada (+5%) para mantener cadencia comercial ejecutiva.
  - Generación de pistas maestras bilingües con silencios inter-escena de 0.45s y estructuración de manifiestos JSON (`manifest_promo_02.json`, `manifest_promo_03.json`, `manifest_promo_04.json`) con duraciones entre 35 y 42 segundos.
- **Plantillas HTML5 Motion Graphics 2D Mobile-First (1080x1920 @ 60 FPS):**
  - Arquitectura visual vertical 9:16 móvil optimizada para visualización nítida en smartphones:
    - **Títulos y titulares principales:** Escalados a **76px** (`text-7xl font-black font-heading`, >= 74px).
    - **Cifras de P&L y métricas clave:** Escaladas a **92px y 112px** (`text-8xl` y `text-9xl font-black`, >= 88px).
    - **Textos secundarios, etiquetas y badges:** Calibrados a un mínimo de **40px** (`text-4xl`, `text-3xl` configurado a 40px, >= 40px).
    - **Transiciones Snap Cut ultra-rápidas:** Transiciones de 0.16s sin desvanecimientos lentos ni superposiciones de texto ("ghosting").
    - **Isotipo/Monograma SVG Oficial:** Incorporación del monograma vectorial con gradiente esmeralda institucional (`#app_astrade_grad`: `#059669`, `#10b981`, `#34d399`) y dimensiones fijas en cabecera.
    - **Llamado a la acción comercial:** Presentación oficial del Gran Lanzamiento el 30 de Noviembre a las 21:00 CET con 20% OFF por Black Friday hasta el 6 de Diciembre en `astradehub.com`.
- **Pipeline de Renderizado 100% Cloud en Google Colab con GPU NVIDIA Tesla T4:**
  - Automatización del empaquetado de paquetes livianos (`astrade_promo0{2,3,4}_bundle.zip` < 15 MB) y ejecución remota headless en máquina virtual con GPU Tesla T4 vía CLI `colab.exe`.
  - Películas renderizadas a 60 FPS con Playwright Chromium y compiladas con audio ducking en FFmpeg sin consumir CPU ni GPU local (0% de carga de hardware local).
  - Descarga y verificación de los 6 entregables en `content/deliverables/videos/`.
- **Motor Determinista de Auditoría Visual Automatizada (`scripts/audit_promos.py`):**
  - **Pass 1 (Auditoría DOM & Geometría vía Playwright):** Inspecciona de forma automatizada las 3 plantillas en ambos idiomas (6 permutaciones, 24 escenas). Comprueba programáticamente: titulares >= 74px, cifras de P&L >= 88px, textos secundarios >= 40px, contención de cajas sin desborde horizontal (`scrollWidth <= clientWidth`), cero solapamiento de cajas delimitadoras y validez del monograma SVG (116/116 comprobaciones exitosas).
  - **Pass 2 (Extracción de Fotogramas & Auditoría de Píxeles vía FFmpeg + Pillow):** Extrae 24 fotogramas clave de alta resolución en `content/audit_frames/`, validando resolución 1080x1920, límites de luminancia media (15 < lum < 160) y presencia de píxeles con el gradiente esmeralda institucional (24/24 fotogramas superados al 100%).

---

## [v3.9.16] - 2026-11-21

### 🎙️ Normalización Fonética de Trading Institucional en Español — Promo #1 (TikTok & Reels)
- **Adopción Rigurosa del Estándar Fonético de Tutoriales (`to_phonetic_spanish`):**
  - Implementado el transformador de expresiones regulares en `scripts/audio/generate_promo_01_audio.py` para la voz neuronal `es-MX-JorgeNeural`.
  - **Términos de Trading con Dicción Anglosajona:** `traders` ➔ `tréiders`, `trading` ➔ `tréiding`, `trades` ➔ `tréids`, `setups` ➔ `sétaps`.
  - **Identidad Institucional y Métricas:** `AsTrade` ➔ `As Trade` (pausa institucional nítida y cadencia clara), `P and L` / `P&L` ➔ `Pé y Ele`, `Black Friday` ➔ `Black Fráidei`.
  - **Incorporación de Trading en el Hook:** Se enriqueció la primera frase (*"Pensabas que tu estrategia de trading no funcionaba..."*) para enunciar el término clave con dicción técnica impecable desde el primer segundo.
- **Sincronización de Línea de Tiempo y Renderizado 100% Cloud (Google Colab GPU T4):**
  - Regenerada la pista maestra `promo_01_es_master_voice.mp3` (35.41s) y actualizado `manifest_promo_01.json`.
  - Recalibrados los puntos de transición de escena en `content/templates/promo_video_01_launch.html` (`scenesTimeline`: Hook `0.0s`, Leak `6.38s`, Calendar `13.69s`, CTA `24.73s`, duración total `35.41s`).
  - Filmación headless fluida y ensamble con audio ducking ejecutados 100% en la nube sin consumo de CPU ni GPU local.

---

## [v3.9.15] - 2026-11-21

### ⚡ Tipografía Maximizada Mobile-First, Transición Snap Limpia y Enfoque Exclusivo en Motion Graphics — Promo #1 (TikTok & Reels)
- **Tipografía Maximizada Mobile-First (Legibilidad Instantánea en Smartphones):**
  - **Aumento General de Escala:** Incrementado el tamaño de todos los textos para llenar la pantalla vertical (9:16) con presencia masiva y claridad absoluta en pantallas de smartphone.
  - **Titulares y P&L Contundentes:** Títulos principales escalados a **74px–78px** (`text-7xl font-black`) y cifras de P&L a **88px–92px** (`text-8xl font-black`), garantizando impacto visual inmediato en el feed rápido de TikTok e Instagram Reels.
  - **Descripciones y Notas Robustas:** Textos explicativos, cápsulas de verdad y notas secundarias escalados a **42px–46px** (`text-4xl`), erradicando cualquier letra chica o difícil de leer.
  - **Cuadrícula de Calendario Calibrada:** Cifras de ganancia diaria calibradas a **38px** (`text-[38px] tracking-tighter`) con padding optimizado, asegurando presencia visual contundente sin truncamiento ni desbordes.
  - **Llamado a la Acción (CTA) Masivo:** Enlace del dominio `astradehub.com` elevado a **76px**, botón principal a **64px** con resplandor esmeralda y fecha de lanzamiento a **52px**.
- **Transición Snap Cut Ultra-Rápida (0.16s — Cero Fantasmas / Cero Sensación de Render Lento):**
  - Eliminado por completo el desvanecimiento cruzado lento (cross-fade de 0.4s) que generaba superposición de texto semitransparente ("ghosting" / doble exposición) percibido como error de renderizado.
  - Implementado cambio instantáneo con micro-escala (`scale: 0.97` a `1.0` en 0.16s) y corte limpio de opacidad, logrando transiciones firmes, ultra-nítidas y enérgicas a 60 FPS.
- **Enfoque Exclusivo en Motion Graphics 2D:**
  - Poda completa del clip híbrido experimental de IA (`Cinematic_AI.mp4`), concentrando el 100% de los entregables y el pipeline de renderizado en las versiones Motion Graphics puras (`AsTrade_Promo_01_ES_Motion.mp4` y `AsTrade_Promo_01_EN_Motion.mp4` + sincronización a 60 FPS).
- **Pipeline de Renderizado 100% Cloud en Google Colab con GPU T4:**
  - Grabación headless con Playwright Chromium y compilación con audio ducking en FFmpeg sin consumo de CPU ni GPU local (`run_colab_render_promo_01.py`).
  - Auditoría de cuadros en `promo_01_audit_frames/` verificando la legibilidad óptima de los textos y la ausencia de desbordes.

---

## [v3.9.14] - 2026-11-21

### 🎯 Tipografía Equilibrada Mobile-First y Transición 2D Ejecutiva — Promo #1 (TikTok & Reels)
- **Armonización Tipográfica Mobile-First (Cero Disparidad & Sin Textos Pequeños):**
  - **Cierre de Brecha de Disparidad:** Se redujo la dispersión extrema entre tamaños (antiguamente 20px vs 96px) estableciendo una jerarquía uniforme de **32px a 72px** donde cada elemento complementario tiene presencia sólida y legible.
  - **Subida Masiva de Textos Explicativos:** Descripciones narrativas, notas al pie y cápsulas de verdad elevadas a **38px – 42px** (+70% a +100% de tamaño), eliminando cualquier apariencia de "letra pequeña".
  - **Métricas Clave de P&L:** Calibradas a **72px** (`text-7xl font-black`), manteniendo máxima contundencia visual sin opacar el contenido ni desbordar los contenedores.
  - **Optimización de Cajas de Calendario:** Tamaño de ganancias diarias ajustado a **34px** (`text-[34px] tracking-tighter`) y contenedor con espaciado interno equilibrado, evitando el truncamiento de cifras de 7 caracteres (`+$1,150`, `+$1,420`).
- **Eliminación Total de Animación 3D y Transición 2D Pura:**
  - **Eliminación de Distorsiones 3D:** Suprimidas todas las propiedades de perspectiva (`perspective: 1600px`), transformaciones tridimensionales (`transform-style: preserve-3d`) y rotaciones angulares (`rotateX`, `rotateY`, `translateZ`).
  - **Transición 2D Ejecutiva y Limpia:** Implementado *cross-dissolve* suave (`opacity`) con sutil deslizamiento vertical (`y: 20px`), logrando que las tarjetas se mantengan 100% planas, verticales, centradas y sin artefactos de captura en video a 60 FPS.
- **Pipeline de Renderizado 100% Cloud en Google Colab con GPU T4:**
  - Grabación headless fluida con Playwright Chromium y compilación con audio ducking en FFmpeg sin uso de CPU ni GPU local (`run_colab_render_promo_01.py`).
  - Generación y descarga de los 6 entregables en `content/deliverables/videos/`.
  - Auditoría de calidad cuadro a cuadro en `promo_01_audit_frames/` verificando el cumplimiento de todas las pautas de diseño.

---

## [v3.9.13] - 2026-11-21

### 🚀 Tipografía Ultra-Móvil y Transiciones Cinemáticas 3D — Videos Promocionales TikTok & Reels
- **Tipografía Gigante Mobile-First para Smartphones (`content/templates/promo_video_01_launch.html`):**
  - **Titulares principales:** Escaldos a 74px–84px (`Montserrat Black 900`) con resplandor sutil para lectura instantánea en pantallas de 6 pulgadas.
  - **Cifras clave de P&L (`+$3,450`, `-$2,800`, `+$12,850`):** Aumentadas a 88px–96px (`JetBrains Mono ExtraBold`), con contraste máximo sobre fondos oscuros.
  - **Cápsulas de verdad y descripciones:** Escaldadas a 42px–50px en píldoras de alto contraste, eliminando cualquier texto menor a 32px en toda la pantalla.
  - **Cuadrícula de Calendario Diaria:** Rediseñada con tarjetas amplias para los 5 días de la semana y cifras de ganancia diaria (`+$620`, `+$1,150`, `+$890`, `+$1,420`, `+$750`) en fuentes masivas.
- **Transiciones Cinemáticas Tridimensionales y Profundidad 3D:**
  - Incorporada perspectiva real (`perspective: 1500px`) con transformaciones tridimensionales en GSAP (`translateZ: -300px`, `rotateX: ±8deg`, `rotateY: ±6deg`, `scale: 1.05`).
  - Solucionado el problema de aplanamiento de apilamiento (*stacking context flattening*) en Chromium mediante posicionamiento absoluto de tarjetas (`inset: 0; margin: auto`) y control dinámico de `zIndex` (1 para saliente, 10 para entrante).
  - Micro-movimiento continuo (*ambient floating parallax*) en los orbes de luz ambiental esmeralda, cian y carmesí.
  - Trazado dinámico de curva de equidad en SVG (`strokeDashoffset`) y barrido de luz especular continuo en el botón CTA.
- **Pipeline de Renderizado 100% Cloud en Google Colab con GPU T4:**
  - Ejecución remota sin consumo de CPU ni GPU local (`run_colab_render_promo_01.py`).
  - Descarga y verificación de los 6 entregables a 60 FPS en `content/deliverables/videos/`.
  - Auditoría cuadro a cuadro en `promo_01_audit_frames/` certificando la perfección visual en español e inglés.

---

## [v3.9.12] - 2026-11-21

### 💎 Excelencia Visual y Tipografía Móvil — Videos Promocionales TikTok & Reels (Revisión Maestra)
- **Restauración del Logotipo Oficial de AsTrade (`content/templates/promo_video_01_launch.html`):**
  - Inyectado el vector SVG original y auténtico de la plataforma (`app.html`), con degradado institucional esmeralda (`#059669` ➔ `#10b981` ➔ `#34d399`), marco con iluminación perimetral y monograma estilizado, eliminando el isotipo triangular genérico temporal.
- **Erradicación Total de Subtítulos Karaoke:**
  - Suprimida la caja inferior de subtítulos animados tipo karaoke con palabras parpadeantes en amarillo neón, otorgando una imagen sobria, ejecutiva e institucional (estética fintech estilo Stripe / Linear / Apple).
- **Tipografía Gigante Mobile-First para Smartphones:**
  - Rediseño y escalado masivo de los contenedores de escena (`w-[1000px]`, `min-h-[1420px]`):
    - **Titulares principales:** Escaldos a `text-6xl` (64px) con `Montserrat Black`.
    - **Métricas y P&L (+3,450 USD / -2,800 USD):** Escaldos a `text-6xl` con `JetBrains Mono`.
    - **Explicaciones narrativas:** Integradas de forma limpia en tarjetas secundarias a `text-3xl` / `text-2xl` legibles a primera vista en pantallas de 6 pulgadas.
    - **Grid del Calendario:** Escalamiento de cajas diarias (10 a 14 Noviembre) con números nítidos y badges de porcentaje de win rate.
- **Pipeline de Generación Dual en Google Colab (`render_promo_01.py` & `run_colab_render_promo_01.py`):**
  - Producción y exportación de ambas opciones a 60 FPS:
    1. **Versión A (Motion Graphics Refinado):** `AsTrade_Promo_01_ES_Motion.mp4` y `AsTrade_Promo_01_EN_Motion.mp4`.
    2. **Versión B (Híbrido Cinemático):** `AsTrade_Promo_01_ES_Cinematic_AI.mp4` y `AsTrade_Promo_01_EN_Cinematic_AI.mp4`.
  - Mantenimiento de compatibilidad con enlaces anteriores (`AsTrade_Promo_01_ES_60fps.mp4` y `EN_60fps.mp4`).

---

## [v3.9.11] - 2026-11-21

### 📱 Videos Promocionales Virales para TikTok e Instagram Reels (Promo #1: Lanzamiento & Black Friday)
- **Pipeline de Producción 100% Cloud Render en Google Colab (GPU NVIDIA T4):**
  - Desarrollado el orquestador `scripts/cloud/run_colab_render_promo_01.py` y runner remoto `scripts/cloud/remote_runner_promo_01.py` para filmación headless con Playwright Chromium y compilación en FFmpeg a 60 FPS sin consumo de CPU ni GPU local en computadoras de bajos recursos.
  - Paquete de despliegue ultra compacto `astrade_promo01_bundle.zip` (4.85 MB) para aprovisionamiento y renderizado en menos de 6 minutos en la nube.
- **Plantilla Dinámica Vertical 9:16 Bilingüe (`content/templates/promo_video_01_launch.html`):**
  - Resolución 1080x1920 optimizada para TikTok, Instagram Reels y YouTube Shorts con diseño *Zero-Blur*, física elástica *spring* de GSAP, gráficos de crecimiento de capital auditado SVG y contadores en tiempo real.
  - Sistema de subtítulos *karaoke* de alta retención palabra por palabra con resaltado neón esmeralda y ámbar.
  - Soporte bilingüe automático mediante query param (`?lang=es` / `?lang=en`).
- **Entregables Finales Generados y Verificados (`content/deliverables/videos/`):**
  - **`AsTrade_Promo_01_ES_60fps.mp4` (34.47s, 3.20 MB):** Versión en Español narrada por `JorgeNeural`, enfocada en la fuga de capital por sesiones (Londres vs Nueva York) y el uso del Calendario de Rendimiento.
  - **`AsTrade_Promo_01_EN_60fps.mp4` (36.41s, 3.15 MB):** Versión en Inglés narrada por `ChristopherNeural` adaptada para el mercado global de traders.
- **Kit de Publicación y Copywriting para Redes Sociales (`content/deliverables/copies/promo_01_social_media_kit.md`):**
  - Guiones completos, copys de alta conversión para TikTok y Reels con llamados a la acción hacia `astradehub.com` y hashtags virales segmentados (#tradingjournal, #propfirm, #blackfridaytrading).

---

## [v3.9.10] - 2026-11-21

### 🚀 Cuenta Regresiva de 2 Fases (Pre-Lanzamiento y Ofertas) y Experiencia de Prueba (Trial Rollover UX)
- **Cuenta Regresiva Automatizada de 2 Fases (`index.html` & `en.html`):**
  - **Fase 1 (Pre-Lanzamiento):** Cuenta regresiva en vivo hasta el stream en directo de lanzamiento oficial del **30 de Noviembre de 2026 a las 21:00 CET** (Hora España, UTC+1). La barra superior muestra badge animado `Lanzamiento` / `Launch` y texto explicativo del inicio de las ofertas de Black Friday (20% OFF).
  - **Fase 2 (Ofertas Activas):** Transición automática e instantánea al llegar el 30/11 21:00 CET, iniciando la cuenta regresiva hacia el cierre de las ofertas el **6 de Diciembre de 2026 a las 23:59:59 CET** con badge `Black Friday`.
  - Al expirar la campaña el 6 de Diciembre, la barra muestra el mensaje de campaña finalizada con enlace para explorar planes estándar.
- **Acumulación y Protección de Días Restantes de Prueba (Trial Days Rollover) (`js/payments.js`):**
  - Resuelto el dilema de experiencia de usuario para traders que se registran durante la promoción: si un usuario en período de prueba gratuito (7 días) decide adquirir una membresía con 20% OFF antes de que venza su trial, **los días restantes de prueba no se pierden**, sino que se suman automáticamente a la duración de su suscripción de pago (`now + remainingTrialMs + planDurationMs`).
  - El sistema registra `bonus_trial_days` y `active_trial_until` en la base de datos y en sesión local, garantizando que el usuario aproveche al 100% sus 7 días de regalo sin penalización por comprar con descuento anticipadamente.
- **Banner Promocional In-App para Usuarios en Prueba (`app.html`, `js/payments.js` & `css/styles.css`):**
  - Implementado `#app-promo-banner` en la cabecera interactiva de `app.html` exclusivo para usuarios con período de prueba activo.
  - **Modo Normal (Fase 1 y Fase 2):** Informa de los descuentos de lanzamiento del 20% OFF y aclara que los días de prueba no se pierden al suscribirse.
  - **Modo Urgente de Últimas Horas (`.app-promo-urgent`):** Durante el último día de la campaña (6 de Diciembre), el banner conmuta automáticamente a estilo ámbar de alta visibilidad alertando del vencimiento de las ofertas a medianoche.
  - Incluye botón de descarte rápido con persistencia de 24 horas en `localStorage`.
- **Acceso a Compra Directa desde Landing Page (`index.html` & `en.html`):**
  - Añadido enlace secundario `.bf-direct-buy-link` (*"o comprar directamente con 20% OFF"* / *"or buy directly with 20% OFF"*) en las 4 tarjetas de precios.
  - Permite a usuarios nuevos o existentes saltar el trial o completar la compra de inmediato. Si el usuario aún no ha iniciado sesión, guarda el plan seleccionado y despliega automáticamente el checkout modal al registrarse o iniciar sesión.
- **Ajustes de Contraste y Accesibilidad Dual-Theme (`css/styles.css`):**
  - Añadidas reglas específicas para `.app-promo-banner`, `.app-promo-urgent` y `.bf-direct-buy-link` con colores adaptados a Tema Oscuro y Tema Claro (`html.light`).

---

## [v3.9.9] - 2026-11-21

### 🔥 Campaña de Lanzamiento Oficial y Ofertas de Black Friday (20% OFF en Todos los Planes)
- **Barra de Anuncios Superior con Cuenta Regresiva en Vivo (`index.html`, `en.html` & `css/styles.css`):**
  - Implementada barra de anuncios destacada `#top-announcement-bar` con degradado esmeralda profundo y badge animado `Black Friday`.
  - Integrada cuenta regresiva interactiva en vivo (`.bf-timer-box`) con cajas monoespaciadas para días, horas, minutos y segundos, finalizando el 6 de Diciembre de 2026 a las 23:59:59 CET (Hora España, UTC+1).
  - Enlace directo con scroll suave a la sección `#precios`.
  - Estilos específicos de alto contraste para Tema Oscuro y Tema Claro (`html.light #top-announcement-bar`).
- **Sección de Precios con Descuentos de Lanzamiento (`index.html`, `en.html` & `css/styles.css`):**
  - Actualizados los precios regulares y de oferta en las 4 tarjetas de la sección `#precios` (3D Stack Card):
    - **Mensual:** De ~`$25 USD`~ a **`$20 USD`** (-20% OFF).
      - Incorporada nota regulatoria explícita: `* 20% OFF exclusivo en el 1er mes ($20.00/mes). Renovaciones posteriores al precio habitual de $25/mes.` / `* Promotional rate applies to 1st month ($20.00/mo). Subsequent renewals at regular $25/mo rate.`.
    - **Trimestral:** De ~`$70 USD`~ a **`$56 USD`** (-20% OFF).
      - Badge de ahorro congelado: `Ahorras $14 USD` (`$18.67/mes`).
    - **Semestral ⭐ (Más Popular):** De ~`$135 USD`~ a **`$108 USD`** (-20% OFF).
      - Badge de ahorro congelado: `Ahorras $27 USD` (`$18.00/mes`).
    - **Anual 🚀 (Mejor Valor):** De ~`$250 USD`~ a **`$200 USD`** (-20% OFF).
      - Badge de máximo ahorro congelado: `Ahorras $50 USD` (`$16.67/mes`).
  - Precios originales tachados (`.bf-original-price`) con perfecta visibilidad y contraste en modo oscuro y claro.
  - Botones de acción actualizados a: `Comenzar 7 Días con 20% OFF` / `Start 7-Day Trial with 20% OFF`.
  - Selector de pestañas segmentadas actualizado con etiquetas de oferta: `$20 (-20%)`, `$56 (-20%)`, `$108 (-20% ⭐)`, `$200 (-20% 🚀)`.
- **Motor de Pagos (`js/payments.js`):**
  - Sincronizados los importes promocionales en `PAYMENTS_CONFIG.pricing`: `month: 20`, `quarter: 56`, `semester: 108`, `year: 200` y descripciones comerciales actualizadas.
- **Hero Section (`index.html` & `en.html`):**
  - Actualizado el badge superior con ping animado indicando: `Black Friday 2026 · 20% OFF de Lanzamiento en Todos los Planes` / `Black Friday 2026 · 20% OFF Launch Deals on All Plans`.
- **Verificación Automatizada Dual-Theme:**
  - Verificado visualmente y mediante pruebas automatizadas Playwright en modo oscuro y modo claro en español e inglés, garantizando cero regresiones de contraste o maquetación.

---

## [v3.9.8] - 2026-11-21

### 🔒 Bloqueo Paywall Obligatorio por Vencimiento de Suscripción o Prueba (Lockdown Mode)
- **Fondo Atenuado y No Interactivo (`app.html`, `css/styles.css` & `js/payments.js`):**
  - Al iniciar sesión con prueba o suscripción vencida, `#app-main-content` recibe automáticamente la clase `.app-lockdown-dimmed` (`filter: blur(3px) brightness(0.35)` y `pointer-events: none`), mostrando la bitácora y cuentas atenuadas al fondo sin permitir clics sobre la aplicación.
  - Se añade `body.is-subscription-locked` para fijar el scroll de la página de fondo.
- **Paywall Central No Cerrable (`app.html` & `js/payments.js`):**
  - Se despliega `#checkoutModal` como paywall obligatorio centralizado en pantalla sin botón de cierre `X`.
  - Inhabilitado el cierre por clic en el fondo y cancelada la propagación de la tecla `Escape`.
  - Encabezados dinámicos bilingües: *"Tu Período de Prueba ha Finalizado"* / *"Your Free Trial Has Ended"* y *"Tu Membresía Pro ha Vencido"* / *"Your Pro Membership Has Expired"*.
  - Añadido botón accesible de **Cerrar Sesión** (`#checkout-lockdown-actions`) en el modal para salir al login sin fricción.
- **Guardias de Seguridad en JavaScript (`js/app.js`):**
  - Implementada la función de comprobación de acceso `checkExpiredLockdownBlock()`.
  - Bloqueo estricto de navegación en `switchTab(tab)`: impide ingresar a Dashboard, Metas, Registro de Trades, Métricas, Rendimiento por Mes, Calendario y Galería.
  - Bloqueo de entrada de datos en `openTradeModal()`, `saveTrade()`, `openGlobalTradeModal()`, `openRealBalanceEntryModal()`, `openSessionModal()`, `saveSession()`, `openAccountGroupModal()` y `openPairManager()`.
  - Mensaje de aviso toast: *"Acceso bloqueado: renueva tu membresía Pro para acceder a esta función."*.
- **Internacionalización Bilingüe (`js/i18n.js` & `js/auth.js`):**
  - Nuevas claves en español e inglés para `paywall.*` y sincronización reactiva del badge de usuario en el navbar (`"Vencido"` / `"Expired"`).

---

## [v3.9.7] - 2026-11-21

### 💎 Flujo en 2 Pasos del Modal de Checkout (Cero Scroll Vertical)
- **Modal de Checkout Modular (`app.html`, `js/payments.js` & `js/i18n.js`):**
  - Reestructurado el modal `#checkoutModal` dividiendo su interfaz en dos fases independientes para eliminar por completo la necesidad de scroll vertical:
    - **Paso 1 (`#checkout-step-plans`):** Presenta el selector de períodos de suscripción (1, 3, 6, 12 meses), el desglose de precio y los botones de acción para cada pasarela de pago (Tarjeta / Stripe y Criptomonedas / NOWPayments).
    - **Paso 2 (`#checkout-step-payment`):** Al seleccionar un método de pago, el Paso 1 se oculta limpiamente y se despliega una barra de navegación con botón de retroceso `← Cambiar método / Volver` (`checkout.back_to_plans`), badge con resumen del plan activo (`#checkout-step2-plan-badge`, ej. `"12 Months · $249.00 USD"`) y el contenedor de pago exclusivo (sandbox de tarjeta Stripe o billeteras de USDT).
  - Los botones de cancelación y cierre reinician el modal al Paso 1 automáticamente.

### 🌐 Internacionalización Dinámica de Badges de Membresía y Período de Prueba
- **Badges de Navbar en Landing Page (`index.html`, `en.html` & `js/auth.js`):**
  - El badge `#nav-trial-badge` detecta de forma reactiva el idioma del usuario y la página activa (`en.html` vs `index.html` / `localStorage` / `document.documentElement.lang`).
  - En inglés muestra: `"Active Trial (X days)"` / `"Active Trial (1 day)"` y `"Pro Active"`.
  - En español muestra: `"Prueba Activa (X días)"` / `"Prueba Activa (1 día)"` y `"Pro Activo"`.
  - Vinculado al evento global `languageChanged` para actualización inmediata al alternar de idioma sin requerir recarga.
- **Badge de Usuario en la Aplicación (`app.html` & `js/app.js`):**
  - Sincronizado `#app-user-badge` en la inicialización y en el switch de idiomas para reflejar `"Trial: Xd"` / `"Pro Active"` en inglés y `"Prueba: Xd"` / `"Pro Activo"` en español.

---

## [v3.9.6] - 2026-11-20

### 🌐 Auditoría y Corrección de Tooltips de Reglas, Metas y Modal de Cuentas
- **Tooltips Dinámicos en Badges de Reglas de Cuenta (`js/app.js` & `js/i18n.js`):**
  - Los tooltips nativos (`title`) de los chips de reglas en las tarjetas de cuentas (`buildAccountRulesMiniHtml`) ahora se traducen reactivamente al idioma activo:
    - Regla de consistencia: `"Consistency rule: {0} (max limit {1}%)"` / `"Regla de consistencia: {0} (límite máx {1}%)"`.
    - Días mínimos de trading: `"Min trading days: {0} of {1} traded days"` / `"Días mínimos de trading: {0} de {1} días operados"`.
    - Días rentables: `"Profitable days: {0} of {1} days in profit"` / `"Días rentables: {0} de {1} días en beneficio"`.
    - Pérdida diaria máxima: `"Max daily loss: {0}% (limit {1}%)"` / `"Pérdida diaria máxima: {0}% (límite {1}%)"`.
- **Tooltips y Etiquetas de Balance Efectivo (`js/app.js` & `js/i18n.js`):**
  - Localizados los tooltips al pasar el cursor sobre el balance efectivo (`card.balance_no_informed_tip`, `card.balance_projected_tip`, `card.balance_last_close_tip`) y sus sufijos (`" · initial base"` / `" · base inicial"`, `" · projected"` / `" · proyectado"`).
- **Campos de Metas y Placeholders en Modal de Cuentas / Sesiones (`app.html` & `js/i18n.js`):**
  - Input de valor de meta (`inputAccountGoalValue`) provisto de placeholder traducido con `data-i18n-placeholder="modal_session.goal_value_ph"` (`"e.g. 150000"` / `"Ej: 150000"`).
  - Texto de ayuda de meta personalizada en cuenta real enlazado a `modal_session.custom_goal_help` (`"A custom goal: progress and distance to completion will be displayed."` / `"Una meta propia: se mostrará el avance y cuánto falta para alcanzarla."`).
  - Textos de ayuda de reglas de retiro e instant funding localizados (`modal_session.withdraw_rules_help`, `modal_session.instant_funding_help`).
  - Inputs de porcentaje de objetivo (`inputAccountGoalTargetPct` y `inputPruebaTarget2`) provistos de `data-i18n-placeholder` (`"e.g. 8"` / `"Ej: 8"`, `"e.g. 5"` / `"Ej: 5"`).
  - Títulos de sección y opciones del modal traducidos dinámicamente: `"Optional account rules"` / `"Reglas opcionales de la cuenta"`, `"Free trading"` / `"Trading libre"`, `"Funding simulation"` / `"Simulación de fondeo"`, `"Challenge rules"` / `"Reglas del desafío"`.

### 🌐 Auditoría y Corrección Integral de Traducción, Títulos Duplicados y Modales
- **Componente Estilizado de Subida de Archivos en Modal de Operaciones (`app.html` & `js/app.js`):**
  - Reemplazado el control de archivos nativo del navegador (que renderizaba textos del sistema operativo como `"Elegir archivos"` y `"Ningún archivo seleccionado"`) por un componente visual desacoplado con botón estilizado (`"Choose Files"` / `"Elegir archivos"`) e indicador reactivo del estado de selección (`"No file chosen"` / `"Ningún archivo seleccionado"` y recuento de archivos seleccionados).
- **Abreviaturas y Encabezado del Calendario Diario (`app.html`):**
  - Enlazadas las abreviaturas de navegación lateral con `data-i18n="calendar.prev_short"` (`"Prev"` / `"Ant."`) y `data-i18n="calendar.next_short"` (`"Next"` / `"Sig."`).
  - Encabezado del filtro mensual localizado con `data-i18n="calendar.period"` (`"PERIOD"` / `"Periodo"`).
- **Reglas de Consistencia y Textos de Simulación de Fondeo (`app.html`, `js/app.js` & `js/i18n.js`):**
  - Casilla de verificación vinculada a `modal_session.consistency_rule` (`"Consistency Rule"` / `"Regla de consistencia"`).
  - Párrafo de aclaración técnica traducido: `"Drawdowns are calculated on the initial balance. Leave a drawdown blank to not apply it. Upon passing a phase, the balance resets to the base balance."` / `"Los drawdowns se calculan sobre el balance inicial. Deja un drawdown vacío para no aplicarlo. Al superar una fase, el balance vuelve al saldo base."`.
  - Botón de submit en creación dinamizado con `modal_session.btn_create` (`"Create"` / `"Crear"`).
- **Títulos y Acciones en Gestión de Pares (`js/app.js` & `js/i18n.js`):**
  - Título del modal dinamizado según el modo activo: `"Backtesting Pairs"` en backtesting y `"Live Account Pairs"` en cuentas reales.
  - Tooltip de eliminación de par traducido (`"Delete Pair"` / `"Eliminar Par"`).
- **Ayuda y Placeholders en Creación de Cuentas Reales (`app.html`, `js/app.js` & `js/i18n.js`):**
  - Placeholders traducidos: `"e.g. 100k Challenge"` y `"e.g. 102500"`.
  - Textos de ayuda de balance inicial y último cierre informado totalmente traducidos al inglés y español (`modal_session.help_initial` y `modal_session.help_current`).
- **Corrección de Duplicación en Título de Curva de Capital (`app.html` & `js/app.js`):**
  - Eliminado el nodo de texto fantasma adyacente al ícono del gráfico y desacoplada la manipulación de `chartIcon.nextSibling.textContent`.
  - Ahora se actualiza exclusivamente el span `#dashboard-chart-title`, eliminando definitivamente la duplicación visual (`"Equity Curve Growth ($) Equity Curve Growth ($)"` -> `"Equity Curve Growth ($)"`).
- **Filtro de Activos y Columnas del Diario de Trades (`js/app.js` & `js/i18n.js`):**
  - Desplegable de activos de la tabla localizado reactivamente: `"Todos los Activos"` en español y `"All Assets"` en inglés (`table.filter_all_pairs`), actualizado tanto al iniciar como al cambiar de idioma en caliente (`languageChanged`).
  - Celdas de tendencia y estado traducidas dinámicamente con formateadores institucionales: `"Favor"` a `"With Trend"`, `"Contra"` a `"Counter Trend"`, `"Parcial"` a `"Partial"`, `"Activa"` a `"Active"`, `"Cierre manual"` a `"Manual Close"`.
- **Galería Visual & Comentarios Técnicos (`js/app.js` & `js/i18n.js`):**
  - Secciones de análisis localizadas: `"Análisis ANTES"` / `"BEFORE Analysis"` y `"Análisis DESPUÉS"` / `"AFTER Analysis"`.
  - Editor interactivo de notas y comentarios bilingüe: `"Editar comentario"` / `"Edit Comment"`, `"Añadir comentario"` / `"Add Comment"`, `"Sin comentario todavía."` / `"No comments yet."`, y `"Escribe tu comentario..."` / `"Write your comment..."`.
  - Badges de tendencias en cabecera de las tarjetas de la galería sincronizados (`"Asia / Counter Trend"`).
- **Modal de Registro de Trades y Asistente de Lotaje (`app.html`, `js/app.js`, `js/i18n.js`):**
  - Encabezados de bloques de análisis traducidos: `"Captura y Análisis (ANTES)"` / `"Screenshot & Analysis (BEFORE)"` y `"Captura y Análisis (DESPUÉS)"` / `"Screenshot & Analysis (AFTER)"`.
  - Enlaces a gráficos: `"Link (Antes)"` / `"Link (Before)"` y `"Link (Después)"` / `"Link (After)"`.
  - Tecla rápida y texto de subida: `"Presiona Ctrl+V en la pantalla para pegar la captura"` / `"Press Ctrl+V anywhere to paste screenshot"`, `"Subir Captura(s)..."` / `"Upload Screenshot(s)..."`.
  - Botón universal de cancelación: incorporadas claves `"btn.cancel"` (`"Cancelar"` / `"Cancel"`) y `"btn.save"` (`"Guardar"` / `"Save"`), normalizando todos los modales de la aplicación.
  - Asistente de cálculo automático de lotaje totalmente bilingüe: `"Por cuenta"` / `"Per account"`, `"N/D"` / `"N/A"`, `"lotes"` / `"lots"`, `"Riesgo aprox."` / `"Approx. risk"`, `"No hay una especificación automática para este activo."` / `"No automatic specification for this asset."`, `"Ingresa el stop loss para calcular el tamaño."` / `"Enter stop loss to calculate lot size."`.
  - Placeholders de inputs de stop loss, take profit y notas técnicas sincronizados (`"e.g. 15"`, `"e.g. 60"`, `"Context, confluences, why you entered..."`).
- **Auditoría de Modales Secundarios y Pasarela de Membresía (`js/payments.js`, `app.html` & `js/i18n.js`):**
  - Modal de suscripción y checkout completamente reactivo: selector de períodos (`1 Month`, `3 Months`, `6 Months`, `12 Months`), etiquetas de precio y ciclo (`per 1 Month`, `per 3 Months`, `per 6 Months`, `per 12 Months`), ahorros y descuentos (`Save 7%`, `Save 10%`, `Save 17%`), botones de pasarela (`Pay with Card`, `Pay with Crypto`), simulación de sandbox (`Simulate Successful Payment`, `Simulate Transfer Confirmation`) y badge de entorno (`Sandbox Mode Active`).
  - Botón de retroceso del Tour interactivo localizado (`"Back"` / `"Anterior"`).
  - Placeholders globales de reglas y cuentas institucionalmente traducidos: `"Sin límite"` / `"No limit"` y `"Sin mínimo"` / `"No minimum"`.
  - Estados vacíos bilingües en cuadrícula de cuentas (`card.no_accounts`), selector de grupos (`groups.create_accounts_hint`) y tabla de diario (`table.empty`).

### 🌐 Localización Reactiva de Métricas Globales, Tabla de Balances, Guías, Pastilla de Sincronización y Tarjetas de Cuentas
- **Pastilla de Sincronización en la Nube Reactiva (`js/cloud-storage.js`):**
  - Desacoplado el paso de cadenas literales en español (`'Sincronizado'`, `'Sincronizando...'`, `'Error de sincronización'`) en las llamadas a `updateCloudSyncIndicator`.
  - Vinculación declarativa con `data-i18n` y `data-i18n-title`, permitiendo que el estado de sincronización refleje inmediatamente el idioma activo (`Synced` / `Sincronizado`, `Synced with cloud` / `Sincronizado con la nube`, `Syncing with cloud...` / `Sincronizando con la nube...`) tanto al cargar la app como al alternar el idioma en caliente sin recargar.
- **Selector de Modo en Barra Superior (`app.html`):**
  - Etiquetado de los botones de modo con `data-i18n="nav.mode_real"` y `data-i18n="nav.mode_backtesting"`, traduciendo con precisión `"Cuenta Real"` a `"Live Account"` y preservando la terminología técnica institucional.
- **Localización Completa de Tarjetas de Cuentas (`js/app.js` & `js/i18n.js`):**
  - Sub-etiquetas de objetivos y fases traducidas: `"Objetivo 8% · F1"` a `"Target 8% · P1"`, `"DD máx 10%"` a `"Max DD 10%"`, y `"usado"` a `"used"`.
  - Estados de cuentas fondeadas e instantáneas: `"Retirable"` traducido dinámicamente a `"Withdrawable"`.
  - Encabezado de chips de cumplimiento de reglas de evaluación: `"Reglas:"` traducido a `"Rules:"`.
- **Localización Completa de Descripciones y Tooltips del Menú Guía y Barra de Herramientas (`app.html`, `js/app.js`, `js/i18n.js`):**
  - Tooltips de navegación totalmente reactivos: Guía (`Guides & interactive help`), Calculadora (`Open Lot Size Calculator in new tab`), Suscripción (`View plans & subscription`), Sincronización en la nube (`Synced with cloud` / `Syncing with cloud...`) y Reinicio de entorno (`Reset Environment`).
  - Menú desplegable de Guía traducido al 100%: "Tour General" (`General Tour`), "Entrada y Post-Análisis" (`Entry & Post-Analysis`) y "Tutoriales en Video" (`Video Tutorials`) con descripciones operativas completas y enlaces oficiales a YouTube.
  - Pasos del tour guiado de formulario (`showFormStep`) y ciclo de vida de operaciones (`tradeLifecycleModal`) totalmente sincronizados con botones "Next", "Back", "Understood!" y "Done!".
  - Pastilla de usuario y suscripción en el Navbar traducida dinámicamente (`User: <email>`, `7-day Trial`, `Trial: <días>d`, `Read-Only`, `Pro Active`).
- **Badge Reactivo de Métricas Globales (`js/app.js`):**
  - Implementado enlace dinámico `data-i18n="tabs.global_metrics"` en `#active-account-name` y `data-i18n-title` en `#active-account-badge`.
  - El badge superior en la barra de pestañas responde instantáneamente a cambios de idioma en caliente (`Global Metrics` en inglés, `Métricas globales` en español), tanto en la vista de Dashboard/Métricas como en Seguimiento de Balances.
- **Localización Completa de Tabla de Balances Históricos (`js/app.js` & `js/i18n.js`):**
  - Encabezados de columnas traducidos bilingüemente: "Fecha" (`Date`) y "Acciones" (`Actions`).
  - Agrupadores de cuentas traducidos: "Sin grupo" (`Ungrouped`), "Total del grupo" (`Group Total`) y fallback "Grupo" (`Group`).
  - Mensajes de estado vacío y pistas operativas bilingües (`balance.no_records_hint`, `balance.empty`, `balance.partial_note`).
  - Tooltips de acciones traducidos: "Editar registro" (`Edit record`) y "Eliminar registro" (`Delete record`).
- **Cache-Busting de Recursos Estáticos (`app.html` & `calculadora/index.html`):**
  - Incorporado versionado dinámico (`?v=3.9.6`) en enlaces de estilos CSS (`css/styles.css?v=3.9.6`) y scripts de internacionalización (`js/i18n.js?v=3.9.6`, `js/app.js?v=3.9.6`).
  - Evita inconsistencias de renderizado por caché del navegador del cliente, garantizando la aplicación inmediata de estilos de alto contraste en Modo Claro de la Calculadora y traducciones reactivas.
- **Normalización de Estilo en Acciones de Sesión:**
  - Ajustado `"New Group"` con Title Case consistente en inglés para alinearse con `Bulk Entry`, `Global Metrics` y `New Account +`.

---

## [v3.9.5] - 2026-11-20

### 🌐 Internacionalización Completa Bilingüe (ES / EN) & Submarca AsTrade Calculator
- **Lanzamiento de Submarca Oficial "AsTrade Calculator":**
  - Creación del nuevo isotipo vectorial oficial (`assets/logo/astrade-calculator-mark.svg`), combinando la geometría ascendente característica de AsTrade con una retícula de calibración y punto de mira para cálculo de riesgo milimétrico.
  - Nuevo badge visual `POSITION & RISK PRO` con gradiente esmeralda AsTrade (`#059669` → `#10b981` → `#34d399`).
  - Cohesión total de marca: Renombrado de la calculadora a **AsTrade Calculator**, alineando la interfaz, metadatos, favicons y barra de navegación superior.
- **Motor Reactivo de Internacionalización Bilingüe (`js/i18n.js`):**
  - Arquitectura modular ultraligera y reactiva con diccionarios completos en español e inglés.
  - Soporte para atributos declarativos `data-i18n`, `data-i18n-placeholder`, `data-i18n-title` y `data-i18n-aria-label`.
  - Disparo de eventos desacoplados `languageChanged` para actualización inmediata de interfaces complejas y gráficos sin necesidad de recargar la página.
  - Sincronización bidireccional y persistencia unificada mediante `astrade_lang` y `app_lang` en `localStorage`, garantizando continuidad de idioma al navegar entre Landing Page (`index.html` / `en.html`), App Principal (`app.html`) y Calculadora (`calculadora/index.html`).
- **Localización Exhaustiva de Navegación, Toolbar y Sesiones (`app.html`, `js/app.js` & `js/payments.js`):**
  - **Pestañas de Navegación Localizadas:** Cobertura 100% de las subpestañas superiores: "Tus Cuentas" (`Your Accounts`), "Seguimiento de balances" (`Balance History`), "Dashboard & Métricas" (`Dashboard & Metrics`), "Metas" (`Goals`), "Registro de Trades" (`Trade Log`), "Rendimiento por mes" (`Monthly Performance`), "Calendario Diario" (`Daily Calendar`), y "Galería & Análisis" (`Gallery & Analysis`).
  - **Barra de Herramientas Dinámica:** Botón de carpeta sincronizado reactivamente con prefijos de idioma (`Carpeta: <nombre>` / `Folder: <nombre>`) y etiqueta por defecto (`Carpeta JSON` / `JSON Folder`), junto con botones y desplegables de "Exportar" (`Export`), "Respaldar (JSON)" (`Backup (JSON)`), "Data Excel (CSV)" (`Excel Data (CSV)`), e "Importar" (`Import`).
  - **Botones y Encabezados de Sesiones:** Traducción bilingüe de "Entrada múltiple" (`Bulk Entry`), "Métricas globales" (`Global Metrics`), "Editar última entrada múltiple" (`Edit Latest Bulk Entry`), "Grupos" (`Groups`), "Editar grupo" (`Edit Group`), "Cargar balances" (`Load Balances`), "Ver/Ocultar balances" (`View/Hide Balances`), "Nuevo grupo" (`New Group`) y "Nueva Cuenta" (`New Account`).
  - **Banner de Modo Solo Lectura Localizado:** Detección de idioma reactiva para el mensaje del banner de expiración de prueba o membresía y el botón de acción "Renovar Acceso Pro" (`Renew Pro Access`).
  - **Panel de Metas y Objetivos Bilingüe:** Localización de tarjetas de balance efectivo (`Effective Balance`), objetivo de beneficio (`Profit Target`), drawdown máximo (`Max Drawdown`), meta personal (`Personal Goal`), parte retirable (`Withdrawable Share`), retiro mínimo (`Next Withdrawal`), total retirado (`Total Withdrawn`), consistencia (`Consistency`), días de trading (`Trading Days`) y pérdida diaria (`Daily Loss Limit`).
  - **Respeto Estricto de Jerga Institucional:** Terminología profesional preservada en inglés (*Drawdown*, *Win Rate*, *Profit Factor*, *Breakeven*, *Prop Firm*, *Split*, *R:R*, *Pips*, *SL*, *TP*).
- **Localización Completa de AsTrade Calculator (`calculadora/index.html` & `calculadora/js/app.js`):**
  - Pill selector interactivo de idioma `🌐 ES | EN` integrado en la barra de navegación superior.
  - Traducción de todos los paneles de cálculo, tipos de instrumentos (Forex, Metales, Criptos, Índices), presets de riesgo, modales de guardado y tabla de setups.
  - Cadenas dinámicas de riesgo y copiado rápido traducidas reactivamente en tiempo real.
- **Correcciones Críticas de Estabilidad, Sintaxis y Tema Claro:**
  - **Tema Claro en AsTrade Calculator:** Incorporadas reglas dedicadas en `calculadora/css/styles.css` para `html.light`, garantizando contraste y legibilidad impecables en el título `Calculator` (`#334155`), el badge `POSITION & RISK PRO` (fondo verde menta `#ecfdf5` y texto esmeralda profundo `#047857`) y la píldora selectora de idioma.
  - **Restauración de Sintaxis en i18n (`js/i18n.js`):** Subsanadas comas dobles accidentales que causaban `SyntaxError`, asegurando la carga limpia de `window.i18n` y `window.toggleLanguage()`, con fallback defensivo al texto original del DOM ante claves inexistentes.
  - **Restauración de Ámbito en Bitácora (`js/app.js`):** Eliminada la re-declaración duplicada de `const titleBadge` en `setMode()`, restaurando el ciclo de inicialización completo de la bitácora (cuentas, trades, tours y navegación libre hacia Dashboard y Métricas).
  - **Erradicación del Logo Gigante e Icono Antiguo (`js/app.js` & `app.html`):** Subsanada la sobreescritura de clases en `setMode()` que eliminaba el contenedor `w-8 h-8` e inyectaba el icono antiguo de FontAwesome `fa-chart-line`. El isotipo SVG oficial de AsTrade permanece estrictamente acotado (32x32px) con transiciones de color dinámicas (esmeralda en Real y azul cobalto en Backtesting).
  - **Sincronización Reactiva de Títulos:** Dinamizado el título de cuentas/sesiones en `renderRealAccounts()` para responder de inmediato al selector de idioma.

---

## [v3.9.4] - 2026-11-20

### 🚀 Integración de Inicio de Sesión y Registro con Google (OAuth 2.0)
- **Activación en Supabase Auth Backend:**
  - Habilitado proveedor externo de Google con credenciales de cliente OAuth (ID y Secreto).
  - Configurada lista de URIs autorizadas (`uri_allow_list`) para `tradingjournalpro.pages.dev`, `astradehub.com` y desarrollo local.
  - Sincronización automática de usuarios Google con el trigger `handle_new_user` de Postgres (creación de perfil y activación automática de 7 días de prueba gratis).
- **Botón Google Adaptativo Bilingüe (`index.html` & `en.html`):**
  - Incorporado en modales de Iniciar Sesión ("Continuar con Google" / "Continue with Google") y Registro ("Registrarse con Google" / "Sign up with Google").
  - Logotipo oficial vectorizado de 4 colores de Google (SVG).
  - Línea divisoria elegante ("o con tu correo" / "or with email").
  - Estilos adaptativos de alta calidad (`.btn-google-auth`): fondo slate oscuro con borde sutil en Modo Oscuro, y fondo blanco puro con borde neutro `#d1d5db` y sombra suave en Modo Claro.
- **Manejador de Sesión y Callback (`app.html` & `js/supabase-client.js`):**
  - Implementación de `apiSignInWithGoogle()` y `apiHandleOAuthCallback()`.
  - Guardián inteligente en `app.html` que detecta redirecciones OAuth (`#access_token` o `?code`) sin expulsar al usuario al index.
  - Recuperación de perfil y suscripción tras la autenticación de Google, guardado en `localStorage` y limpieza estética de la URL sin recargas.

---

## [v3.9.3] - 2026-11-20

### 🎨 Corrección de Enfoque y Adaptabilidad en Modales de Autenticación
- **Solución al Desbordamiento Vertical y Recorte Superior:**
  - Sustitución de `items-center` por `overflow-y-auto` en el contenedor `#auth-modal-backdrop` y `my-auto` en la tarjeta `#auth-modal-card`, eliminando el problema de coordenadas negativas de flexbox que empujaba la parte superior fuera del viewport.
  - El botón de cierre (`X`) y el icono superior (cohete / flecha) permanecen 100% visibles y con márgenes superiores limpios en cualquier resolución de pantalla.
- **Scroll Vertical Suave y Completo:**
  - Habilitado scroll vertical libre en el contenedor modal cuando el contenido excede la altura de la ventana (pantallas de portátiles o zoom activo).
  - Adición de `backdrop.scrollTop = 0;` en `openAuthModal()` para garantizar que el modal siempre abra desde la parte superior.
- **Optimización de Proporciones y Altura:**
  - Compactación armónica de paddings (`p-5 sm:p-6`), espaciados de formulario (`space-y-3`), dimensiones de iconos (`w-10 h-10`) y checklist de contraseñas (`text-[10px]`), reduciendo la altura total en más de 85px para caber holgadamente en pantallas de 700-800px.
- **Soporte de Contraste en Modo Claro:**
  - Estilización dedicada de la clase `.auth-close-btn` en modo claro (`color: #64748b` con hover `#0f172a`), garantizando visibilidad nítida sobre la tarjeta blanca.
- **Sincronización Bilingüe:**
  - Aplicado idénticamente en [index.html](file:///c:/Users/Juan/Desktop/trading-saas/index.html) y [en.html](file:///c:/Users/Juan/Desktop/trading-saas/en.html).

---

## [v3.9.2] - 2026-11-19

### 🤖 Nueva Skill de Automatización de Contenido Social: `ai-content-automation`
- **Integración del Modelo "AI Content Automation Engine":**
  - Implementación de la skill completa en `.agents/skills/ai-content-automation/SKILL.md` aprendida a partir de la arquitectura de código abierto de generación de Shorts/Reels/TikToks autónomos.
  - Arquitectura modular desacoplada: patrón **Tools & Pipelines** (herramientas atómicas vs flujos de orquestación resilientes).
  - Pipeline de 7 pasos: Generación de guion en 3 actos (Hook, Desarrollo, CTA), consistencia visual mediante *Style Reference Chaining*, síntesis de voz en lote con Gemini TTS / Edge-TTS, alineación milimétrica con Whisper, movimiento dinámico y sincronización de velocidad con FFmpeg (`setpts` / Ken Burns), subtítulos quemados de alta retención y mezcla de música con ducking de audio.
- **Recursos Técnicos y Esquemas Incluidos:**
  - `references/schemas.py`: Modelos Pydantic para `VideoScript`, `Scene`, `ImagePrompt`, `VideoPrompt` y `AudioAlignment`.
  - `references/prompts.py`: Prompts maestros para redacción cinemática, voz y alineación, junto con presets de nicho y estilo visual optimizados para AsTrade (`trading_dark_glow`).
  - `scripts/pipeline_orchestrator.py`: Plantilla en Python para orquestar FFmpeg, Whisper y TTS.
- **Regla de Pivote de 3 Elementos:**
  - Guía para adaptar el generador a cualquier nicho continuo modificando únicamente referencias visuales, música de fondo y prompts maestros.

---

## [v3.9.1] - 2026-11-19

### 🛡️ Política Estricta de Contraseñas Seguras y Checklist Interactivo en Tiempo Real
- **Criterios de Seguridad Reforzados (5 Reglas Obligatorias):**
  - Mínimo de **10 caracteres** (ampliado desde el mínimo básico anterior de 6).
  - Al menos **1 letra mayúscula** (`A-Z`).
  - Al menos **1 letra minúscula** (`a-z`).
  - Al menos **1 número** (`0-9`).
  - Al menos **1 carácter especial o símbolo** (`!@#$%^&*()_+-=[]{};':"|,.<>/?~`).
- **Validador Centralizado de Robustez (`js/auth.js` y `js/supabase-client.js`):**
  - Implementación de `validatePasswordStrength(password)` que evalúa los 5 criterios, computa puntaje de seguridad (0 a 100%) y genera el listado de requisitos pendientes.
  - Bloqueo en cliente y en `apiSignUp()` antes de enviar peticiones a Supabase Auth si la contraseña no cumple el 100% de los criterios.
- **Experiencia de Usuario Interactiva en Modales de Registro (`index.html` y `en.html`):**
  - **Checklist en tiempo real:** 5 micro-badges que pasan instantáneamente de gris inactivo a verde esmeralda con icono `fa-circle-check` a medida que el trader escribe su contraseña.
  - **Barra de fortaleza dinámica:** Indicador visual de 3 niveles con animación suave (Rojo para Débil, Amarillo/Ámbar para Moderada, Verde Esmeralda brillante para Fuerte y Segura).
  - **Alternador de visibilidad (Eye Toggle):** Botón interactivo con iconos `fa-eye` / `fa-eye-slash` en los campos de contraseña de Login y Registro para mostrar u ocultar la clave en texto plano.
- **Auditoría Automatizada con Playwright (`scratch/test_password_policy.py`):**
  - 100% de tests superados validando detección de contraseñas débiles, estados moderados, claves fuertes y alternador de visibilidad tanto en español (`index.html`) como en inglés nativo (`en.html`).

---

## [v3.9.0] - 2026-11-19

### 🛡️ Reestructuración y Master Final del Tutorial #3 ("Control de Drawdown y Reglas Prop")
- **Sincronización con la Hoja de Ruta y Teaser del Tutorial #2:**
  - Alineación pedagógica total con el roadmap oficial (`TUTORIAL_SERIES_ROADMAP.md`) y la promesa narrativa al cierre del Tutorial #2: *"cómo blindar tu cuenta dominando el control de drawdown"*.
  - El material previo de *Laboratorio de Backtesting* fue archivado de forma segura en `scripts/render/archive_backtesting/` para su lanzamiento como **Tutorial #5**.
- **Master Final 1080p 60 FPS Renderizado en Google Colab (GPU NVIDIA T4):**
  - Generación de `AsTrade_Tutorial_03_Drawdown_1080p.mp4` (111.48s, 6.57 MB).
  - Continuidad directa con la cuenta *"Fondeo 100K Challenge"* con balance inicial $100,000 USD y actual de $103,000 USD (+3.00%).
  - Locución fonética con `es-MX-JorgeNeural` cubriendo: Por qué el Drawdown destruye cuentas, Radar de Metas (`#section-goals`), Colchón de Seguridad Restante ($10,000 USD intactos), Pérdida Diaria Máxima (5%) y Disciplina Matemática hacia la meta del 8%.
- **Kit de Publicación YouTube Actualizado (`packages/tutorial_03`):**
  - Nueva carátula minimalista técnica 1080p (`thumbnail_tutorial_03.png`) centrada en *"Blindaje y Drawdown"*.
  - Metadatos SEO (`metadata.md`) con capítulos exactos (0:00 a 1:40), descripción estructurada y etiquetas de gestión de riesgo.
  - Soporte integrado en el uploader autónomo `upload_youtube.py --tutorial 3`.
- **Auditoría Visual de Fotogramas Clave (Zero-Blur Standard):**
  - 7 fotogramas extraídos y verificados confirmando legibilidad 100% nítida de todas las tarjetas de metas y colchón de drawdown.

---

## [v3.8.9] - 2026-11-18

### 🎬 Producción y Master Final del Tutorial #3 ("Laboratorio de Backtesting Profesional")
- **Video Maestro 1080p 60 FPS Renderizado 100% Cloud:**
  - Generación de `AsTrade_Tutorial_03_Backtesting_1080p.mp4` en GPU NVIDIA T4 vía Google Colab CLI.
  - Sincronización fonética estricta con `JorgeNeural` (es-MX) en 5 bloques operativos: Conmutación a Backtesting, Creación de Sesión (`EURUSD` · $100K · Reglas de Fondeo), Registro Ágil de Trade Simulado, Curva de Equidad y Métricas de Robustez, y Verificación de Aislamiento Total.
  - Parámetros operativos institucionales impecables: **20 pips de Stop Loss**, **60 pips de Take Profit**, **5.00 lotes exactos** (con riesgo 1.0% sobre $100,000) y cierre en **Full TP** proyectando beneficio a $103,000 USD (+3.00%, R:R 1:3.00).
  - Cumplimiento estricto de la política de Marca Blanca (Zero menciones a firmas o marcas de terceros).
- **Kit de Publicación y Empaquetado Oficial (`packages/tutorial_03`):**
  - Carátula minimalista técnica en 1920x1080 Full HD (`thumbnail_tutorial_03.png`).
  - Metadatos SEO completos (`metadata.md`) con capítulos exactos (0:00 a 1:53), descripción institucional y tags.
- **Auditoría Visual de Fotogramas (Zero-Blur Standard):**
  - Verificación de 7 fotogramas clave confirmando el cierre limpio del modal de trade, visualización nítida del gráfico de equidad y datos de Cuentas Reales 100% aislados e intactos.

---

## [v3.8.8] - 2026-11-18

### 🚀 Optimización del Publicador Autónomo de YouTube (`upload_youtube.py`)
- **Procesamiento por Lotes (`--tutorial all`):**
  - Soporte para subir la serie completa de tutoriales en una sola llamada secuencial reutilizando la sesión autenticada.
- **Apertura de Navegador y Diagnóstico Unbuffered:**
  - Integración de apertura nativa del navegador en Windows con `os.startfile` para el flujo de autorización OAuth 2.0.
  - Generación de mensajes sin búfer (`flush=True`) con enlaces directos para facilitar la autenticación.
- **Registro Persistente de Publicaciones (`published_videos.json`):**
  - Registro automático del historial de subidas con ID de video, URL de YouTube, fecha/hora, visibilidad y estado de la miniatura.

---

## [v3.8.7] - 2026-11-18

### 🛡️ Política Estricta de Marca Blanca (Zero Marcas de Terceros)
- **Incorporación de la Regla de Oro #8 a la Skill Oficial (`astrade-tutorial-video`):**
  - Prohibición explícita e inquebrantable de utilizar marcas comerciales o nombres de empresas externas (como FTMO, FundedNext, MyForexFunds, etc.) en locución, textos en pantalla, carátulas, metadatos, tags o nombres de cuentas simuladas.
  - Estandarización de terminología genérica e institucional: *"Cuentas de Evaluación"*, *"Fase de Challenge"*, *"Firma de Fondeo"*, *"Reglas de Evaluación"*.
- **Saneamiento y Regeneración de Carátulas (Thumbnails 1080p):**
  - Actualización de `scripts/render/generate_youtube_thumbnails.py` reemplazando cualquier mención a marcas externas por *"Evaluación 100K & Prop Firms"* y *"REGLAS: 8% TARGET · 10% MAX DRAWDOWN"*.
  - Regeneradas y verificadas las miniaturas PNG de alta definición para Tutorial #1 y Tutorial #2.
- **Limpieza de Metadatos y Copywriting SEO:**
  - `packages/tutorial_01/metadata.md` y `packages/tutorial_02/metadata.md` 100% libres de referencias a marcas comerciales en descripciones, títulos, marcas de tiempo y etiquetas de YouTube Studio.
- **Saneamiento de Scripts de Producción:**
  - `render_video_02_astrade.py` y `generate_video_02_audio.py` actualizados con el identificador institucional de cuenta *"Fondeo 100K Challenge"*.
  - `app.html` actualizado con placeholder genérico `placeholder="Ej: Fondeo 100k Challenge"`.

---

## [v3.8.6] - 2026-11-18

### 🎬 Kit de Publicación y Automatización Oficial de YouTube
- **Generador de Miniaturas Minimalistas Técnicas (`scripts/render/generate_youtube_thumbnails.py`):**
  - Creación programática de carátulas en 1920x1080 Full HD siguiendo el estándar visual institucional de AsTrade (Zero-Blur).
  - Mockups de interfaz nítidos de alta definición con resplandores esmeralda (#10b981), branding oficial `AsTrade PRO DASHBOARD`, badge sobrio `TUTORIAL #X` y titulares técnicos limpios.
  - Generadas carátulas oficiales para **Tutorial #1** (`thumbnail_tutorial_01.png`) y **Tutorial #2** (`thumbnail_tutorial_02.png`).
- **Paquetes Oficiales de Metadatos y Copywriting SEO:**
  - `media/youtube_tutorials/packages/tutorial_01/metadata.md`: Título optimizado para CTR, descripción completa con marcas de tiempo (capítulos exactos de 0:00 a 1:43), enlaces inmutables a `https://astradehub.com` y etiquetas para YouTube Studio.
  - `media/youtube_tutorials/packages/tutorial_02/metadata.md`: Metadatos optimizados con capítulos exactos (0:00 a 2:05), resumen técnico de sizing institucional (5.00 lotes), curva de equidad (+3.00%) y tags.
- **Uploader Autónomo de YouTube (`scripts/social/upload_youtube.py`):**
  - Conexión oficial a **YouTube Data API v3** con autenticación segura OAuth 2.0.
  - Soporte de subida reanudable (*Resumable Upload*) para videos de alta definición con reporte de porcentaje en tiempo real.
  - Asignación automática de título, descripción, tags, categoría Educación (27), idioma español y subida de miniatura personalizada PNG.
  - Modo `--dry-run` para validación e inspección local sin necesidad de credenciales previas.
- **Guía Rápida de Configuración de Credenciales (`docs/GUIA_CONFIGURACION_YOUTUBE_API.md`):**
  - Tutorial paso a paso de 3 minutos para obtener `client_secrets.json` desde Google Cloud Console.
- **Integración en la Skill `astrade-tutorial-video`:**
  - Incorporada la fase de empaquetado y publicación dentro del runbook maestro de producción de tutoriales.

---

## [v3.8.5] - 2026-11-18

### 🎬 Tutorial #2 V7: Perfeccionamiento de Tendencia, Market Buy, Hora New York, Fonética Dual y Lotaje Limpio (5.00)
- **Selección Visible de Tendencia a Favor:**
  - Corrección del selector DOM en `#inputTendencia` asignando el valor exacto `'Favor'` correspondiente a las opciones nativas de `app.html`, garantizando que el campo muestre claramente *"Favor"* sin quedar vacío ni sin selección.
- **Tipo de Orden Market Buy Sincronizada:**
  - Corrección del selector al ID real `#inputOrden` (eliminando la referencia obsoleta a `#inputTipoOrden`) con valor `'Market Buy'`, logrando coincidencia visual absoluta con la narración de Jorge.
- **Hora Realista de Sesión New York (09:30 AM):**
  - Fijación explícita del campo `#inputHora` en `'09:30'`, representando con precisión la apertura institucional de Wall Street y erradicando la hora de madrugada (`02:46 AM`) previa.
- **Fonética Dual Equilibrada (Siglas en Español, Términos Técnicos en Inglés):**
  - Ajuste del motor fonético `to_phonetic_spanish()` en `generate_video_02_audio.py`:
    - **Siglas habladas en español:** `TP` ➔ *"Té Pé"*, `Full TP` ➔ *"Full Té Pé"*, `BE` ➔ *"Bé E"*, `SL` ➔ *"Ese Ele"*.
    - **Nombres técnicos completos en inglés:** `Take Profit` ➔ `/téik prófit/`, `Break Even` ➔ `/bréik íven/`, `Stop Loss` ➔ `/stóp los/`, `Market Buy` ➔ `/Márket Bai/`, `Drawdown` ➔ `/dróudaun/`.
- **Lotaje Institucional Limpio (5.00 Lotes Exactos):**
  - Sustitución de los parámetros de riesgo para eliminar cualquier cifra con carga popular o supersticiosa (como el 6.66 o el 13):
    - Stop Loss fijado en **20 pips** y Take Profit en **60 pips** (Ratio R:R 1:3.00 exacto).
    - Cálculo matemático transparente: \$1,000 USD de riesgo (1.0% de \$100,000 USD) entre (20 pips × \$10 USD/pip) = **5.00 lotes limpios**.
    - Target de ganancia: 60 pips × 5.00 lotes × \$10 USD/pip = **+\$3,000 USD (+3.00%)**, impulsando la cuenta a **\$103,000.00 USD**.
- **Calibración DOM del Selector de Lotaje:**
  - Apuntado exacto del pulso y badge al contenedor oficial `#inputLotajeCalc` con invocación reactiva a `calculateRR()` y `calculatePositionSize()`.
- **Renderizado 100% Cloud en Google Colab con GPU T4:**
  - Filmación autónoma de las 3 escenas (`intro.mp4`, `app_flow_continuous.mp4`, `outro.mp4`) y ensamble cinemático completado en 10.03 minutos con 0% de sobrecarga local.
- **Creación de la Skill Oficial de Producción Audiovisual (`astrade-tutorial-video`):**
  - Empaquetado de todo el estándar de producción, runbooks y guías técnicas en `.agents/skills/astrade-tutorial-video/` (`SKILL.md` + 4 manuales de referencia) para automatizar con máxima consistencia la generación de cualquier futuro video tutorial de AsTrade.

---

## [v3.8.4] - 2026-11-17

### 🎬 Tutorial #2 V6: Correcciones Maestras de Intro, Navegación a Registro, Curva Ascendente (+3%) e Inglés Técnico
- **Intro Cinemático Oficial y Lectura del Título (Estándar de la Serie):**
  - Implementación de la arquitectura de 3 escenas limpias (`record_intro` ➔ `record_app_flow_continuous` ➔ `record_outro`), erradicando cualquier fotograma vacío o pantalla desprovista de cuentas antes de iniciar.
  - Generación de `intro.mp3` con locución institucional de Jorge (*"Tutorial dos: Registro y Auditoría de Trades con Precisión Quirúrgica"*).
  - Ensamblado mediante disolución cruzada (*cross-dissolve* de 0.5s) con atenuación de música de fondo (ducking a 0.065).
- **Navegación Visual a la Edición de la Orden:**
  - Guion de Jorge actualizado para instruir al usuario hacia la pestaña **Registro de Trades** y mencionar los accesos rápidos de la sección de cuentas.
  - El cursor navega visiblemente a `#tab-btn-journal`, abre el diario de trading, resalta la fila del trade activo con un callout badge informativo y hace clic en el botón de edición (`fa-pen`) para abrir `#tradeModal`.
- **Corrección Matemática y Visual de la Curva de Capital (+3%):**
  - Inicialización de la cuenta FTMO 100K con `balanceActual: null` para permitir el cálculo dinámico automático de las operaciones.
  - Al cerrar la orden en *Full TP*, la gráfica `equityChart` asciende de forma continua y limpia de $100,000 a $103,000 USD (eliminando por completo la caída o parábola invertida a 100k).
  - La tarjeta KPI de *Retorno Total* se ilumina en **+3.00%** en verde esmeralda institucional.
  - El campo *Actual (Opcional)* se sincroniza a **$103,000.00 USD**.
  - En la pestaña *Metas*, la barra de *Profit Target* se sitúa en **37.5%** ($3,000 / $8,000 USD) y el *Drawdown* en **100% intacto** ($10,000 USD de colchón).
- **Normalización Fonética en Inglés Estricta:**
  - Sustitución de acrónimos literales en español por su pronunciación en inglés técnico:
    - *Full TP* pronunciado como `/Full Ti-Pi/` (erradicando *"Ful Té Pé"*).
    - *Break Even / BE* pronunciado como `/bréik íven/` y `/bi-i/` (erradicando *"Bé E"*).
    - *Stop Loss / SL* pronunciado como `/stóp los/` y `/es-el/`.
    - Preservación de la denominación natural en español de *"Entradas"* y *"Nueva Entrada"*.
- **Renderizado 100% Cloud en Google Colab con GPU T4:**
  - Filmación y codificación completadas en 9.93 minutos en la nube con 0% de uso de CPU/RAM local en la PC del usuario.

---

## [v3.8.3] - 2026-11-17

### 🎬 Tutorial #1 V6: Correcciones Maestras de Nitidez, Calibración DOM y Menú de Edición/Borrado
- **Cumplimiento Estricto Zero-Blur (Cero Desenfoques):**
  - Eliminación absoluta de filtros `backdrop-filter` y velos oscuros que provocaban pérdida de nitidez en la interfaz. Toda la aplicación se visualiza con máxima claridad y nitidez nativa a 1080p.
  - Reemplazo del velo oscuro por anillos de pulso esmeralda de alto contraste delimitados milimétricamente (`window.__pulseRingAround`).
- **Estabilización de Contenedor Modal y Calibración DOM:**
  - Anclado superior de `#sessionModal` (`padding-top: 50px`, `align-items: flex-start` y altura mínima fijada) para prevenir desplazamientos verticales al alternar entre tipos de cuenta (Real vs. Challenge / Fase de prueba).
  - Recálculo dinámico de coordenadas (`getBoundingClientRect`) con asentamiento DOM tras cada cambio de selector, eliminando cualquier desfasaje.
- **Sincronización Fonética Milimétrica con JorgeNeural:**
  - Calibración exacta de los movimientos de cursor y relleno de inputs respecto a la locución:
    - Retardo y foco en "Nueva Cuenta" únicamente cuando el narrador lo indica (4.2s - 8.5s).
    - Demostración de cuenta real y selección de Fase de prueba exactamente a los 15.5s cuando se enuncia "Para este ejemplo, seleccionamos Fase de prueba".
    - Escritura secuencial sincronizada para nombre de cuenta, balance inicial, balance actual opcional y reglas de drawdown y target.
- **Despliegue del Menú de Acciones (Editar y Borrar):**
  - Apertura interactiva del menú de tres puntos (`[data-account-action="menu-toggle"]`) en la tarjeta recién creada dentro de "Tus Cuentas".
  - Resaltado focalizado secuencial de las opciones "Editar" (modificación de saldo y reglas) y "Borrar" (eliminación segura) con sus callout badges correspondientes.
- **Renderizado 100% Cloud en Google Colab con GPU T4:**
  - Ejecución en la nube en 8.77 minutos, garantizando 0% de uso de CPU y RAM local en la máquina del usuario.

---

## [v3.8.2] - 2026-11-17

### 🎬 Tutorial #2 Completo: Registro y Auditoría de Trades en la Nube (Google Colab GPU T4)
- **Pipeline Cloud Autónomo para Tutorial #2 (`scripts/cloud/run_colab_render_video_02.py`):**
  - Migración completa del renderizado pesado de video y codificación FFmpeg a la nube mediante `google-colab-cli` con aceleración GPU T4.
  - Erradicación del cuello de botella de CPU y memoria RAM en la máquina local, reduciendo el tiempo de renderizado de horas a solo **7.47 minutos** con 0% de sobrecarga local.
  - Empaquetador liviano (`scripts/cloud/package_video_02_bundle.py`) de 6.62 MB y runner remoto (`scripts/cloud/remote_runner_video_02.py`).
- **Arquitectura de Toma Maestra Continua V5 (`scripts/render/render_video_02_astrade.py`):**
  - Filmación ininterrumpida de 110.40 segundos a 1920x1080 Full HD nativo sin recargas de página ni pantallas en blanco.
  - Flujo operativo institucional: carga de cuenta FTMO 100K, registro de trade EURUSD (15 pips SL, 45 pips TP, ratio 1:3.00, 1% de riesgo / $1,000 USD y cálculo automático de 6.66 lotes).
  - Inyección en vivo de capturas técnicas HD antes de entrar y tras alcanzar Full TP (+3.00% / +$3,000 USD).
  - Actualización automática del panel de metas: Target al 37.5% y Drawdown 100% intacto.
- **Cumplimiento Estricto Zero-Blur (Cero Difuminados):**
  - Eliminación absoluta de cualquier `filter: blur` o `backdrop-filter: blur` en `scripts/render/studio_motion_engine.js`.
  - Resaltado visual exclusivo mediante halos neón esmeralda delimitados, anillos de pulso precisos y badges tipográficos nítidos.
- **Hoja de Ruta Oficial de la Serie (`docs/tutorials/TUTORIAL_SERIES_ROADMAP.md`):**
  - Plan curricular completo estructurado en 6 episodios oficiales para la plataforma AsTrade.

---

## [v3.8.1] - 2026-11-16

### ☁️ Suite Cloud Autónoma: Integración Oficial con Google Colab CLI (`colab`)
- **Orquestador Local Autónomo (`scripts/cloud/run_colab_render.py`):**
  - Implementación de un pipeline integral que solicita una máquina virtual en Google Cloud vía `google-colab-cli` (`--gpu T4`), transfiere el paquete del proyecto directamente por WebSocket/CLI, ejecuta el renderizado y descarga el archivo MP4 final a `media/youtube_tutorials/`.
  - Apagado y desaprovisionamiento automático de la VM (`colab stop`) para garantizar cero consumo residual de cuotas.
- **Runner Remoto Headless (`scripts/cloud/remote_runner.py`):**
  - Script autónomo ejecutado en el entorno de la nube para descomprimir el proyecto, instalar paquetes silenciosamente (`playwright`, `ffmpeg`, `libasound2`, `libgbm1`), inicializar Chromium y ejecutar la **Toma Maestra Continua V5**.
- **Erradicación de Dependencia de Google Drive Web:**
  - Al transferir los archivos directamente a través de `colab upload` y `colab download`, se elimina por completo la necesidad de montar `/content/drive` en el navegador y los errores de ventanas emergentes (`credential propagation was unsuccessful`).

---

## [v3.8.0] - 2026-11-16

### 🎬 Suite de Producción V5: Arquitectura de Toma Maestra Continua (Zero White Flashes)
- **Toma Maestra Continua en Vivo (`render_video_01_astrade.py`):**
  - Erradicación definitiva de la fragmentación en navegadores independientes. Toda la operativa dentro de `app.html` (88.75s) se filma en una sola sesión continua e ininterrumpida de Chromium.
  - El modal se abre en vivo, se selecciona la modalidad Challenge, se escriben los datos de la cuenta ($100K y reglas 8%/10%) y se guarda la sesión en un flujo natural sin recargas de página ni pantallas en blanco.
  - Al hacer click en "Crear", el modal se cierra y la tarjeta institucional recién creada ya está visible y lista en el grid.
- **Calibración Matemática 1:1 del Studio Motion Engine (`studio_motion_engine.js`):**
  - Eliminación total de CSS `zoom`, erradicando el bug de doble escalado ($1.10 \times 1.10 = 1.21$) que desplazaba los recuadros de spotlight 150px fuera de posición.
  - Algoritmo de auto-clamping inteligente en `__showCalloutBadge`: voltea automáticamente de derecha a izquierda si se aproxima al borde derecho del viewport (1920px), y voltea hacia arriba si colisiona con el Lower-Third en la parte inferior ($y > 880\text{px}$).
  - Coordenadas redondeadas a píxeles exactos en spotlights, pulse rings y cursores virtuales.
- **Blindaje Físico Anti-Flash Blanco en Transiciones:**
  - Flags nativos de Chromium (`--background-color=0b0f19`), inyección CDP `setDefaultBackgroundColorOverride` y descarte preventivo de pre-roll (`-ss 0.200` y `-ss 0.150` en FFmpeg).
  - Reducción de transiciones globales a solo 2 disoluciones cinematográficas de 0.5s: Intro ➔ Toma Maestra Continua ➔ Outro.
- **Sincronización Autónoma en Google Drive:**
  - `astrade_video01_bundle.zip` y `trading_saas_bundle.zip` actualizados directamente en Google Drive.

---

## [v3.7.9] - 2026-11-16

### 🎬 Tutorial #1 V4: Enfoque Monotemático, Intro/Outro Cinemático y Remotion Skill
- **Rediseño Monotemático y Estructura Cinemática V4 (`render_video_01_astrade.py`, `generate_video_01_v3_audio.py`):**
  - Enfoque 100% exclusivo en **Creación y Configuración de Cuentas de Trading**, resolviendo la dispersión temática y la ausencia de tarjeta en el grid del video anterior.
  - Creación de **Intro Cinemático Animado** (`scripts/render/intro_outro_motion.html?mode=intro`) con logotipo vectorial oficial de AsTrade, halo neón `#10b981`, retícula cyber y tarjeta de lección Full HD.
  - Creación de **Outro Cinemático de Cierre** (`scripts/render/intro_outro_motion.html?mode=outro`) con logotipo de AsTrade, mensaje de prueba gratuita de 7 días y llamado a la acción con el dominio oficial **`astradehub.com`**.
  - Explicación visual y auditada paso a paso:
    - Despliegue de tipos de cuenta: Real (capital propio), Fase de prueba (Challenge), Fondeada e Instant.
    - Diferenciación clara entre Balance Inicial ($100,000 USD como base matemática de riesgo por trade) y Balance Actual / Saldo de Cierre opcional.
    - Configuración de reglas de fondeo: Profit Target (8% / $8,000) y Drawdown Máximo (10% / $10,000).
- **Tarjeta Institucional Visible en Grid (`#sessions-grid`):**
  - En el Bloque 4, la tarjeta de la cuenta recién creada aparece visible e interactiva en el grid con todas sus etiquetas y saldo ($100,000 USD), señalizada con flecha animada y badge, recorriendo los botones "Entrar" y "Editar", y anticipando el Tutorial #2 (Registro y auditoría de trades).
  - Corrección de escape de comillas en el selector del botón de edición para garantizar ejecución limpia en Playwright.
- **Corrección de Resolución y Eliminación Total de Bandas Grises:**
  - Viewport y grabación configurados en 1920x1080 nativo (`record_video_size={"width": 1920, "height": 1080}`, `viewport={"width": 1920, "height": 1080}`, `--window-size=1920,1080`), erradicando las franjas grises de letterboxing causadas por la disparidad previa.
  - Escala Macro-UI aplicada mediante CSS `zoom: 1.10` y `font-size: 17.5px` para mantener máxima nitidez y legibilidad en pantallas móviles y YouTube.
- **Creación de Skill Remotion (`.agents/skills/remotion/`):**
  - Análisis e indexación del tutorial de Remotion + IA en YouTube, creando la skill completa con principios de frames deterministas, `spring()`, `interpolate()`, desacoplamiento JSON y plantilla React TypeScript en `examples/astrade_intro_outro.tsx`.
- **Sincronización Autónoma en Google Drive (`gdrive`):**
  - Actualización de los paquetes `astrade_video01_bundle.zip` y `trading_saas_bundle.zip` en Google Drive del usuario sin necesidad de descargas ni subidas manuales.

---

## [v3.7.8] - 2026-11-16

### 🎬 Suite de Producción Audiovisual: Pulido Visual Radical para Tutorial #1 YouTube
- **Erradicación Absoluta de Tours y Velos Oscurecidos (`app.js`, `render_video_01_astrade.py`):**
  - Implementación de guardas globales `window.__VIDEO_RENDER_MODE__` en `startAppTour()`, `initTourAutoTrigger()`, `showFondeoCelebration()` y `launchConfetti()`.
  - Inyección preventiva de claves en `localStorage` (`journal_tour_never_show: 'true'`, `journal_tour_completed: 'true'`, `has_seen_onboarding: 'true'`, `trade_form_spotlight_completed: 'true'`).
  - Anulación por monkey-patching y reglas CSS estrictas (`#tourOverlay, #tourTooltip, #tourSvgMask, #tourHighlightRing, .tour-overlay { display: none !important; opacity: 0 !important; }`) para garantizar una pantalla 100% limpia sin sombras ni ventanas superpuestas.
- **Supresión Total de Confeti Invasivo (`studio_motion_engine.js`, `app.js`):**
  - Eliminación completa de las partículas de confeti en `window.__triggerCelebrationConfetti()` y anulación de `showFondeoCelebration` y `launchConfetti`.
  - Sustitución en el Bloque 3 por un Lower-Third institucional y nítido: `window.__showLowerThird('✅', 'CUENTA ACTIVADA', 'Fondeo $100,000 USD listo para auditar con reglas 5%/10%')`.
- **Macro-UI y Tipografía Ampliada a Escala 1.25x (`render_video_01_astrade.py`, `studio_motion_engine.js`):**
  - Viewport de filmación ajustado a `1536x864` (16:9, escala DPI 125% estándar) renderizado a 1920x1080 Full HD, logrando que botones, formularios, textos y gráficos se vean un 25% más grandes y perfectamente legibles en móviles y computadoras.
  - Tipografía base aumentada (`html { font-size: 17px !important; }`), títulos de Lower-Third a 22px bold y Callout Badges a 22px bold con fondo oscuro `rgba(11, 15, 25, 0.98)`, bordes esmeralda y desenfoque de 18px.
- **Sincronización Autónoma en Google Drive (`gdrive`):**
  - Actualización directa de los paquetes `astrade_video01_bundle.zip` y `trading_saas_bundle.zip` en la cuenta de Google Drive del usuario sin necesidad de descargas ni subidas manuales.

---

## [v3.7.7] - 2026-11-16

### 🎬 Suite de Producción Audiovisual V3: Rediseño de Calidad para Tutorial #1 YouTube
- **Fonética Anglosajona Nativa en Locución Neural (`generate_video_01_v3_audio.py`):**
  - Implementación de motor de reemplazo fonético estricto (`to_phonetic_spanish`) para que la voz institucional `es-MX-JorgeNeural` pronuncie con acento y dicción anglosajona perfecta todos los términos técnicos de trading:
    - `trading` -> `tréiding`
    - `trade` -> `tréid` | `trades` -> `tréids`
    - `trader` -> `tréider` | `traders` -> `tréiders`
    - `drawdown` -> `dróudaun`
    - `Win Rate` -> `uín reit` | `Profit Factor` -> `prófit fáctor`
    - `FTMO` -> `Efe Te Eme O` | `AsTrade` -> `As Tréid`
    - `100K` -> `cien ka` | `Challenge` -> `Chálendsh`
  - Regeneración de los 4 audios modulares (`scratch/video_01_v3/audio/`) con duración total de voz de 132.12 segundos y manifiesto V3 actualizado.
- **Erradicación Radical de Guías Interactivas y Overlays Oscurecidos (`render_video_01_astrade.py`):**
  - Inyección preventiva de banderas de supresión total en `localStorage` antes de cualquier navegación (`journal_tour_never_show: 'true'`, `journal_tour_completed: 'true'`, `lifecycle_guide_dont_show: 'true'`).
  - Activación de `window.__SMOKE_TEST__ = true` para anular disparadores automáticos (`initTourAutoTrigger`).
  - Bloqueo en CSS inyectado (`#tourOverlay, .tour-overlay, #lifecycleGuideOverlay { display: none !important; }`) y remoción forzosa del nodo DOM en cada escena.
- **Macro-UI Cinemática para Máxima Legibilidad en YouTube:**
  - Viewport de rodaje adaptado a 1680x945 (16:9) escalado internamente a 1920x1080 Full HD, logrando un aumento visual de tamaño de interfaz del ~22%.
  - Escala tipográfica ampliada: Lower-Third a 20px negrita (`#studio-lt-title`) y Callout Badges flotantes a 19px negrita (`.studio-callout-title`).
- **Confeti de Celebración Controlado (`studio_motion_engine.js`):**
  - Reducción de partículas a una ráfaga limpia de 65 proyectiles con auto-reseteo forzoso a los 1.2 segundos (`window.confetti.reset()`) para no saturar la pantalla.
- **Automatización y Empaquetado Sincronizado en Google Drive:**
  - `TradingJournalPro_VideoGenerator_Colab.ipynb` configurado con `forzar_re_renderizado = True` para evitar reuso de escenas obsoletas.
  - Paquetes `astrade_video01_bundle.zip`, `trading_saas_bundle.zip` y libreta Colab sincronizados y actualizados directamente en Google Drive vía plugin `gdrive`.

---

## [v3.7.6] - 2026-11-16

### 🌐 Internacionalización Institucional Definitiva: Página Dedicada en Inglés (`en.html`)
- **Arquitectura Dedicada de Cero Latencia (`en.html`):**
  - Creación de una página de aterrizaje nativa en inglés (`en.html`) 100% limpia, erradicando por completo el script externo inestable de Google Website Translator que causaba traducciones parciales ("Spanglish"), retrasos de red de 3 a 5 segundos y sobrescritura de textos con cada interacción de JavaScript.
  - Traducción al 100% de todo el contenido estático, dinámico y vectorial:
    - **Cabecera y Hero:** Títulos, subtítulos, barra de anuncios superior y callout interactivo *"Click, it's 100% interactive!"*.
    - **Showcase Interactivo (4 Vistas):**
      - *Pestaña 1 (Dashboard & Metrics):* Diagnósticos en vivo (`evoStagesData`), estados de evolución (A Ciegas -> Pro Journal), toasts y badges de hitos de fondeo.
      - *Pestaña 2 (Trades Registration):* 4 operaciones documentadas (XAUUSD, EURUSD, GBPJPY, US30), notas técnicas antes/después, títulos de análisis institucional, días de la semana nativos (`Thu`, `Wed`, `Tue`, `Mon`) y anotaciones SVG sobre gráficos de velas.
      - *Pestaña 3 (Monthly Performance):* Resumen anual auditado, badges de rendimiento, matriz de los 12 meses (`January` a `December`), tarjetas de mejor mes (`October`), mejor trade, mejor día y desglose de sesión.
      - *Pestaña 4 (Funding Audit):* Auditoría de cuentas de fondeo (`fundingPresetsData`: 100K 2-Phases, 50K 1-Phase, Instant 25K), simulador trade a trade, toasts de avance, y modal de celebración con confeti (*"Congratulations! Funded Account Passed"*).
    - **Bento Grid:** 6 tarjetas de superpoderes analíticos (Curva de equidad, Calculadora de lotaje dinámico, Calendario y heatmap de consistencia, Auditoría de fondeo, Galería antes/después, Desglose quirúrgico por sesión).
    - **Laboratorio Backtesting Pro:** Simulador de desafíos de fondeo (`backtestFirmsData`), comprobación de pérdida diaria, drawdown máximo, y simulador de retiros (payouts 80/20) con recibo dinámico.
    - **Calculadora de Lotaje & MT5 Cloud Sync:** Especificaciones técnicas, categorías de mercado, y pase VIP para miembros Pro.
    - **Precios & FAQ:** Tabla de precios (Mensual, Trimestral, Semestral, Anual) y acordeón completo de preguntas frecuentes traducido a inglés formal de negocios.
    - **Pie de Página & Modales Legales:** Términos de Servicio, Política de Privacidad, Política de Reembolsos y Descargo de Responsabilidad Financiera (*Risk Disclaimer*).
    - **Autenticación:** Modales de inicio de sesión, registro con 7 días gratis y recuperación de contraseña.
- **Navegación Fluida y Persistencia de Idioma:**
  - Botón toggle bidireccional en la barra de navegación:
    - En `index.html`: Muestra `🌐 EN` y redirige de forma instantánea a `en.html`.
    - En `en.html`: Muestra `🌐 ES` y redirige limpiamente a `index.html?lang=es`.
  - Detección inmediata y pre-renderizado en `<head>` para evitar parpadeos visuales (*FOUC*), sincronizado con `localStorage.getItem('astrade_lang')`.
- **Limpieza de Código:**
  - Eliminación de scripts de Google Website Translator y reglas CSS obsoletas (`.goog-te-*`).
  - Resolución del error tipográfico en la regla de consistencia del modal de celebración (`23.9% (≤ 30%) ✓ Passed`).

---

## [v3.7.5] - 2026-11-16

### 🌐 Traducción Global Efectiva a Inglés (Google Website Translator)
- **Motor Oficial de Google Website Translator Integrado (`index.html`):**
  - Implementación de traducción in-place al inglés para el 100% de los textos de la Landing Page sin deformar la maqueta, sin romper eventos de JavaScript ni desencajar tarjetas o botones.
  - Compatibilidad universal y probada en todos los navegadores (Chrome, Safari iOS, Firefox, Edge, Android) y bajo cualquier protocolo (`file:///`, `http://localhost` y `https://astrade.app`).
- **Botón Toggle Limpio en Cabecera (`#lang-toggle-btn`):**
  - Botón estilizado junto al selector de tema oscuro/claro que muestra `🌐 EN` cuando la página está en español y cambia a `🌐 ES` al traducir a inglés.
  - Blindaje con atributos `translate="no"` y `class="notranslate"` para evitar que Google confunda la abreviatura "ES" con palabras en inglés ("IS").
- **Protección Estricta de Marca y Tickers Financieros (`translate="no"` y `class="notranslate"`):**
  - Blindaje de la identidad de marca `AsTrade` en la cabecera, showcase interactivo y pie de página legal para evitar traducciones literales o fonéticas.
  - Blindaje de los tickers de divisas y materias primas (`XAUUSD`, `EURUSD`, `US30`, `GBPJPY`) y referencias de fondeo (`FTMO`).
- **Ocultación Estricta de Banners de Google (`css/styles.css`):**
  - Reglas CSS de máxima prioridad (`!important`) que suprimen en su totalidad el banner superior iframe (`.goog-te-banner-frame`), tooltips flotantes (`#goog-gt-tt`), globos y resaltados amarillos de texto (`.goog-text-highlight`).
  - Fijación de `body { top: 0 !important; position: static !important; }` para erradicar cualquier desplazamiento vertical forzado por la inyección de Google.
  - Estilos adaptados para temas oscuro y claro con transiciones fluidas.
- **Persistencia y Arquitectura de Doble Capa (`AsTradeLanguage`):**
  - Sincronización transparente con `localStorage.getItem('astrade_lang')` y cookie oficial `googtrans=/es/en`.
  - Recarga limpia e instantánea al revertir a español para garantizar la restauración del DOM original sin residuos.

---

## [v3.7.4] - 2026-11-16

### 🎬 Estudio Audiovisual V3 — Tutorial #1 AsTrade con Motion Graphics y Google Colab 1-Click
- **Motor de Motion Graphics In-Browser (`scripts/render/studio_motion_engine.js`):**
  - Incorporación de flechas vectoriales SVG auto-dibujadas con curvas Bézier suaves (`stroke-dashoffset` animado de 100% a 0%), punta elástica neón esmeralda (`#10b981`) y filtro de resplandor.
  - Implementación de anillos de foco pulsantes (`.studio-pulse-ring`) alrededor de los botones reales del DOM y badges flotantes de estilo vidrio esmerilado (*callouts*).
  - Eliminación total de deformaciones de zoom por escalado del `body`: toda la guía visual opera ahora con coordenadas físicas exactas calculadas vía `getBoundingClientRect()`.
  - Disparador de celebración con lluvia de confeti nativo (`canvas-confetti`) sincronizado al pulsar *"Crear Cuenta"*.
- **Demostración de Valor "El Después" (`scripts/render/mock_populated_data.js`):**
  - Erradicación de la pantalla vacía: inyección en memoria e IndexedDB de una cuenta de fondeo institucional activa *"Fondeo 100K FTMO"* con balance de $104,250 USD (+4.25% de avance).
  - Registro de 14 operaciones realistas (XAUUSD, EURUSD, US30) que activan la visualización del Dashboard con curva de equidad ascendente, Win Rate del 68.4%, Profit Factor de 2.35 y calendario mensual con días verdes.
- **Renderizado Cinemático Anti-Destellos en FFmpeg (`scripts/render/render_video_01_astrade.py`):**
  - Protocolo CDP (`Emulation.setDefaultBackgroundColorOverride` a `#0b0f19`) para arrancar Chromium directamente en modo oscuro antes de procesar cualquier hoja de estilo, eliminando 100% el fotograma blanco inicial.
  - Transiciones de disolución cruzada cinematográfica de 0.5s entre bloques usando filtros FFmpeg `xfade=transition=fade` y `acrossfade=d=0.5`.
  - Mezcla de música Lo-Fi a -24 dB con atenuación suave (*fade-out*) en los últimos 2.5 segundos.
- **Locución Modular V3 con Jorge Neural (`scripts/audio/generate_video_01_v3_audio.py`):**
  - Síntesis de 4 bloques modulares con Edge-TTS (`es-MX-JorgeNeural`) con dicción técnica en español neutro, alineados rigurosamente a la marca oficial **AsTrade** y al período de **7 días de prueba gratis**.
- **Libreta Google Colab 1-Click & Paquetes de Drive (`TradingJournalPro_VideoGenerator_Colab.ipynb`, `scripts/package_video_01_colab.py`):**
  - Libreta oficial actualizada para renderizar el Tutorial #1 de forma 100% autónoma en Google Colab sin consumir recursos locales.
  - Arquitectura en subproceso que elimina definitivamente el conflicto `asyncio loop` con Playwright.
  - Generación del paquete comprimido ultra-ligero `astrade_video01_bundle.zip` (5.68 MB) con todos los assets, código web, scripts y audios.
  - Reproductor HTML5 1080p integrado para previsualizar el video terminado directamente en Colab.
- **Auditoría de Calidad con Visión Artificial (`scripts/audit_video_01.py`):**
  - Script automatizado para extraer fotogramas clave y validar mediante luminancia y Gemini Vision la ausencia de fotogramas blancos y la exactitud visual.

---

## [v3.7.3] - 2026-11-16

### 🔊 Efectos de Sonido Táctiles Nativos en el Showcase (`index.html`, `css/styles.css`)
- **Motor de Audio Sintético Aislado (`ShowcaseAudio` con Web Audio API):**
  - Implementación de efectos de sonido táctiles ultra ligeros (cero latencia, generados en tiempo real sin archivos de audio externos ni descargas de red).
  - Restricción estricta y exclusiva a la sección del showcase interactivo en la landing page (`index.html`).
  - Clics táctiles discretos modulados para cambio de pestañas (`tab`), interacción con fichas y botones (`soft`) y avances de simulación (`step`).
  - Arpegio mayor armónico suave (Do6 - Mi6 - Sol6) al alcanzar y celebrar la meta de fondeo aprobada.
  - Botón de control rápido de sonido (🔊 / 🔇) incorporado en la cabecera del showcase (desktop y móvil) con persistencia de preferencia en `localStorage`.
  - Desbloqueo perezoso conforme a las directivas de reproducción automática de los navegadores.

### 🖱️ Nuevo Cursor Animado y Texto de Callout (`index.html`)
- **Actualización Visual de la Píldora de Interactividad:**
  - Sustitución del emoji de lápiz (`✏️`) por un cursor de flecha estilizado con ondas de clic concéntricas animadas (`fa-arrow-pointer` con pulso perimetral).
  - Texto actualizado con precisión a: `Haz click, es 100% interactiva!`.

---

## [v3.7.2] - 2026-11-15

### ⏱️ Fase 1: Control de Reproducción Inteligente del Showcase Interactivo (`index.html`)
- **Detección Estricta de Foco Central en Pantalla con `IntersectionObserver`:**
  - Se eliminó el arranque prematuro en la carga inicial de la página cuando el usuario aún está leyendo el titular o la cabecera superior.
  - La maqueta interactiva ahora espera a que el usuario haga scroll y quede **completamente centrada (al menos 50% visible)** en la pantalla para iniciar.
  - Al entrar en foco por primera vez, arranca **garantizadamente en $t = 0$ desde la Pestaña 1 (Dashboard & Métricas)**, asegurando que el visitante disfrute la presentación y los gráficos explicativos sin perderse nada.
  - Si el usuario hace scroll hacia arriba o hacia abajo saliendo del foco visual, el tour se **pausa automáticamente de inmediato**, congelando las barras de progreso para no desperdiciar ciclos ni avanzar desatendido.
  - Al regresar a enfocar la maqueta, la reproducción se **reanuda fluidamente** desde el punto exacto donde se congeló.

### ✏️ Fase 2: Flecha Exterior Dibujada & Énfasis de Interactividad (`index.html`, `css/styles.css`)
- **Llamado de Atención Exterior Orgánico:**
  - Incorporada píldora flotante exterior (`#showcase-interactive-callout`) con el texto: `✏️ ¡Haz clic aquí, es 100% interactiva!`.
  - Flecha curva SVG estilo rotulador dibujado a mano con trazo punteado (`stroke-dasharray="4 2.5"`) en verde esmeralda resplandeciente apuntando a los controles interactivos de la ventana.
  - Animación suave de respiración y resplandor (`callout-pulse-fade`), colocada en el espacio de aire exterior sin obstruir insignias ni titulares.
  - Al hacer clic en cualquier pestaña o control interactivo, el callout se desvanece de forma suave e irreversible (`opacity: 0, translateY`) para permitir una interacción limpia sin estorbos.

### 🔄 Fase 3: Rediseño In Situ de "Registro de Trades" y "Rendimiento Mensual" (`index.html`, `css/styles.css`)
- **Registro de Trades — Transición Deslizante In Situ:**
  - Se eliminó la tabla vertical redundante y la lista móvil sobredimensionada que empujaban el análisis técnico y los gráficos de antes/después fuera del campo visual.
  - Se implementó un selector de 4 fichas interactivas (`chip-trade-1` .. `chip-trade-4`) con estadísticas en vivo de cada operación (XAUUSD +2.14%, EURUSD -0.40%, GBPJPY +1.28%, US30 +1.82%).
  - Se incorporó la fila de bitácora oficial (`#trade-active-journal-strip`) que expone los metadatos de la operación (Fecha, Activo, Sesión, Tipo de Orden, Pips, Ratio R:R, Estado y PnL).
  - Integración de animación de deslizamiento in situ (`@keyframes trade-slide-in`, `.anim-trade-slide`): al interactuar o durante el tour automático ($t=0, 2400, 4800\text{ ms}$), la tarjeta se desliza suavemente en el mismo lugar sin que el usuario tenga que hacer scroll. Altura compactada a ~539px.
  - **Corrección de Legibilidad en Fichas Activas (Modo Oscuro & Claro):** Se eliminó el fondo verde chillón sólido que volvía ilegible el texto rojo de pérdida (`-$400.00`, `-0.40%`). Ahora la ficha seleccionada se resalta con superficie elevada, borde esmeralda con resplandor suave y tipografía de alto contraste tanto en tema oscuro como en tema claro.
- **Rendimiento Mensual — Despliegue de Mes Directo In Situ:**
  - Se eliminó por completo el bloque inferior desconectado (`#showcase-month-inspector`) que hacía la vista excesivamente larga y confusa.
  - Se integró el desglose de métricas detalladas (`.monthly-month-details`) directamente dentro de cada una de las 12 tarjetas de mes (`#month-card-1` .. `#month-card-12`), replicando con fidelidad el comportamiento nativo de la aplicación.
  - Reglas de posicionamiento inteligente adaptativo: las filas superiores se despliegan hacia abajo, las filas inferiores se despliegan hacia arriba, y las columnas se alinean para evitar desbordamientos. Altura compactada a ~483px sin necesidad de scroll.
  - **Corrección en Tema Claro (`html.light`):** Se corrigió la visualización del desplegable mensual en modo claro: fondo blanco pulido (`#ffffff`), borde esmeralda suave, tarjetas de métricas en slate claro (`#f8fafc`), títulos oscuros de alta legibilidad (`#0f172a`) y sombras suaves.

### 🏆 Fase 4: Recorrido Completo de los 4 Trades en Auditoría de Fondeo (`index.html`)
- **Secuencia Integral de la Auto-Reproducción de Fondeo:**
  - Se corrigió el motor de stories (`TAB_STORY_CONFIGS.propfirm`) que anteriormente saltaba bruscamente del Paso 1 al Paso 4, omitiendo los pasos intermedios y mostrando solo 2 operaciones antes de concluir.
  - Ahora la reproducción automática ejecuta la secuencia completa y fluida trade a trade:
    - **Paso 0 ($t = 0\text{ ms}$):** Configuración de parámetros iniciales cargados (0/5 Días, Balance $100,000, 0.0% progreso).
    - **Paso 1 ($t = 1,400\text{ ms}$):** **Trade 1 (Día 1):** XAUUSD Compra `+$2,400.00` (`+2.40%`), colchón diario intacto al 4.7% libre, progreso al 24.0%.
    - **Paso 2 ($t = 4,200\text{ ms}$):** **Trade 2 (Día 2):** US30 Compra `+$2,850.00` (`+2.85%`), supera el 50% de la meta en balance `$105,250.00`.
    - **Paso 3 ($t = 7,000\text{ ms}$):** **Trade 3 (Día 3):** Stop Loss Disciplinado `-$600.00` (`-0.60%`), demostrando en vivo la protección anti-tilt y el blindaje de capital con insignia ámbar `🛡️ PÉRDIDA CONTROLADA (SEGURO)`.
    - **Paso 4 ($t = 9,800\text{ ms}$):** **Trade 4 (Día 4):** GBPJPY Compra `+$3,100.00` (`+3.10%`), balance `$107,750.00` (77.5% de la meta), con badge de alerta `⚡ A 1 TRADE DE LA META`.
    - **Paso 5 ($t = 12,600\text{ ms}$):** **Meta Alcanzada (Día 5):** Salto final a 100% de la meta (`+$10,200.00` / `+10.20%`), 5/5 días cumplidos, insignia `👑 CUENTA FONDEADA APROBADA` y despliegue del modal de felicitaciones con trofeo animado, desglose cuantitativo y lluvia de confeti.
    - **Cierre Suave ($t = 17,800\text{ ms}$):** Cierre automático del modal de celebración mediante `closePhaseCelebrationModal()`, permitiendo un ciclo fluido de 18.5 segundos antes de retornar a la Pestaña 1.
  - Sincronización limpia entre el tour automático y la interacción manual para evitar saltos o desincronizaciones de estado.

---

## [v3.7.1] - 2026-11-15

### 🎨 Sincronización Cromática de Marca en Modo Backtesting (`app.html`, `js/app.js`)
- **Acento Dinámico de "Trade" según Modo Operativo:**
  - Se vinculó el elemento de acento con `id="main-header-trade-accent"` y clases de transición suave `transition-colors duration-200`.
  - En modo **Backtesting**, el acento `"Trade"` transmuta a **Azul Eléctrico** (`text-blue-400`), consolidando una armonía visual 100% coherente con el isotipo "A" azul y la insignia `BACKTESTING`.
  - En modo **Cuenta Real**, el acento `"Trade"` regresa suavemente a **Verde Esmeralda** (`text-emerald-400`), sincronizado con el isotipo esmeralda y el badge `PRO DASHBOARD`.

---

## [v3.7.0] - 2026-11-15

### 👑 Rebranding Oficial a "AsTrade" & Rediseño de Identidad Visual de Élite
- **Evolución de Marca a AsTrade (`index.html`, `app.html`):**
  - Adopción del nuevo nombre oficial **AsTrade** con descriptor: *"AsTrade — Plataforma de Analítica & Bitácora de Trading Profesional"*.
  - Tratamiento tipográfico con acento cromático: `As` en blanco y `Trade` en verde esmeralda (`As<span class="text-emerald-400">Trade</span>`).
- **Rediseño del Isotipo Oficial Fiel a la Referencia Visual (`assets/logo/astrade-mark.svg`):**
  - Modelado geométrico del monograma "A" compuesto por dos piezas armónicas:
    1. **Arco Arquitectónico & Pierna Derecha:** Cúpula superior suavemente redondeada con pilar derecho diagonal sólido que asienta en una base plana con esquinas suavizadas, finalizando el lado superior izquierdo con un corte en ángulo diagonal nítido.
    2. **Ola de Impulso / Barra Dinámica (S-Curve):** Cinta continua que se origina en el pie inferior izquierdo, asciende y fluye horizontalmente como una onda de tendencia alcista cruzando el contraespacio interior hacia la pierna derecha, separada de la pierna superior por una ranura negativa paralela de 20px.
  - **Tile de Aplicación & Favicon Squircle (`assets/logo/astrade-app-icon.svg`, `favicon.svg`):**
    - Contenedor squircle oscuro (`#0b0f19` a `#111827`), resplandor radial esmeralda ambiental y anillo orbital circular translúcido, fiel a la referencia a 16px/32px/64px.
  - **Adaptación Cromática Contextual en Dashboard (`js/app.js`):**
    - En modo **Cuenta Real**, el isotipo irradia gradiente Verde Esmeralda (`#059669` → `#10b981` → `#34d399`) con borde esmeralda.
    - En modo **Backtesting**, el isotipo conmuta dinámicamente a Azul Oceánico (`#1d4ed8` → `#3b82f6` → `#60a5fa`) con borde azul translúcido.
  - **Auditoría Técnica & Kit de Producción (`export_variants.py`):**
    - Puntuación 83/100 en `svg_audit.py` sin errores geométricos.
    - Generación y despliegue del set completo de favicons (`favicon.ico`, `favicon.svg`, `apple-touch-icon.png`, `site.webmanifest`) y variantes monocromáticas (`black`, `white`, `mono`).
- **Actualización Integral de Puntos de Contacto:**
  - **Landing Page (`index.html`):** Nueva cabecera con el isotipo SVG, mobile showcase mockup, footer institucional y actualización del descargo de responsabilidad legal y regulatoria.
  - **Panel de Usuario (`app.html`):** Cabecera principal actualizada a `AsTrade PRO DASHBOARD` con el nuevo isotipo vectorial.
- **Continuidad y Cero Pérdida de Datos:**
  - Preservación total de las claves de almacenamiento local (`localStorage`) e infraestructura de base de datos para garantizar que las sesiones activas, cuentas de fondeo y registros de trades de los usuarios existentes se mantengan 100% intactos.

### 🐛 Corrección en Alternancia de Modo Backtesting (`app.html`, `js/app.js`)
- **Restauración de `main-header-icon` y Programación Defensiva:**
  - Se restauró el identificador `id="main-header-icon"` sobre el contenedor del nuevo logotipo en `app.html`.
  - Se añadieron comprobaciones seguras `if (mainIcon)` en `setMode()` en `js/app.js`, erradicando el error `TypeError: null` que detenía la ejecución de la función y bloqueaba la carga de las sesiones de backtest.
  - Ahora alternar entre **Cuenta Real** y **Backtesting** transiciona de forma instantánea, adaptando el título a *"Backtest Sessions"*, la pestaña a *"Tus Sesiones"*, ocultando los controles de cuenta real y renderizando todas las sesiones de simulación de forma limpia.

---

## [v3.6.7] - 2026-11-15

### 🃏 Baraja de Cartas 3D Interactiva con Rotación Fluida (3D Pricing Card Stack)
- **Escenario 3D con Perspectiva y Física Elástica (`index.html`, `css/styles.css`):**
  - Implementación de un escenario 3D (`perspective: 1200px`, `transform-style: preserve-3d`) para las 4 tarjetas de precios.
  - La tarjeta activa se sitúa al frente con escala completa, resplandor ambiental y micro-animaciones en cascada para cada una de sus características.
  - Las tarjetas secundarias reposan a los costados y detrás en capas tridimensionales con rotación sutil (`rotateY(±14deg)`), profundidad z y translucidez elegante, invitando a la exploración táctil.
  - **Ajuste de Proporciones y Altura Esbelta:** Calibración de altura a 415px (reduciendo 135px de espacio vacío vertical entre beneficios y botón de acción) para un acabado balanceado y compacto.
- **Sistema de Control Multicanal y Gestual:**
  - **Tabs Segmentadas:** 4 pestañas interactivas superiores con indicadores de ahorro y barra de progreso animada sincronizada con la auto-rotación.
  - **Clic Directo en Tarjetas:** Tocar cualquier tarjeta del fondo la traslada fluidamente hacia el frente mediante curvas de transición elástica (`spring cubic-bezier`).
  - **Flechas Flotantes Laterales:** Botones prev/next para navegación ágil de escritorio.
  - **Control Gestual Táctil (Swipe):** Detección nativa de gestos `touchstart`/`touchend` para deslizar entre planes en dispositivos móviles y tabletas.
  - **Auto-Rotación Inteligente:** Rotación automática demostrativa cada 5 segundos que se pausa temporalmente al posar el cursor y se desactiva permanentemente en el momento en que el usuario interactúa manualmente con cualquier control.
- **Micro-Animaciones en Cascada (Staggered Benefits):**
  - Cada vez que una tarjeta pasa al frente, sus 5 viñetas de valor se animan de forma secuencial y escalonada con checks luminosos.
- **Garantía Visual y Contrastes en Modo Claro / Oscuro:**
  - Estilos específicos de alto contraste para modo claro (`#ffffff`, bordes `#e2e8f0`, textos `#0f172a` y degradados de acento), asegurando legibilidad absoluta en ambos temas.

### 💳 Integración de Stripe y Nueva Estructura de 4 Planes de Precios
- **Stripe como Pasarela Oficial de Tarjetas (`index.html`, `app.html`, `js/payments.js`):**
  - Se configuró Stripe como el procesador principal para tarjetas de crédito y débito (Visa, Mastercard, Apple Pay, Google Pay) con enlaces directos de pago seguros y certificación PCI Service Provider Nivel 1.
  - Actualización de textos en FAQs, insignias de seguridad, avisos de reembolso y modales legales.
  - Actualización del entorno de simulación interactiva a *Stripe Checkout (Sandbox)*.
- **Cuatro Opciones de Suscripción con Desglose de Ahorros (`index.html`):**
  - **Mensual:** $25 USD / mes (Tarifa base flexible).
  - **Trimestral:** $70 USD ($23.33/mes &bull; Ahorras $5 USD / 7%).
  - **Semestral:** $135 USD ($22.50/mes &bull; Ahorras $15 USD / 10% &bull; *Opción Destacada*).
  - **Anual:** $250 USD ($20.83/mes &bull; Ahorras $50 USD / 17% &bull; *Mayor Ahorro*).
- **Rediseño Bento Glassmorphism & Suite SaaS Premium (`index.html`, `css/styles.css`):**
  - **Estética Glassmorphism:** Fondo translúcido con desenfoque (`backdrop-blur-xl`), bordes reactivos al cursor y resplandor ambiental (*ambient glow*) esmeralda de fondo.
  - **Jerarquía Asimétrica:** Plan Semestral ($135 USD) transformado en tarjeta Hero con borde esmeralda luminoso, elevación y botón interactivo; plan Anual ($250 USD) destacado con acentos ámbar de máximo ahorro; y planes Mensual y Trimestral con diseño sobrio y moderno.
  - **Beneficios Directos por Tarjeta:** Cada plan incorpora su propia lista de 4 a 5 viñetas de valor clave con micro-checks vectoriales estilizados.
  - **Optimización de Espacio:** Se eliminó el bloque inferior de características para dar lugar a una franja compacta de garantías (7 días de prueba, cancelación en 1 clic) y métodos de pago (Visa, Mastercard, USDT).
  - **Compatibilidad Dual:** Perfeccionamiento de contrastes y degradados tanto para Modo Oscuro como para Modo Claro.
- **Módulo de Pagos y Checkout (`js/payments.js`, `app.html`):**
  - Registro de los 4 intervalos (`month`, `quarter`, `semester`, `year`) en `PAYMENTS_CONFIG.pricing` y `PAYMENTS_CONFIG.stripe.paymentLinks`.
  - Soporte de 4 botones de selección rápida en el modal de checkout de la aplicación.

---

## [v3.6.6] - 2026-11-05

### 🔒 Unificación Completa de la Prueba Gratuita a 7 Días
- **Alineación de Autenticación y Duración de Sesión (`js/auth.js`):**
  - Se actualizó la constante central `TRIAL_DURATION_DAYS` de 14 a **7**.
  - Registro de usuarios locales configurado con expiración a 7 días y plan `"Pro Trial (7 días)"`.
- **Actualización de Pasarelas y Mensajes de Modo Solo Lectura (`js/payments.js`):**
  - Corrección de fallback de días restantes a 7 días.
  - Actualización del mensaje de aviso al vencer el período a *"Tu período de prueba de 7 días ha finalizado"*.
  - Enlace de prueba con Stripe actualizado a `test_month_7days_trial`.
- **Documentación del Esquema de Base de Datos (`supabase_schema.sql`):**
  - Comentarios del script actualizados para reflejar el intervalo de 7 días en el trigger de nuevos registros.

---

## [v3.6.5] - 2026-11-04

### 🚀 Flujo 1-Click Maestro Autónomo en Google Colab con Checkpoints & Empaquetado Ligero
- **Arquitectura 1-Click de Inicio a Fin (`TradingJournalPro_VideoGenerator_Colab.ipynb`):**
  - Consolidación del flujo en una **única celda maestra auto-suficiente** que ejecuta todo el pipeline de producción sin intervención manual:
    1. Montaje automático de Google Drive (`/content/drive/MyDrive`).
    2. Doble detección de recursos: Extrae `trading_saas_bundle.zip` o sincroniza desde `/MyDrive/trading-saas` (con fallback de clonado desde GitHub).
    3. Instalación desatendida de FFmpeg, Chromium Headless, Playwright, Edge-TTS y mutagen.
    4. Levantamiento de servidor HTTP local multi-hilo en segundo plano.
    5. Auditoría y síntesis fonética en inglés de las 30 escenas con `es-MX-JorgeNeural`.
    6. Renderizado modular con **Checkpoints Inteligentes**: Detecta videos ya generados en Drive y los salta automáticamente para ahorrar tiempo en reconexiones.
    7. **Aislamiento Total contra Conflicto de AsyncIO en Colab:** Se migró la invocación de Playwright a un subproceso desacoplado del bucle de eventos de IPython, erradicando el error `Playwright Sync API inside the asyncio loop` y garantizando compatibilidad nativa multiplataforma (Linux/Ubuntu/Colab con Chromium headless y banderas `--no-sandbox`).
    8. Mezcla Lo-Fi (-24 dB) y depósito directo de los videos MP4 1080p y miniaturas en `/MyDrive/TradingJournalPro_Tutorials_YouTube/`.
- **Script de Empaquetado Automático para Drive (`scripts/package_for_drive.py`):**
  - Genera un archivo ZIP ultra-optimizado de solo 12.8 MB (`trading_saas_bundle.zip`) que excluye artefactos temporales y librerías pesadas para subirse a Google Drive en segundos.
- **Reproductor HTML5 de Auditoría en Vivo:**
  - Selector de video integrado para reproducir cualquier tutorial en pantalla completa directamente dentro de Colab antes de publicarlo en YouTube.

---

## [v3.6.4] - 2026-11-03

### ☁️ Estudio en la Nube de Google Colab para Generación de Videos de YouTube
- **Libreta Oficial de Google Colab (`TradingJournalPro_VideoGenerator_Colab.ipynb`):**
  - Diseñada para renderizar los 5 videos tutoriales para YouTube en resolución 1080p (Full HD) de forma 100% remota en los servidores de Google, eliminando caídas de frames y carga en computadoras locales con recursos limitados.
  - **Botón Directo "Open in Colab"** integrado en el encabezado.
  - **Integración con Google Drive (`/content/drive/MyDrive/TradingJournalPro_Tutorials_YouTube/`):** Almacena automáticamente los videos MP4 finales y sus correspondientes miniaturas en alta resolución en la nube del usuario.
  - **Entorno Automático en Linux/Ubuntu:** Instalación desatendida de FFmpeg, Chromium Headless, Playwright, Edge-TTS y mutagen.
  - **Motor Modular de Grabación Sincronizada (`scripts/render/render_modular_tutorials.py`):**
    - Grabación escena por escena con duración idéntica a su locución para erradicar cualquier desincronización entre audio y video.
    - **Efecto Spotlight Profesional:** Máscara oscura al 65% con recorte y borde neón esmeralda (`#10b981`) que resalta los botones y métricas activas.
    - **Cursor Virtual & Ripple:** Puntero institucional con suavizado cúbico y animación de pulso verde en cada clic.
    - **Zoom Dinámico Pan & Zoom (1.4x a 1.6x):** Transiciones fluidas a formularios de trades, curva de equidad, calendario y panel de riesgo.
    - **Lower-Third Badges:** Tarjetas flotantes translúcidas con icono de paso y subtítulo explicativo de cada acción.
    - **Música de Fondo Lo-Fi:** Mezcla estéreo continua a -24 dB mediante bucle nativo sin saturación de memoria.
  - **Panel Interactivo de Renderizado:** Selector desplegable para renderizar tutoriales individuales (`Tutorial 1`, `Tutorial 2`, `Tutorial 3`, `Tutorial 4`, `Tutorial 5`) o la serie completa en bucle.
  - **Reproductor HTML5 Integrado:** Permite visualizar y auditar cualquier video generado en pantalla completa directamente dentro de Colab antes de descargarlo o subirlo a YouTube.
- **Sincronización Exacta de Capítulos en YouTube (`media/youtube_tutorials/GUIA_PUBLICACION_OFICIAL_YOUTUBE.md`):**
  - Ajuste de marcas de tiempo y capítulos de YouTube en los 5 tutoriales para coincidir exactamente con los audios de 2m 26s a 2m 36s de `manifest.json`.

---

## [v3.6.3] - 2026-11-03

### 🎬 Suite Oficial de Empaquetado y Publicación para YouTube
- **Diseño y Renderizado de 5 Miniaturas Oficiales en 1920x1080 PNG (`media/youtube_tutorials/thumbnails/`):**
  - Creadas con estética premium de trading institucional en fondo oscuro (`#0a0f1d`), cuadrícula técnica sutil, marcos esmeralda (`#10b981`), badges de alto impacto visual (CTR booster) y mockups flotantes de alta fidelidad:
    - `thumb_01.png`: *Onboarding y Configuración de Cuenta de Fondeo* (Badge "REGLAS 5% / 10%", tarjeta visual de cuenta $100K y reglas de evaluación).
    - `thumb_02.png`: *Registro de Trades y R:R Automático* (Badge "RATIO 1:2.5 CALCULADO", modal de orden en XAUUSD con stop loss y take profit en tiempo real).
    - `thumb_03.png`: *Laboratorio de Backtesting y Simulador de Payouts* (Badge "PROFIT SPLIT 90%", balance liquidado, desglose de cobro al trader y certificado de aprobación).
    - `thumb_04.png`: *Dashboard Institucional y Calendario de Rentabilidad* (Badge "WIN RATE 68% + DÍAS VERDES", curva de equidad ascendente y calendario mensual verde).
    - `thumb_05.png`: *Auditoría Anti-Quiebre y Blindaje de Drawdown* (Badge "PROTECCIÓN DRAWDOWN DIARIO", termómetro de drawdown con aguja indicadora y margen seguro disponible).
- **Guía Maestra Oficial de Publicación (`media/youtube_tutorials/GUIA_PUBLICACION_OFICIAL_YOUTUBE.md`):**
  - Documentación exhaustiva lista para copiar y pegar en YouTube Studio.
  - Títulos optimizados para el algoritmo (alto CTR y búsqueda orgánica en trading de prop firms).
  - Descripciones completas enriquecidas con el enlace de registro con 14 días gratis (`https://tradingjournalpro.pages.dev`), redes sociales oficiales, beneficios y llamadas a la acción.
  - 18 etiquetas / tags estratégicos seleccionados por cada uno de los 5 videos.
  - Estructura oficial de marcas de tiempo / capítulos de YouTube para habilitar capítulos automáticos.

---

## [v3.6.2] - 2026-11-03

### 🎯 Optimización de Barra de Navegación: Botón Compacto y Marquesina en Badge de Cuenta
- **Botón 'Nueva Entrada' Compacto con Despliegue Flotante hacia la Izquierda (`app.html`, `css/styles.css`, `js/app.js`):**
  - El botón `#btn-new-trade` se muestra contraído por defecto ocupando solo 34px (icono `+`).
  - Al pasar el cursor (`:hover`), se expande suavemente hacia la izquierda mostrando *"Nueva Entrada"* sobreponiéndose en una capa superior (`z-index: 30`) sin alterar el espacio del DOM ni empujar elementos.
- **Pestaña de Cuenta con Ancho Fijo y Marquesina Continua (`app.html`, `css/styles.css`, `js/app.js`):**
  - El badge `#active-account-badge` tiene un ancho fijo equilibrado de 125px.
  - Si el nombre de la cuenta o sesión supera el espacio visible, se activa una animación de marquesina continua en bucle que recorre el texto hacia la izquierda y reaparece por la derecha.
  - Al hacer hover sobre el badge, la animación se pausa y se muestra el `title` con el nombre completo.
- **Prevención de Salto de Línea en Barra de Pestañas (`app.html`):**
  - Se fijó la barra de navegación en una sola línea (`sm:flex-nowrap`) con scroll horizontal suave (`overflow-x-auto no-scrollbar`), evitando que los controles de la derecha bajen a una segunda fila.

---

## [v3.6.1] - 2026-11-03

### 📅 Apertura Contextual del Calendario Diario en Backtesting con Aislamiento Estricto
- **Apertura Referencial Inteligente en Backtesting (`js/app.js`):**
  - El Calendario Diario (`#section-calendar`) en Backtesting ahora se posiciona automáticamente en el mes y año de inicio de la sesión o en la fecha del último trade registrado, mediante la función `getBacktestEntryReferenceDate(sessionId)`.
  - Deja de abrir por defecto en el mes y año presente dentro de simulaciones históricas pasadas.
  - Se eliminó la etiqueta indicadora *"Hoy"* en las celdas del calendario para Backtesting, ya que carece de sentido en simulaciones históricas.
- **Aislamiento Total e Independencia de Cuentas Reales:**
  - Se implementó seguimiento de contexto separado (`dailyCalendarSessionContextId` para sesiones de backtesting y `dailyCalendarRealAccountContextId` para cuentas reales).
  - En **Cuentas Reales**, el Calendario Diario permanece 100% inalterado: continúa abriendo en la fecha y mes actuales del sistema con el indicador *"Hoy"* activo.
  - Ni la navegación a Dashboard & Métricas ni el Rendimiento por Mes sufren interferencias.
- **Tolerancia a Fallos y Población Defensiva:**
  - Se garantiza que el selector de mes siempre contenga sus 12 opciones completas antes de asignar valores, evitando estados vacíos o `NaN`.
  - El renderizado del calendario diario se ejecuta dentro de un bloque `try/catch` para blindar la ejecución general de la app ante cualquier eventualidad.

---

## [v3.6.0] - 2026-11-03

### 🏆 Reglas de Simulación de Fondeo Integradas en Dashboard (Exclusivo Backtesting)
- **Visualización Superior en Dashboard & Métricas (`app.html`):**
  - Se reubicó el contenedor `#fondeo-panel` directamente en la cabecera de la sección **Dashboard & Métricas** (`#section-dashboard`), ubicándose sobre los controles de balance y gráficas para sesiones de evaluación.
- **Aislamiento y Filtro Estricto por Modalidad (`js/app.js`):**
  - **Solo Backtesting en Modo Fondeo:** Las tarjetas de fase, drawdown diario/máximo, consistencia, días mínimos y retiros simulados se despliegan únicamente cuando `currentMode === "backtesting"` y la sesión tiene `mode === "fondeo"`.
  - **Trading Libre Limpio:** Si la sesión de backtesting es de trading libre, el panel se oculta y vacía automáticamente, manteniendo la vista despejada.
  - **Cuentas Reales 100% Inalteradas:** Las cuentas reales no muestran jamás este panel. Conservan su pestaña dedicada *"Metas"*, el panel de objetivos (`#account-goal-panel`), su rendimiento por mes, calendario diario y navegación original sin ninguna interferencia.
  - **Tolerancia a Fallos:** Incorporación de bloques `try/catch` defensivos en el renderizado de reglas para blindar el flujo de navegación de la aplicación ante cualquier imprevisto.

---

## [v3.5.9] - 2026-11-03

### 🔄 Reversión y Restauración de Estabilidad en la Aplicación
- **Restauración de la Navegación y Vistas de la App (`js/app.js` y `app.html`):**
  - Se deshicieron las modificaciones introducidas en el cálculo de fechas de backtesting y la reubicación del panel de fondeo que provocaban interferencias entre Cuentas Reales y Backtesting.
  - Se restauró el funcionamiento original y estable de:
    1. **Navegación al Dashboard:** Al hacer clic en *"Métricas"* en una cuenta real o en *"Empezar"* en una sesión de backtesting, la vista transiciona de forma inmediata al Dashboard & Métricas sin quedar bloqueada en la lista de cuentas/sesiones.
    2. **Rendimiento por Mes:** La sección vuelve a renderizar correctamente todos los meses y estadísticas históricas.
    3. **Calendario Diario:** Se restablece la visualización sincronizada del mes actual con el indicador de fecha presente (*"Hoy"*).
    4. **Separación de Modos:** Cuentas Reales y Backtesting conservan su comportamiento original aislado.
- **Preservación Integral de la Landing Page (`index.html`):**
  - Se mantuvieron al 100% las mejoras de la landing page: el nuevo auto-tour guiado con celebración de cuenta fondeada aprobada, la sección de precios compacta de ancho completo (3 tarjetas lado a lado con banner de funcionalidades sin scroll) y la duración de la prueba a 7 días.

---

## [v3.5.8] - 2026-11-03

### 🏷️ Actualización de Nombres de Pestañas en Showcase Interactivo
- **Normalización de Nombres en la Demo de la Landing Page (`index.html`):**
  - **Pestaña 1:** Se actualizó de `"1. Dashboard & Equidad"` a `"1. Dashboard & Métricas"`, alineándola con el nombre oficial de la plataforma.
  - **Pestaña 3:** Se actualizó de `"3. Calendario Mensual"` a `"3. Rendimiento Mensual"`, homogeneizando los títulos de navegación tanto en escritorio como en móviles y barras de progreso story.

---

## [v3.5.7] - 2026-11-03

### 💎 Rediseño Responsivo y Compacto de Tarjetas de Precios (Full-Width)
- **Eliminación de la Tarjeta Estirada Verticalmente:**
  - Se reemplazó el contenedor estrecho y alargado (`max-w-md`) de la sección de precios (`#precios`), el cual requería hacer scroll vertical para ver el botón de acción, la garantía y las insignias de pago.
- **Distribución Horizontal de 3 Planes Lado a Lado (`max-w-5xl`):**
  - Se distribuyen en 3 columnas en escritorio (`md:grid-cols-3`):
    1. **1 Mes ($19/mes):** Opción mensual flexible sin ataduras.
    2. **3 Meses ($16/mes · -15%):** Plan destacado con borde esmeralda e insignia `"⭐ Más Elegido"`.
    3. **12 Meses ($13/mes · -30%):** Opción anual con insignia `"🚀 Mejor Valor"` y ahorro de $72.
  - Cada tarjeta cuenta con su propio botón de acción directo `"Comenzar 7 Días"`, vinculando la selección del ciclo preferido.
- **Banner Horizontal Unificado de Funcionalidades:**
  - Debajo de las 3 tarjetas se integró un banner de ancho completo con las 8 características Pro en 4 columnas (`lg:grid-cols-4`), demostrando con claridad que todos los ciclos tienen acceso al 100% de la plataforma desbloqueada sin muros de pago entre planes.
  - Incluye la garantía de prueba de 7 días y los métodos de pago aceptados (Visa, Mastercard, USDT).
- **Ajuste en una Sola Pantalla (No Scroll):**
  - La altura total de la sección de precios se redujo más de un 55%, logrando que el título, los 3 planes, precios, botones, lista de funcionalidades y garantías queden completamente visibles en pantalla en monitores y laptops estándar sin requerir scroll.
- **Optimización Responsive para Celulares:**
  - En móviles las 3 tarjetas se presentan en formato compacto y ligero (~115px cada una), evitando el scroll repetitivo y manteniendo un flujo limpio y táctil para cualquier dispositivo.
- **Consistencia en Pagos:**
  - Actualización del texto descriptivo mensual en `js/payments.js` a 7 días de prueba.

---

## [v3.5.6] - 2026-11-03

### 🎬 Recorrido Narrativo Auto-Tour del Showcase y Duración de Prueba a 7 Días
- **Narrativa Continua del Auto-Tour en la Landing Page:**
  - El recorrido guiado automático del showcase se reestructuró para contar una historia completa y fluida:
    1. **Fase 1 (A Ciegas - Caos):** Muestra el estado inicial con curva descendente roja, drawdown descontrolado y diagnóstico de revenge trading.
    2. **Fase 2 (15 Trades - Filtros):** Transiciona a la optimización, eliminando sesiones tóxicas (Asia) y mostrando la recuperación del drawdown.
    3. **Fase 3 (Bitácora Pro - Consistencia):** Activa la operativa con checklist institucional y ejecuta la simulación de trades en vivo (US30 y XAUUSD) elevando la equidad y acumulando +$4,850.
    4. **Pestañas 2 y 3 (Trades y Calendario):** Recorre el registro detallado con checklist visual y el mapa de calor mensual.
    5. **Pestaña 4 (Auditoría de Fondeo & Clímax):** Avanza por las reglas de evaluación hasta alcanzar la meta (+10.20%), desplegando el estatus `"👑 CUENTA FONDEADA APROBADA"`, confeti y la ventana de felicitaciones oficial de cuenta fondeada.
- **Pausa Inteligente Exclusiva por Clic o Salida del Viewport:**
  - Se eliminó la pausa por `mouseenter`, `mouseleave` y `touchstart`. La animación ya no se interrumpe al mover el cursor sobre la demo.
  - La auto-animación se detiene **únicamente** cuando el usuario interactúa explícitamente haciendo clic sobre controles/pestañas, o cuando se realiza scroll hacia abajo dejando de ver el showcase en la pantalla (se reanuda automáticamente al regresar al campo de visión).
- **Actualización de Prueba Gratuita a 7 Días:**
  - Se ajustó el período de prueba gratuita de 14 días a **7 días** de forma unificada en todo el sistema:
    - **Frontend & Landing Page (`index.html`):** Barra superior, encabezados, tarjetas de precios, preguntas frecuentes, garantías y modal de registro.
    - **App & Checkout Dual (`app.html`):** Pastilla de usuario, banner de solo lectura, modal de checkout y herramienta sandbox de restablecimiento.
    - **Lógica de Autenticación & Pagos (`js/auth.js`, `js/payments.js`, `js/supabase-client.js`):** Cálculo de `trial_ends_at` con `7 * 24 * 60 * 60 * 1000` y etiquetas descriptivas.
    - **Esquema de Base de Datos (`supabase_schema.sql`):** Trigger de nuevas suscripciones configurado con `now() + interval '7 days'`.

---

## [v3.5.5] - 2026-11-03

### 📅 Fecha de Referencia Histórica en Calendario Diario (Solo Backtesting)
- **Apertura Contextual en Calendario Diario:**
  - En el modo Backtesting, el mes y año iniciales del **Calendario Diario** ahora se calculan mediante la función `getBacktestSessionReferenceDate`:
    1. Si la sesión cuenta con operaciones, se sitúa automáticamente en el mes y año del **último trade registrado**.
    2. Si aún no cuenta con operaciones, toma como referencia la **fecha de inicio configurada o la fecha de creación de la sesión**.
  - Se elimina la apertura por defecto en la fecha del sistema real (ej. Noviembre 2026) que mostraba calendarios vacíos al simular datos de otros periodos.
- **Sincronización con Rendimiento por Mes:**
  - El selector de año de **Rendimiento por mes** también adopta la fecha contextual del backtest para mantener coherencia en todas las vistas temporales.
- **Inactivación de la Etiqueta 'Hoy' en Simulaciones Históricas:**
  - La insignia `"Hoy"` se restringe exclusivamente al modo de Cuentas Reales, evitando destacar días anacrónicos sobre simulaciones pasadas.
- **Cuentas Reales Inalteradas:**
  - Las Cuentas Reales siguen abriéndose en el mes y año presente con el indicador `"Hoy"` activo.

---

## [v3.5.4] - 2026-11-03

### 🏆 Reglas de Simulación de Fondeo Integradas en Dashboard (Solo Backtesting)
- **Restauración del Panel de Fondeo en Dashboard & Métricas:**
  - El panel completo de desafíos de fondeo (`#fondeo-panel`), con sus tarjetas de métricas de fase, drawdown diario/máximo, días mínimos, consistencia, historial de fases y retiros simulados, vuelve a mostrarse directamente en la parte superior de la sección **Dashboard & Métricas** en backtesting.
- **Filtro Exclusivo por Tipo de Sesión:**
  - Solo se visualiza en sesiones configuradas bajo **Simulación de fondeo**.
  - Si la sesión es de **Trading libre**, el panel de reglas permanece 100% oculto, preservando una visualización limpia enfocada en estadísticas y curva de balance.
  - La navegación de backtesting prescinde de la pestaña externa de "Metas", centralizando todo en el dashboard.
- **Integridad de Cuentas Reales Preservada:**
  - Las cuentas reales continúan operando exactamente como lo hacían: sus metas y reglas de prueba/fondeada/instantánea permanecen agrupadas en la pestaña dedicada *"Metas"*, sin alterar el dashboard de cuentas reales.

---

## [v3.5.3] - 2026-11-03

### 🕒 Unificación y Normalización Canónica de Nombres de Sesiones
- **Normalización Canónica de Sesiones (`normalizeSessionName`):**
  - Se unificaron los nombres de sesiones en desuso y abreviaturas hacia sus nombres canónicos actuales:
    - `"NY"`, `"new york"`, `"newyork"` $\rightarrow$ `"New York"`
    - `"London"`, `"londres"` $\rightarrow$ `"Londres"`
    - `"Pre London"`, `"pre-london"` $\rightarrow$ `"Pre Londres"`
    - `"Pre NY"`, `"pre-ny"`, `"pre new york"` $\rightarrow$ `"Pre New York"`
    - `"Asia"`, `"asian"`, `"asiatica"` $\rightarrow$ `"Asia"`
- **Migración y Sanitización Automática de Registros Históricos (`migrateLegacySessionNames`):**
  - Al cargar la bitácora (`loadDataForMode`), se analizan los trades almacenados (cuentas reales, backtesting y métricas globales) y se migran automáticamente los registros antiguos hacia las sesiones oficiales.
  - La sincronización en memoria, almacenamiento IndexedDB y guardado en la nube se ejecutan de manera transparente.
- **Consolidación en "Efectividad por Sesión" y Dashboard:**
  - El desglose de métricas por sesión agrupa ahora todas las operaciones bajo la sesión normalizada, eliminando filas divididas o duplicadas (ej. reuniendo las métricas de `NY` y `New York` en una sola fila consolidada de `New York`, e integrando `London` y `Londres` en `Londres`).
  - Tanto la tabla de registro de trades como la galería y los filtros de sesión utilizan el valor canónico normalizado.

---

## [v3.5.2] - 2026-11-03

### 🧹 Eliminación en Cascada de Balances de Cuentas Borradas
- **Eliminación en Cascada de Registros de Balance:**
  - Al borrar una cuenta real, ahora se eliminan automáticamente todos sus registros y columnas en el historial de **Seguimiento de Balances**.
  - Si un registro histórico contenía únicamente la cuenta eliminada, la fila completa se descarta de forma limpia tanto en el almacenamiento local como en la nube.
- **Saneamiento Automático de Cuentas Huérfanas:**
  - Se incorporó la función `cleanOrphanBalanceHistory()` que purga de forma reactiva cualquier rastro de cuentas previamente borradas (ej. cuentas de fases superadas o eliminadas como *Fondeo PropXP Fase 2*).
  - La tabla de seguimiento de balances ahora construye sus columnas exclusivamente a partir de las cuentas reales activas (`getRealBalanceHistoryAccounts`).

---

## [v3.5.1] - 2026-11-03

### 📋 Registro de Trades: Orden Cronológico Inverso (Trades más Recientes Primero)
- **Visualización Descendente en Registro de Trades:**
  - Las operaciones en la tabla de la bitácora ahora se presentan en orden cronológico inverso (los trades más nuevos y recientes aparecen en la primera fila superior).
  - Integridad histórica preservada: el cálculo acumulativo de rendimiento (`ACUMULADO`) y balance proyectado (`BALANCE`) se procesa cronológicamente antes de la inversión, garantizando que cada trade conserve su balance y resultado acumulado histórico exacto.
  - Optimización de rendimiento DOM: renderizado de filas por lote (`map().join("")`), eliminando re-parseos innecesarios en la tabla.

---

## [v3.5.0] - 2026-11-02

### 🎯 Eliminación de KPIs Duplicados: Profit Factor y R:R Concentrados en 'Objetivos & Distribución'
- **Remoción de Duplicados en la Fila Superior de KPIs:**
  - Se eliminaron las tarjetas redundantes de *"Profit Factor"* y *"Promedio RR"* de la barra superior de métricas del Dashboard.
  - Ambas métricas se concentran exclusivamente en el bloque contiguo de *"Objetivos & Distribución"*, evitando duplicación de datos innecesaria.
- **Cuadrícula Superior Rediseñada a 4 Métricas Clave:**
  - La fila superior ahora se organiza en una cuadrícula simétrica de 4 KPIs (`grid-cols-2 lg:grid-cols-4 gap-4`):
    1. Retorno Total
    2. Efectividad Global (con desglose de trades Ganados / Perdidos / BE)
    3. Max Drawdown
    4. Mejor / Peor Trade
  - Mayor amplitud visual, legibilidad optimizada y diseño equilibrado en todas las resoluciones.

---

## [v3.4.9] - 2026-11-02

### 📐 Cuadrícula de 4 Tarjetas por Fila, Marquesina en Nombres Largos y Balances Simplificados
- **Cuadrícula Optimizada para 4 Tarjetas por Fila:**
  - Se actualizó la cuadrícula principal de cuentas a `grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4`.
  - Se eliminó el espacio vacío excesivo en el interior de cada tarjeta reduciendo el ancho y compactando el espaciado interno (`gap-x-2`, `p-3.5 sm:p-4`), permitiendo acomodar 4 tarjetas por fila en pantallas de escritorio.
- **Efecto Marquesina Suave en Nombres Extensos al Pasar el Cursor:**
  - Los nombres largos se muestran recortados con puntos suspensivos (`...`) por defecto.
  - Al posar el cursor sobre la tarjeta, si el texto excede el ancho disponible, se desplaza suavemente de derecha a izquierda revelando el nombre completo y pausando en los extremos sin desbordar ni romper la tarjeta (`overflow-hidden`).
- **Simplificación Inteligente de Balances Iniciales Redondos:**
  - Se implementó la función `formatCompactBalance`: los balances redondos en miles o millones se presentan de forma compacta (ej. `1000` -> `1k`, `2500` -> `2.5k`, `3000` -> `3k`, `1000000` -> `1M`), manteniendo el valor exacto accesible en el tooltip al pasar el cursor.

---

## [v3.4.8] - 2026-11-02

### 🗂️ Tarjetas de Cuenta Compactas: Menú de Ajustes ⋮ y Micro-Chips de Reglas en un Renglón
- **Eliminación del Encabezado 'Cuentas sin agrupar':**
  - Se eliminó la etiqueta divisoria intermedia *"CUENTAS SIN AGRUPAR"* en la vista principal de cuentas reales.
  - Las tarjetas de cuenta ahora se posicionan inmediatamente debajo de la barra de acciones superior, elevando el contenido y logrando una interfaz mucho más limpia, compacta y directa.
- **Nombre de la Cuenta en la Cabecera Superior (Junto al Menú ⋮):**
  - El nombre de la cuenta ahora se ubica en la fila superior como título principal destacado (`font-bold text-white text-base`), perfectamente alineado a la izquierda del botón de ajustes `⋮`.
  - Se eliminó la fila de *"Nombre:"* de la cuadrícula de métricas, elevando todos los datos una fila completa y reduciendo notablemente la longitud vertical de la tarjeta.
  - Protección anticolisión: con `truncate min-w-0`, `gap-2.5` y `shrink-0`, los nombres extensos se cortan elegantemente con puntos suspensivos sin tocar jamás los tres puntos, manteniendo su tooltip completo al posar el ratón.
- **Menú de Ajustes Desplegable (`⋮`) en Tarjetas de Cuenta:**
  - Se reemplazaron los botones separados de edición y borrado por un botón de ajustes vertical (`⋮` / `fa-ellipsis-vertical`) situado en la esquina superior derecha de cada tarjeta individual.
  - Al pulsar el botón se despliega un menú flotante estilizado con las opciones *"Editar"* y *"Borrar"*, con cierre automático al hacer clic fuera y aislamiento de eventos.
- **Optimización de Espacio y Reducción de Altura:**
  - Se redujo el espaciado superior y la cuadrícula de datos subió aprovechando el espacio recuperado, reduciendo sustancialmente la longitud de las tarjetas para una visualización más limpia y armónica.
- **Micro-Chips de Reglas Limitados Estrictamente a un Renglón:**
  - Las reglas activas de cada cuenta ahora se condensan en micro-chips en una sola línea horizontal (`no-scrollbar`) que no produce saltos de línea ni deforma la altura de la tarjeta.
  - Cada regla cuenta con su icono representativo específico (`📊` consistencia, `📅` días de trading, `📈` días rentables, `🛡️` pérdida diaria) y un tooltip explicativo completo al posar el cursor.
- **Soporte Completo de Modo Claro y Oscuro:**
  - Adaptación cuidada de contrastes, bordes y hover para el menú desplegable de ajustes en ambos esquemas de color.

---

## [v3.4.7] - 2026-11-02

### 👤 Pastillas Dinámicas de Usuario: Tiempo Contraído y Email Desplegable
- **Pastilla de Tiempo/Plan con Icono de Reloj Contraído:**
  - El badge de prueba y suscripción (`#app-user-badge`) ahora permanece contraído por defecto mostrando únicamente el icono representativo (`🕒` reloj en prueba, `👑` corona en Pro o `🔒` candado en solo lectura).
  - Al posar el cursor (`hover`), el tiempo restante o estado del plan (ej. *"Prueba: 8d"*) se despliega suavemente hacia la derecha con microanimación fluida.
- **Pastilla de Usuario con Despliegue de Email desde el Icono:**
  - El icono de usuario (`👤`) ahora se encuentra encapsulado en una pastilla interactiva (`#app-user-pill`).
  - Al pasar el cursor sobre el icono de usuario, el correo electrónico del trader registrado se expande suavemente desde el icono con elipsis segura para evitar cualquier salto o desborde.
- **Microinteracciones Homogéneas:**
  - Todo el bloque superior de usuario y las herramientas inferiores comparten la misma convención de diseño basada en pastillas expandibles al hover (`.nav-pill-expandable`).

---

## [v3.4.6] - 2026-11-02

### 🧭 Reorganización de Cabecera y Pastillas Dinámicas de Barra de Herramientas
- **Centrado Perfecto de Cambio de Modo (Cuenta Real / Backtesting):**
  - Se estructuró la fila superior del encabezado en una cuadrícula simétrica (`1fr auto 1fr`) que garantiza el centrado horizontal matemático del selector de operativas en cualquier resolución de pantalla.
- **Elevación del Registro de Usuario al Encabezado:**
  - El menú de usuario con badge de prueba/plan y botón de cierre de sesión (`#app-user-menu-container`) se trasladó al extremo derecho de la primera fila, despejando la barra de herramientas inferior.
- **Compresión y Expansión Dinámica de Suscripción y Sincronización:**
  - El botón de *Suscripción* se comprimió a un elegante botón pastilla con el icono de diamante (`💎`) que despliega suavemente el texto *"Suscripción"* al pasar el cursor (`hover`) con microtransición fluida.
  - El indicador de *Sincronización en la nube* se condensó a un icono de check (`✓`) que revela el estado *"Sincronizado"* al acercar el cursor sin saltos de línea ni provocar desplazamientos (`nowrap` y `overflow-hidden`).
  - Total compatibilidad visual en Modo Oscuro y Modo Claro.

---

## [v3.4.5] - 2026-11-02

### 📅 Rendimiento por Mes: Eliminación de Desplazamiento y Salto en Meses Superiores
- **Eliminación del Crecimiento Hacia Abajo en Fila Superior (Ene - Abr):**
  - Se eliminó el factor de aumento forzado (`transform: scale(1.25, 1.16)`) con anclaje superior que expandía las tarjetas de la primera fila hacia abajo y las superponía sobre la segunda fila.
  - La interacción hover ahora aplica una elevación sutil y fluida (`transform: translateY(-2px)`) con iluminación de contorno y sombra profunda, manteniendo las tarjetas fijas en su celda de grilla.
- **Despliegue Flotante Suave sin Desplazamiento de Layout:**
  - El panel de inspección 2x2 (`Mejor trade`, `Mejor día`, `Mejor sesión`, `Distribución`) ya no se expande mediante animación de altura variable que empujaba hacia abajo; ahora aparece mediante desvanecimiento y microdesplazamiento suave (`opacity` y `translateY`).
  - Para la fila 1 (Enero a Abril), el panel se posiciona limpiamente debajo de la tarjeta sin rebasar el límite inferior de la pantalla ni provocar saltos.
  - Para las filas 2 y 3 (Mayo a Diciembre), el panel se eleva suavemente hacia arriba.
- **Prevención de Scrollbar Shift Global:**
  - Se incorporó `scrollbar-gutter: stable` a nivel `html` para blindar el viewport contra desplazamientos laterales si un contenedor abre o cierra contenido flotante.

---

## [v3.4.4] - 2026-11-02

### 🌐 Sincronización Global desde Seguimiento de Balances
- **Ocultamiento de Metas en Seguimiento de Balances:**
  - La pestaña *"Metas"* ahora se oculta de forma estricta tanto en *"Tus Cuentas"* como en *"Seguimiento de balances"*, asegurando que solo aparezca al estar dentro de una cuenta particular que tenga metas fijadas.
- **Acceso a Métricas Globales en Todas las Secciones:**
  - Al ingresar a *"Seguimiento de balances"*, se activa en segundo plano la vista de **Métricas Globales** con sincronización automática de todas las cuentas reales.
  - El usuario puede navegar directamente a las demás pestañas (*Dashboard & Métricas*, *Rendimiento por mes*, *Calendario Diario*, *Registro de Trades* y *Galería & Análisis*) y visualizar de inmediato las estadísticas globales consolidadas.
  - Al regresar a *"Tus Cuentas"*, se restablece el estado para mantener limpia la pantalla de selección inicial.

---

## [v3.4.3] - 2026-11-02

### 🎯 Visibilidad Contextual de Metas
- **Ocultamiento Estricto en Selección de Cuentas y Vista Global:**
  - La pestaña *"Metas"* ahora permanece completamente oculta mientras el usuario esté en *"Tus Cuentas"* (pantalla principal de selección de cuentas/sesiones) o en *"Métricas globales"*, evitando inconsistencias ya que las metas son exclusivas de cada cuenta individual.
  - Al ingresar a una cuenta con metas configuradas, la pestaña se activa automáticamente en tiempo real.

---

## [v3.4.2] - 2026-11-02

### 📊 Reorganización Ejecutiva del Dashboard
- **Objetivos & Distribución al lado de la Gráfica de Equidad:**
  - Se trasladó la tarjeta de *Objetivos & Distribución* a la fila superior junto a la gráfica de *Evolución de la Cuenta ($)* (`lg:col-span-1`), sustituyendo el antiguo gráfico circular y reuniendo en un mismo plano la curva de rendimiento y los objetivos clave (Operaciones, Profit factor, R:R medio, Distribución y TP1/TP2/TP3/SL).
- **Fila Panorámica de 4 Columnas para Efectividades:**
  - Las 4 tarjetas de desglose (*Activo/Par*, *Sesión*, *Tendencia*, *Día de la semana*) ahora se distribuyen en una fila equilibrada de 4 columnas a todo lo ancho de la pantalla (`grid-cols-1 md:grid-cols-2 lg:grid-cols-4`).

---

## [v3.4.1] - 2026-11-02

### 🛠️ Corrección y Optimización Visual: Calendario Diario
- **Ajuste Completo de Días y Semanas (Sin Pérdida de Datos):**
  - Se rediseñó la geometría de las celdas y filas semanales con alturas compactas (`min-height: 48px`, márgenes e interlineados optimizados), permitiendo que meses de 5 semanas (como Octubre) y meses de 6 semanas (como Noviembre) quepan íntegramente en la pantalla.
  - Se eliminó el recorte forzado (`overflow: hidden`) y se agregó resguardo con desplazamiento seguro (`overflow-y: auto`) para que ninguna operación o día quede oculto bajo ninguna resolución.
- **Corrección de Truncamiento en Nombres de Meses:**
  - Se amplió el ancho del panel lateral a `148px` para que nombres largos como *"Noviembre"* y *"Septiembre"* se visualicen sin cortes en el selector.
- **Barra Superior de Título y Métricas Mensuales:**
  - Incorporado en la cabecera del calendario el nombre del mes y año en curso (*ej. Noviembre 2026*) junto a un resumen con retorno total monetario ($), porcentaje neto (%) y total de operaciones del mes.
- **Corrección de Formato Monetario Negativo:**
  - Implementado `formatSignedDollar()` para que las pérdidas muestren la convención estándar `-$25.00` en lugar de `$-25.00`.

---

## [v3.4.0] - 2026-11-02

### 📅 Nueva Sección: Calendario Diario (Estilo TradeZella)
- **Pestaña de Navegación "Calendario Diario":**
  - Situada inmediatamente a la derecha de *"Rendimiento por mes"* con acceso dinámico al ingresar a una cuenta real o sesión de backtesting.
- **Filtro Lateral Limpio:**
  - Panel izquierdo con selectores directos de *Mes* y *Año* más botones de avance/retroceso rápido (*Ant.* / *Sig.*), iniciando por defecto en el mes activo en curso.
- **Columna de Resumen Semanal:**
  - Muestra en el lateral izquierdo de la cuadrícula el desglose por semanas (*Semana 1*, *Semana 2*, etc.) con resultado monetario ($), porcentaje neto (%) y conteo de operaciones.
- **Cuadrícula de 7 Días (Lunes a Domingo):**
  - Estructura completa de la semana bursátil e integral con celdas adaptativas que destacan días ganadores (verde esmeralda), perdedores (rojo) y neutrales (índigo) con ganancia en $ y %, más operaciones cerradas.
- **Modal Interactivo de Análisis de Operaciones:**
  - Al hacer clic sobre cualquier día con operaciones, se abre una ventana modal con el análisis técnico y operativo del trade:
    - Ficha de la orden, par, resultado en $ y %, y estado de salida.
    - Secciones ANTES y DESPUÉS con notas, confluencias, capturas ampliables con lightbox y enlace directo a TradingView.
    - Pestañas superiores para alternar rápidamente entre trades si en la jornada hubo más de una entrada.
- **Ajuste Perfecto en Pantalla (Regla Sin Scroll):**
  - Motor responsivo `fitDailyCalendarGrid()` que distribuye las semanas equitativamente dentro de la altura de la ventana gráfica, garantizando que todo el mes sea visible de un solo vistazo.
- **Soporte de Tema Claro y Oscuro:**
  - Adaptación cromática completa en `html.light`.

---

## [v3.3.0] - 2026-11-02

### 🎯 Nueva Métrica: Objetivos Alcanzados & Distribución
- **Recuadro Ejecutivo en Dashboard & Métricas:**
  - Nueva tarjeta con 3 mini KPIs superiores: *Operaciones*, *Profit factor* y *R:R medio*.
  - *Distribución*: barra horizontal segmentada tricolor (Ganadas en verde esmeralda, Breakeven en índigo y Pérdidas en rojo) con contadores individuales.
  - *Objetivos alcanzados*: desglose detallado con barras de progreso e indicadores de porcentaje y conteo para `TP1`, `TP2`, `TP3` y `SL`.
- **Estructura Reorganizada y Balanceada (3 Columnas + Matriz 2x2):**
  - La fila previa de 4 tarjetas comprimidas se organizó en una distribución óptima:
    - 1 Columna para el nuevo recuadro de *Objetivos & Distribución*.
    - 2 Columnas para una matriz 2×2 con las 4 tarjetas de desglose (*Activo/Par*, *Sesión*, *Tendencia*, *Día de la semana*), aumentando su anchura y confort de lectura sin perder ninguna información ni saturar la pantalla.
  - Pleno soporte en Modo Oscuro y Modo Claro (`html.light`).

---

## [v3.2.0] - 2026-11-02

### 🎯 Nueva Sección Dedicada: Metas
- **Pestaña "Metas":**
  - Añadida en la barra de navegación situada inmediatamente después de *"Dashboard & Métricas"* (`<i class="fa-solid fa-bullseye"></i> Metas`).
- **Desacoplamiento y Limpieza del Dashboard:**
  - El panel de objetivos de cuenta (challenge prop firm, metas personales, drawdown máximo, regla de consistencia, días mínimos de trading, días rentables y retiros) se traslada a su propia sección dedicada (`#section-goals`), liberando al *Dashboard & Métricas* para enfocarse en la curva de equidad y estadísticas operativas.
- **Visibilidad Dinámica Inteligente:**
  - Si una cuenta no tiene metas fijadas (o se deshabilitan), la pestaña *"Metas"* se oculta automáticamente sin ocupar espacio en la navegación.
  - Al configurar o activar una meta en la cuenta activa, la pestaña *"Metas"* se hace visible en tiempo real.

---

## [v3.1.2] - 2026-11-02

### 🎨 Mejoras Visuales y Optimización de Tarjetas Mensuales
- **Optimización de Espaciado y Tipografía:**
  - Se elevaron las métricas internas de la tarjeta mensual mediante `leading-none mb-1` e interlineados compactos `leading-tight`.
  - La fila inferior de *"Operaciones"* y *"PF"* fue redimensionada a `text-[11px] sm:text-xs text-gray-400` con cifras destacadas en `text-gray-200 font-semibold` y un relleno de resguardo inferior (`pb-0.5`).
  - Se eliminó el desborde donde el número de operaciones y profit factor quedaban superpuestos sobre el borde inferior redondeado.
- **Relación de Aspecto Adaptativa de la Grilla:**
  - `fitMonthlyCalendarGrid()` ahora calcula una relación entre `1.95` y `2.45`, expandiendo las tarjetas a lo ancho para aprovechar el espacio libre a la derecha en laptops y monitores.
  - Se optimizó la reserva inferior a `36px` y se redujeron los márgenes verticales entre filas (`--monthly-grid-gap: clamp(0.35rem, 0.8vh, 0.65rem)`), ganando altura útil sin provocar scrollbar.

---

## [v3.1.1] - 2026-11-02

### 🔍 Restauración de Zoom e Inspección Flotante (Estilo v30)
- **Efecto Hover Zoom con Protección de Pantalla:**
  - Restaurado el aumento de tarjeta `transform: scale(1.25, 1.16)` con sombras profundas `0 20px 42px rgba(0, 0, 0, 0.65)`.
  - Anclaje direccional (`transform-origin`):
    - Fila inferior (Sep a Dic): `bottom center` (y `bottom right` para Diciembre), creciendo exclusivamente hacia arriba para jamás empujar el margen inferior ni generar scroll.
    - Fila superior (Ene a Abr): `top center` (y esquinas `top left`/`top right`).
    - Columnas exteriores (1 y 4): ancladas hacia el interior.
- **Panel Flotante de Inspección 2x2:**
  - Panel amplio (`calc(250% + gap)`) con 4 cuadrantes oscuros (`#161b22` / `bg-gray-950`): *Mejor Trade*, *Mejor Día*, *Mejor Sesión*, y *Distribución*.
  - Despliegue inteligente hacia arriba en filas 2 y 3 (Mayo a Diciembre) y hacia abajo en fila 1 (Enero a Abril).

---

## [v3.1.0] - 2026-11-02

### 📱 Ajustes de Navbar y Encabezado
- **Menú de Guía:** Integración del botón *"Tutoriales"* dentro del desplegable *"Guía"* para unificar la barra de navegación.
- **Encabezado y CTA:** Eliminación de enlaces redundantes de redes en el header (conservados en el footer) para dar máxima visibilidad al botón de *"Comenzar 14 Días Gratis"*.
- **Widget de Usuario:** Ocultamiento del correo electrónico en texto visible del navbar, pasando a tooltip en contenedor para mantener en una sola línea todos los controles y botones.

---

## [v3.0.0] - 2026-10-31

### 🚀 Lanzamiento Trading Journal Pro SaaS (Base v30)
- **Infraestructura SaaS:** Integración con backend Supabase (Auth, RLS, sincronización en tiempo real).
- **Pasarelas de Pago:**
  - Integración con Lemon Squeezy (Merchant of Record para tarjetas de crédito/débito globales).
  - Integración con NOWPayments (pagos en criptomonedas USDT/BTC).
- **Laboratorio de Backtesting Pro:** Módulo avanzado de simulación de operativas históricas con curvas de equidad y control de riesgo.
- **Auditoría de Fondeo:** Control estricto de drawdown diario y reglas para prop firms.
- **Cumplimiento Legal:** Términos de Servicio, Política de Privacidad, Descargo de Responsabilidad y Política de Reembolso integrados.
- **Automatización de Contenido:** Suite de agentes autónomos y renderizador de videos explicativos y promocionales.
