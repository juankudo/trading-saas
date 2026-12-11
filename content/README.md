# AsTrade Daily Content Generation Pipeline 🎬🚀

Sistema automatizado de producción continua de contenido de alto impacto para **TikTok**, **Instagram Reels**, **Shorts** y **publicaciones en carrusel (4:5 y 1:1)** para la plataforma institucional **AsTrade** (`astradehub.com`).

---

## 🏛️ Arquitectura Desacoplada: Local vs. Cloud GPU T4

Para proteger el hardware del usuario y evitar sobrecarga de CPU y memoria RAM, el sistema implementa un **desacoplamiento estricto** entre la orquestación local y el renderizado pesado en la nube:

```
┌────────────────────────────────────────────────────────────────────────┐
│                   ENTORNO LOCAL (Windows / macOS / Linux)               │
│                                                                        │
│  [generate_daily_content.py] ──> CLI unificado con 7 pilares diarios   │
│  ├── [engine/script_generator.py]  : Guiones en 3 actos + Copys MD/JSON│
│  ├── [engine/phonetics.py]         : Normalización fonética trading    │
│  ├── [engine/audio_engine.py]      : Síntesis neural (Edge-TTS) + SRT  │
│  ├── [engine/carousel_generator.py]: Carruseles 4:5 y 1:1 (Pillow)     │
│  ├── [engine/poster_generator.py]  : Canvas 9:16 (1080x1920) Dark Glow │
│  └── [cloud/bundler.py]            : Empaquetado zip liviano (< 10 MB) │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
           ¿Modo Colab?             │ Bundle ZIP (< 10 MB)
           (--mode colab)           ▼
┌────────────────────────────────────────────────────────────────────────┐
│                   CLOUD WORKER (Google Colab GPU T4)                   │
│                                                                        │
│  [AsTrade_Content_Pipeline_Colab.ipynb / remote_runner_content.py]     │
│  ├── Playwright Chromium Headless  : Filmación canvas 9:16 a 60 FPS    │
│  ├── Servidor local HTTP           : Cero restricciones CORS           │
│  ├── FFmpeg GPU NVENC (T4)         : Mezcla maestra con Audio Ducking  │
│  │                                   (Voz 100% + Música BGM al 12%)    │
│  └── Descarga automática           : Entregables en content/deliverables│
└────────────────────────────────────────────────────────────────────────┘
```

### Principios Fundamentales
1. **Sin cuellos de botella locales**: Localmente se ejecutan operaciones ultralivianas (generación de texto, síntesis neural por stream asíncrono, renderizado estático con Pillow y fast-muxing de video en < 1s con 0% de uso de CPU).
2. **Filmación continua delegada a la GPU**: Las animaciones complejas HTML5/GSAP y la captura continua a 60 FPS con Playwright se ejecutan 100% en la nube mediante Google Colab con aceleración NVIDIA T4.
3. **Empaquetado mínimo (< 10 MB)**: Todo el código fuente, templates, audios y assets se comprimen automáticamente en `astrade_content_bundle.zip` para una transferencia instantánea.

---

## 🎨 Estándares Visuales Institucionales & Zero-Blur

El pipeline cumple rigurosamente con los estándares de diseño y conversión definidos en `.agents/skills/astrade-tutorial-video/SKILL.md` y `.agents/skills/ai-content-automation/SKILL.md`:

- **Zero-Blur (Cero Desenfoque)**:
  - Todo elemento gráfico y tipográfico se rasteriza nativamente a su resolución de salida (1080x1920 en vertical, 1080x1350 en 4:5 y 1080x1080 en 1:1).
  - Tipografías TrueType cargadas dinámicamente (`Segoe UI`, `Arial` en Windows; `DejaVu Sans`, `Liberation Sans` en Linux/Colab) con alineación subpíxel.
- **Paleta Institucional AsTrade Dark Glow**:
  - `bg_base`: `#0b0f19` (Grafito profundo / Midnight Navy)
  - `bg_surface`: `#161b22` (Superficie de tarjeta elevada)
  - `emerald`: `#10b981` (Verde esmeralda institucional de AsTrade)
  - `cyan`: `#06b6d4` (Acentos de métricas y tecnología)
  - `amber`: `#f59e0b` (Alertas de drawdown y gestión de riesgo)
  - `rose`: `#f43f5e` (Stop loss y zonas de peligro)
- **Política de Marca Blanca Estricta (White-Label)**:
  - Prohibido el uso de marcas comerciales de firmas de fondeo (FTMO, Topstep, FundedNext, etc.).
  - Uso exclusivo de términos genéricos aprobados: *"cuentas de evaluación"*, *"firmas de fondeo"*, *"fase de challenge"*.

---

## 📅 Los 7 Pilares de Contenido Semanal (`calendar.json`)

El motor de guiones estructura cada publicación bajo la fórmula viral de alta retención:
**Gancho (0-3s) ➔ Agitación del Dolor ➔ Solución AsTrade ➔ CTA a `astradehub.com`**.

| Día | Nombre | Pilar Temático | Enfoque Central |
|:---:|:------:|:--------------:|:----------------|
| **1** | Lunes | **Psicología & Disciplina** | Superar el FOMO, revancha tras Stop Loss y límite de sobreoperación. |
| **2** | Martes | **Gestión de Riesgo & Drawdown** | Trailing Drawdown, cálculo sobre balance flotante y semáforo de margen diario. |
| **3** | Miércoles | **Métricas Analíticas & R:R** | La mentira del Win Rate alto vs. ratio asimétrico 1:3 y Profit Factor real. |
| **4** | Jueves | **Sesiones & Overtrading** | Filtro horario (NY vs London vs Asia) y optimización de comisiones. |
| **5** | Viernes | **Bitácora Visual & Registro** | El hábito de registrar antes/después en 30 segundos y auditoría de tesis. |
| **6** | Sábado | **Estudio de Caso / Breakdown** | Desglose paso a paso de un trade 1:3 en EURUSD con confluencias técnicas. |
| **7** | Domingo | **Planificación Semanal** | Metas semanales, consistencia y reglas de capital antes de la apertura. |

---

## 📂 Estructura de Directorios

```
content/
├── generate_daily_content.py       # CLI unificado de producción
├── README.md                       # Documentación técnica de arquitectura
├── USAGE.md                        # Manual de usuario y guía paso a paso
├── AsTrade_Content_Pipeline_Colab.ipynb # Cuaderno interactivo 1-Click para Colab
├── astrade_content_bundle.zip      # Bundle empaquetado liviano (< 10 MB)
│
├── config/                         # Configuraciones del pipeline
│   ├── calendar.json               # 7 pilares diarios, temas, ganchos y hashtags
│   └── theme.json                  # Tokens de color, tipografía y diseño
│
├── engine/                         # Motores de procesamiento local
│   ├── script_generator.py         # Generación de guiones en 3 actos y copys
│   ├── phonetics.py                # Preprocesador fonético español (trading)
│   ├── audio_engine.py             # Síntesis neural Edge-TTS y marcas WordBoundary
│   ├── carousel_generator.py       # Generador Pillow de carruseles 4:5 y 1:1
│   └── poster_generator.py         # Generador de canvas y posters 9:16 (1080x1920)
│
├── cloud/                          # Desacoplamiento a Google Colab GPU T4
│   ├── bundler.py                  # Compresor del bundle < 10 MB con manifest
│   ├── run_colab_content.py        # Orquestador CLI desatendido para Colab
│   └── remote_runner_content.py    # Runner en Colab VM (Playwright + FFmpeg NVENC)
│
├── templates/                      # Plantillas audiovisuales
│   └── video_template_9_16.html    # Canvas HTML5 + Tailwind + GSAP (1080x1920)
│
├── assets/                         # Recursos estáticos
│   ├── brand/                      # Iconos, logos y favicons AsTrade
│   ├── charts/                     # Capturas institucionales TradingView
│   └── music/                      # Pista BGM institucional para ducking
│
├── deliverables/                   # Entregables listos para publicación
│   ├── videos/                     # Videos MP4 verticales 9:16 (1080x1920)
│   ├── carousels/                  # Carpetas por contenido con láminas 4:5 y 1:1 PNG
│   └── copies/                     # Guiones, copys y metadatos en MD y JSON
│
└── tests/                          # Suite de pruebas automatizadas
    ├── test_m1_core.py             # Pruebas del motor base y fonética
    ├── test_m2_visual_cloud.py     # Pruebas de carruseles y bundler cloud
    └── test_m3_cli_deliverables.py # Pruebas del CLI unificado y entregables
```

---

## ⚡ Guía Rápida de Comandos CLI

El script `generate_daily_content.py` ofrece una interfaz por línea de comandos intuitiva y configurable:

```bash
# 1. Generar automáticamente el contenido del día actual (1-7 según el calendario)
python content/generate_daily_content.py

# 2. Generar el pilar de un día específico (ej. Día 2: Drawdown Trailing)
python content/generate_daily_content.py --day 2

# 3. Generar contenido para un tema libre personalizado
python content/generate_daily_content.py --topic "Order Blocks y Desbalance de Liquidez en Forex"

# 4. Cambiar la voz neural (default: es-MX-JorgeNeural)
python content/generate_daily_content.py --day 3 --voice es-MX-DaliaNeural

# 5. Producir el lote inicial completo de 3 entregables clave
python content/generate_daily_content.py --batch-initial

# 6. Modo Colab GPU T4 (genera assets locales y dispara orquestación remota)
python content/generate_daily_content.py --batch-initial --mode colab
```

Para una guía completa con capturas, tutoriales paso a paso e instrucciones de publicación en TikTok e Instagram, consulta **[USAGE.md](USAGE.md)**.
