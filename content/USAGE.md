# Manual de Usuario y Guía de Operación Diaria 🚀

Bienvenido al manual operativo del **AsTrade Content Pipeline**. Esta guía detalla paso a paso cómo operar el sistema tanto para la producción diaria de contenidos como para lanzamientos especiales y publicación en redes sociales.

---

## 📋 Índice
1. [Requisitos Previos y Entorno](#requisitos-previos-y-entorno)
2. [Flujo de Trabajo Diario en 1 Comando](#flujo-de-trabajo-diario-en-1-comando)
3. [Generación por Pilar del Calendario (`--day`)](#generación-por-pilar-del-calendario---day)
4. [Generación de Temas Personalizados (`--topic`)](#generación-de-temas-personalizados---topic)
5. [Producción del Lote Inicial (`--batch-initial`)](#producción-del-lote-inicial---batch-initial)
6. [Renderizado en la Nube con Google Colab GPU T4](#renderizado-en-la-nube-con-google-colab-gpu-t4)
7. [Guía de Publicación en Redes Sociales](#guía-de-publicación-en-redes-sociales)
8. [Resolución de Problemas Frecuentes](#resolución-de-problemas-frecuentes)

---

## 1. Requisitos Previos y Entorno

El pipeline está optimizado para funcionar sin configuración compleja:

```bash
# Instalar dependencias requeridas (solo la primera vez)
pip install Pillow edge-tts imageio-ffmpeg
```

- **Python**: Versión 3.9 o superior (probado exhaustivamente en Python 3.12 y 3.15).
- **FFmpeg**: Se gestiona automáticamente mediante `imageio-ffmpeg` o el binario instalado en el sistema.
- **Acceso a Internet**: Requerido para la síntesis de voz neural con Edge-TTS. Si no hay conexión, se puede utilizar el flag `--skip-audio`.

---

## 2. Flujo de Trabajo Diario en 1 Comando

Para generar el contenido correspondiente al día actual de la semana, simplemente ejecuta:

```bash
python content/generate_daily_content.py
```

### ¿Qué hace este comando automáticamente?
1. Detecta el día de la semana actual (1=Lunes a 7=Domingo).
2. Consulta el pilar correspondiente en `config/calendar.json`.
3. Redacta el guion en 3 actos, el copy para redes sociales y la estructura de 5 láminas del carrusel.
4. Sintetiza la locución con la voz neural institucional `es-MX-JorgeNeural` y genera el archivo de subtítulos sincronizados `.srt` y `.cues.json`.
5. Renderiza las 5 láminas del carrusel en formato **4:5 (1080x1350)** y **1:1 (1080x1080)** con diseño dark/glow sin desenfoques (Zero-Blur).
6. Ensambla el video vertical **9:16 (1080x1920)** con audio y poster institucional.
7. Guarda todo organizado en `content/deliverables/`.

---

## 3. Generación por Pilar del Calendario (`--day`)

Puedes seleccionar manualmente cualquier pilar del calendario semanal (1 al 7):

```bash
# Ejemplo: Generar el contenido del Día 2 (Gestión de Riesgo y Drawdown)
python content/generate_daily_content.py --day 2

# Ejemplo: Generar el contenido del Día 3 (Ratio 1:3 y Profit Factor)
python content/generate_daily_content.py --day 3

# Ejemplo: Generar el contenido del Día 5 (Bitácora Visual en 30s)
python content/generate_daily_content.py --day 5
```

### Opciones de Voces Neurales (`--voice`)
Puedes alternar entre tres locutores institucionales con excelente dicción en español:
- `es-MX-JorgeNeural` *(Por defecto — Voz masculina corporativa, autoritaria y cercana)*
- `es-MX-DaliaNeural` *(Voz femenina clara, dinámica y profesional)*
- `es-ES-AlvaroNeural` *(Voz masculina europea con tono periodístico y analítico)*

```bash
python content/generate_daily_content.py --day 1 --voice es-MX-DaliaNeural
```

---

## 4. Generación de Temas Personalizados (`--topic`)

Cuando ocurra un evento relevante de mercado o desees publicar sobre un concepto técnico específico fuera del calendario, utiliza el argumento `--topic`:

```bash
# Ejemplo: Conceptos Smart Money / Liquidez
python content/generate_daily_content.py --topic "Desbalance de Liquidez y Fair Value Gaps en Forex"

# Ejemplo: Gestión emocional
python content/generate_daily_content.py --topic "Cómo no devolver las ganancias del viernes en la sesión de tarde"
```

El generador creará automáticamente:
- Un gancho viral adaptado al tema.
- Agitación del dolor y explicación técnica.
- Solución institucional destacando las funciones de **AsTrade**.
- Copys, carrusel y video vertical 9:16.

---

## 5. Producción del Lote Inicial (`--batch-initial`)

Para generar simultáneamente las 3 piezas fundamentales de lanzamiento y demostración institucional:

```bash
python content/generate_daily_content.py --batch-initial
```

### Entregables generados:

1. **Pieza 1 — Trailing Drawdown & Límite Diario (`content_01_drawdown`)**:
   - 🎬 Video: `content/deliverables/videos/AsTrade_Short_01_Drawdown_1080p.mp4`
   - 📊 Carrusel: `content/deliverables/carousels/content_01_drawdown/` (5 slides en 4:5 y 5 slides en 1:1)
   - 📝 Copys: `content/deliverables/copies/content_01_drawdown_copy.md` y `content_01_drawdown_metadata.json`

2. **Pieza 2 — Ratio Asimétrico 1:3 & Profit Factor (`content_02_ratio`)**:
   - 🎬 Video: `content/deliverables/videos/AsTrade_Short_02_Ratio_1080p.mp4`
   - 📊 Carrusel: `content/deliverables/carousels/content_02_ratio/` (5 slides en 4:5 y 5 slides en 1:1)
   - 📝 Copys: `content/deliverables/copies/content_02_ratio_copy.md` and `content_02_ratio_metadata.json`

3. **Pieza 3 — Bitácora Visual en 30 Segundos (`content_03_journal`)**:
   - 🎬 Video: `content/deliverables/videos/AsTrade_Short_03_Journal_1080p.mp4`
   - 📊 Carrusel: `content/deliverables/carousels/content_03_journal/` (5 slides en 4:5 y 5 slides en 1:1)
   - 📝 Copys: `content/deliverables/copies/content_03_journal_copy.md` and `content_03_journal_metadata.json`

---

## 6. Renderizado en la Nube con Google Colab GPU T4

Cuando requieras filmación continua de animaciones HTML5/GSAP con Playwright y transcodificación pesada en FFmpeg NVENC sin tocar los recursos de tu equipo:

### Método A: Orquestación Desatendida por CLI
```bash
python content/generate_daily_content.py --batch-initial --mode colab
```
*Este comando empaqueta automáticamente el bundle `< 10 MB`, aprovisiona la máquina en Colab mediante `colab.exe`, ejecuta el runner y descarga los resultados.*

### Método B: Cuaderno Interactivo 1-Click (Navegador)
1. Abre tu navegador e ingresa a [Google Colab](https://colab.research.google.com).
2. Haz clic en **Subir (Upload)** y selecciona el archivo:
   `content/AsTrade_Content_Pipeline_Colab.ipynb`
3. En el menú superior de Colab: **Entorno de ejecución ➔ Cambiar tipo de entorno de ejecución ➔ GPU T4**.
4. Sube tu archivo `astrade_content_bundle.zip` al panel lateral izquierdo de Colab.
5. Haz clic en **Ejecutar todo (Run all)** o presiona `Ctrl + F9`.
6. En 2-3 minutos, todos los videos y carruseles estarán renderizados y se descargará un archivo `.zip` con los entregables listos para su uso.

---

## 7. Guía de Publicación en Redes Sociales

### Formatos Recomendados por Red
| Plataforma | Ubicación | Formato Óptimo | Archivo a Usar |
|:----------:|:---------:|:--------------:|:---------------|
| **TikTok** | Feed Vertical | 9:16 (1080x1920) | `deliverables/videos/*.mp4` |
| **Instagram** | Reels | 9:16 (1080x1920) | `deliverables/videos/*.mp4` |
| **Instagram** | Feed Carrusel | 4:5 (1080x1350) | `deliverables/carousels/*/*_4_5.png` |
| **Instagram / LinkedIn** | Post Cuadrado | 1:1 (1080x1080) | `deliverables/carousels/*/*_1_1.png` |
| **YouTube Shorts** | Shorts | 9:16 (1080x1920) | `deliverables/videos/*.mp4` |

### Paso a Paso para Publicar:
1. **Abre el archivo de copy**: En `content/deliverables/copies/`, abre el archivo Markdown correspondiente (ej. `content_01_drawdown_copy.md`).
2. **Copia el texto de la sección `## 📱 Copy para Redes Sociales`**:
   - Incluye el título con emoji.
   - El gancho principal.
   - La solución y la llamada a la acción con el enlace `astradehub.com`.
   - El bloque de hashtags optimizados para traders de habla hispana.
3. **Sube los archivos multimedia**:
   - Para Reels/TikTok: Selecciona el video `.mp4`. La locución neural y los subtítulos están perfectamente integrados.
   - Para Carrusel: Selecciona las 5 láminas en orden numérico (`slide_01_4_5.png` hasta `slide_05_4_5.png`).
4. **Horarios de Mayor Alcance para Trading**:
   - **Mañana (Pre-Mercado NY)**: 07:30 - 09:00 (Hora Colombia / Perú / CDMX / GMT-5).
   - **Tarde (Post-Mercado NY)**: 16:30 - 18:30 (Hora Colombia / Perú / CDMX / GMT-5).
   - **Noche (Sesión Asiática)**: 20:00 - 21:30 (Hora Colombia / Perú / CDMX / GMT-5).

---

## 8. Resolución de Problemas Frecuentes

- **¿Qué hacer si no tengo conexión a Internet al momento de generar?**
  Utiliza el flag `--skip-audio`:
  ```bash
  python content/generate_daily_content.py --day 2 --skip-audio
  ```
  El sistema generará los guiones, los metadatos JSON y los carruseles gráficos sin requerir conexión a APIs externas.

- **¿Dónde están los subtítulos para importarlos en CapCut o Premiere?**
  Junto a cada archivo de audio se exporta un archivo estándar `.srt` (ej. `content_01_drawdown_audio.srt`) y un archivo `.cues.json` con las marcas de tiempo exactas por milisegundo para cada palabra.

- **¿Cómo cambio la carpeta de salida?**
  Utiliza `--output-dir`:
  ```bash
  python content/generate_daily_content.py --batch-initial --output-dir "D:\Campana_Lanzamiento"
  ```
