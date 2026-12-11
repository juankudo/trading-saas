---
name: ai-content-automation
description: >-
  End-to-end framework and automated production pipeline for generating viral short-form
  content (TikTok, Instagram Reels, YouTube Shorts) and social media publications. Uses Antigravity,
  Python, Google Gemini (scripts, images, audio), Whisper (transcription & audio alignment),
  and FFmpeg (dynamic video motion, Ken Burns, subtitles, audio ducking). Based on the open-source
  architecture by hans1801 (AI-Content-Automation-Engine).
---

# 🚀 AI Content Automation Engine (Viral Shorts & Social Media Pipeline)

Esta habilidad encapsula la arquitectura, ingeniería y flujo de producción de la **"Fábrica de Contenido Autónomo"** de código abierto para generar videos cortos virales (YouTube Shorts, TikTok, Instagram Reels) y publicaciones multimedia continuas sin depender de herramientas de pago ni límites de créditos.

Basado en el desarrollo de **hans1801** (*AI-Content-Automation-Engine*) y optimizado para ejecutarse dentro de **Antigravity**.

---

## 🧭 Filosofía y Arquitectura: Tools & Pipelines

El mayor error de los tutoriales tradicionales de "YouTube Automation" es que no son automáticos: exigen crear el guion en un sitio, generar imágenes en otro, descargar audios en otro y montar todo manualmente en CapCut o Premiere.

Este sistema implementa el patrón **Tools & Pipelines**:
- **Tools (Herramientas Atómicas):** Módulos independientes y desacoplados con una sola responsabilidad:
  - `GeminiTextGenerator`: Genera guiones estructurados en JSON.
  - `GeminiAudioGenerator` / `EdgeTTS`: Síntesis de voz expresiva y ultra-realista.
  - `WhisperTool`: Transcripción local y extracción de timestamps.
  - `GeminiImageGenerator`: Generación visual con consistencia estética por referencias.
  - `FFmpegTool`: Sincronización de velocidad, animación Ken Burns, quemado de subtítulos y mezcla de audio.
- **Pipelines (Flujos Orquestadores):** Coordinan las herramientas atómicas a través de una máquina de estados con persistencia (`State`) para garantizar reanudación automática en caso de fallos.

```mermaid
flowchart TD
    A["Idea o Tendencia Central"] --> S1["Paso 1: Guion Cinemático (Gemini JSON)"]
    S1 --> S2["Paso 2: Generación Visual (Gemini Image / Midjourney)"]
    S1 --> S3["Paso 3: Audio & Alineación (TTS + Whisper + Gemini)"]
    S2 --> S4["Paso 4: Animación & Sync (FFmpeg Speed/Ken Burns)"]
    S3 --> S4
    S4 --> S5["Paso 5: Subtítulos Dinámicos (Whisper .srt + FFmpeg)"]
    S5 --> S6["Paso 6: Sound Design & BGM (FFmpeg Audio Ducking)"]
    S6 --> S7["Paso 7: Exportación Final & Kit Social Media"]
```

---

## 🎬 El Pipeline de Producción en 7 Pasos

### Paso 1: Guion Cinemático y Estructura en 3 Actos
El guion se genera en formato JSON estricto (`VideoScript`) mediante Gemini, dividido en 12 a 16 escenas:

1. **Acto 1 — Hook de Retención (Escenas 1-4, 0-10s):**
   - Rompe el patrón del usuario en los primeros 3 segundos.
   - Plantea una pregunta punzante o dato contraintuitivo.
2. **Acto 2 — Desarrollo y Valor (Escenas 5-10, 10-40s):**
   - Entrega la regla, metodología o historia sin relleno.
   - Cada escena contiene una única frase contundente.
3. **Acto 3 — Clímax y CTA (Escenas 11-16, 40-60s):**
   - Conclusión memorable y llamada a la acción (CTA) directa hacia la marca/producto.

> [!IMPORTANT]
> **Estrategia Lingüística Dual:**
> - `narration`: Se redacta siempre en **Español Latinoamericano** neutro.
> - `image_prompt` y `video_prompt`: Se redactan siempre en **Inglés técnico** para maximizar la calidad de los modelos de difusión e imagen (sujetos, iluminación, composición de cámara).

---

### Paso 2: Generación Visual con Consistencia de Estilo
Para evitar que cada escena parezca de una película distinta, el generador visual utiliza **Style Reference Chaining**:
- Se alimenta al modelo con imágenes de referencia (`resource/reference/ref-X.png`) que definen la paleta, el grosor de línea y la atmósfera.
- Se mantiene un `style_description` fijo inyectado en cada escena.

---

### Paso 3: Locución en Lote y Alineación Temporal (Whisper + Gemini)
En lugar de generar cada frase por separado (lo que produce audio robótico y sin continuidad tonal), el sistema:
1. Concatena el texto completo del bloque de escenas.
2. Genera un único audio fluido con Gemini TTS (`gemini-2.5-flash-preview-tts`, voz `Fenrir` o `Puck`) o `Edge-TTS` (`es-MX-JorgeNeural`).
3. Transcribe el audio completo usando **Whisper** para obtener los segmentos con marcas de tiempo precisas.
4. Un prompt maestro en Gemini toma los segmentos de Whisper y el guion original para calcular con exactitud milimétrica el `start_time` y `end_time` de cada escena individual.
5. **FFmpeg** corta el audio maestro en clips individuales por escena (`scene_0001.wav`, `scene_0002.wav`, etc.).

---

### Paso 4: Movimiento Cinemático y Sincronización de Velocidad
Para convertir las imágenes estáticas en video dinámico:
1. **Efecto Ken Burns (Pan & Zoom):** Se aplica un zoom suave progresivo (1.0 a 1.15) centrado a 30 FPS en resolución 1080x1920 (9:16).
2. **Sincronización Temporal Dinámica (`setpts`):** Si una escena de audio dura `4.2s` y el clip base dura `3.0s`, FFmpeg ajusta dinámicamente la duración visual para coincidir exactamente con la locución:
   ```bash
   ffmpeg -i scene.mp4 -filter:v "setpts=(AUDIO_DURATION/VIDEO_DURATION)*PTS" -an synced.mp4
   ```
3. Se concatenan todas las escenas sincronizadas en `raw_video.mp4`.

---

### Paso 5: Generación y Quemado de Subtítulos de Alta Retención
Los usuarios en TikTok e Instagram consumen más del 70% de los videos sin sonido o apoyándose fuertemente en texto:
1. Whisper genera el archivo `.srt` o `.ass` sincronizado con la pista de audio final.
2. FFmpeg quema los subtítulos en el tercio inferior con tipografía audaz (`Montserrat` o `Arial Black`), borde negro grueso, sombra y contraste óptimo para no interferir con la interfaz nativa de TikTok/Reels:
   ```bash
   ffmpeg -i raw_video.mp4 -vf "subtitles=final_subs.srt:force_style='FontName=Montserrat,FontSize=18,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=3,Outline=2,Alignment=2,MarginV=120'" -c:v libx264 -c:a copy subtitled_video.mp4
   ```

---

### Paso 6: Sound Design & Audio Ducking
Un video sin música de fondo carece de impacto emocional:
- Se toma una pista de la librería (`resource/bg-music/`).
- FFmpeg aplica **Audio Ducking**: reduce el volumen de la música de fondo a un nivel sutil (ej. 10% - 15%) debajo de la voz principal, con decaimiento suave (`dropout_transition=2`):
   ```bash
   ffmpeg -i voice.wav -i bg_music.wav -filter_complex "[1:a]volume=0.12[bg];[0:a][bg]amix=inputs=2:duration=first:dropout_transition=2[out]" -map "[out]" final_audio.wav
   ```

---

### Paso 7: Exportación Final y Adaptación a Redes Sociales
El pipeline entrega:
- Video final en formato 1080x1920 (9:16) optimizado para TikTok, Reels y Shorts.
- **Copy de Publicación:** Gancho en primera línea, cuerpo explicativo y CTA.
- **Hashtags Estratégicos:** Mezcla de nicho (#Trading, #AsTrade, #FinanzasPersonales), generales (#DesarrolloPersonal, #Mindset) y de plataforma (#fyp, #parati).
- **Adaptación a Carrusel / Post estático:** Las 12-16 escenas del JSON se pueden exportar directamente como láminas secuenciales para Instagram Carousel o hilos en X/Twitter.

---

## 🔄 El Pivote de Nicho en 3 Elementos

Para cambiar radicalmente el tipo de contenido que produce la fábrica (por ejemplo, pasar de finanzas a terror, motivación o trading de AsTrade), **solo se modifican 3 cosas**:

| Elemento | Qué cambiar | Dónde se ubica |
| :--- | :--- | :--- |
| **1. Referencias Visuales** | Imágenes con la paleta, estética y estilo gráfico deseado | `resource/reference/*.png` |
| **2. Música de Fondo** | Pistas de audio acorde a la atmósfera (épica, tensa, lofi, etc.) | `resource/bg-music/*.wav` |
| **3. Prompts Maestros** | La idea base, la categoría, el tono narrativo y el vocabulario | `pipeline/prompt_base/constants.py` |

---

## 🎯 Aplicación Específica para AsTrade (Trading SaaS)

Para promocionar **AsTrade** en TikTok e Instagram de forma continua y renovada por días:

### 1. Pilares de Contenido Diario (Ciclo de 7 Días)
- **Lunes (Psicología & Disciplina):** *"Por qué el 90% de los traders quema su cuenta en el primer mes (y cómo romper el ciclo)"*.
- **Martes (Gestión de Riesgo):** *"La regla del 1%: Cómo sobrevivir a 10 operaciones perdedoras consecutivas"*.
- **Miércoles (Estrategia & Métricas):** *"Deja de mirar el P&L en dólares: La métrica que los traders institucionales usan (R:R y Profit Factor)"*.
- **Jueves (Errores Comunes):** *"Sobreoperar por revancha: La trampa cerebral que arruina tu semana en 15 minutos"*.
- **Viernes (Journaling & Datos):** *"Si no tienes un registro de tus operaciones, no haces trading: juegas al casino"*.
- **Sábado (Caso de Estudio):** *"Desglose de un trade 1:3 en AsTrade: Entrada, Gestión, Full Take Profit"*.
- **Domingo (Preparación Semanal):** *"Rutina de 20 minutos de domingo para operar con calma de lunes a viernes"*.

### 2. Estilo Visual Recomendado (`trading_dark_glow`)
- Fondo: Pizarra grafito ultra-oscuro (`#0a0f1d`).
- Acentos: Verde esmeralda neón (`#10b981`), cian digital (`#06b6d4`), velas japonesas luminosas y gráficos limpios.
- Enfoque: Cero humo, cero falsas promesas de millones rápidos, 100% rigor analítico y profesionalismo.

---

## 🛡️ Resiliencia y Manejo de Errores

1. **Errores 500 / Rate Limits de la API de Gemini:**
   - La arquitectura almacena el progreso de cada idea en un archivo `state` (`SCRIPT_GENERATED`, `AUDIO_GENERATED`, etc.).
   - Si la API se satura, el proceso no se pierde: simplemente reintentar o re-ejecutar el comando; el pipeline detecta los archivos ya creados y continúa desde el último paso exitoso.
2. **Coste por Video:**
   - Con la API de Gemini (AI Studio free tier o créditos de Google Cloud), cada video compuesto por 12-15 escenas de texto, audio e imágenes cuesta aproximadamente **$0.00 a $0.05 USD** (prácticamente cero).

---

## 📂 Recursos de la Skill

- **Esquemas Pydantic:** [schemas.py](file:///c:/Users/Juan/Desktop/trading-saas/.agents/skills/ai-content-automation/references/schemas.py)
- **Prompts y Presets:** [prompts.py](file:///c:/Users/Juan/Desktop/trading-saas/.agents/skills/ai-content-automation/references/prompts.py)
- **Script Orquestador:** [pipeline_orchestrator.py](file:///c:/Users/Juan/Desktop/trading-saas/.agents/skills/ai-content-automation/scripts/pipeline_orchestrator.py)
