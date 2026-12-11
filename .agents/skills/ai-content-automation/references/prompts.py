"""
Master Prompts and Style Presets for AI Content Automation.
Includes templates for Script generation, Voice direction, Audio alignment, and Niche pivoting.
"""

# Visual Style Presets (used in English image prompts)
STYLE_DESCRIPTIONS = {
    "stickman": (
        "Dynamic hand-drawn 2D webcomic sketch style, thick expressive black ink outlines, "
        "vibrant minimalist color palette for highlights, clean shading, white background with glowing accents."
    ),
    "trading_dark_glow": (
        "High-end fintech dark mode aesthetic, deep obsidian slate background (#0a0f1d), "
        "vibrant emerald green (#10b981) and neon cyan accents, glowing candlestick charts, "
        "sleek minimalist UI wireframes, crisp typography, premium institutional feel."
    ),
    "realistic": (
        "Photorealistic cinematic style, high-detail 8k rendering, natural dramatic volumetric lighting, "
        "professional photography quality, sharp focus, 35mm lens, rich cinematic color grading."
    ),
    "anime": (
        "Modern Japanese anime aesthetic, bold clean outlines, vibrant saturated colors, "
        "expressive character designs, dynamic composition, cel-shading with smooth atmospheric gradients."
    ),
    "flat_infographic": (
        "Clean modern flat design infographic style, geometric simplified shapes, bold solid colors, "
        "minimal isometric shadows, crisp iconography, professional corporate presentation look."
    ),
}

# Narrative Tone Presets
TONE_DESCRIPTIONS = {
    "educativo": "educativo y claro, con explicaciones precisas y ejemplos concretos, tono de mentor experto",
    "motivacional": "motivacional y enérgico, con urgencia y convicción, que inspire acción inmediata",
    "dramatico": "dramático y tenso, con narrativa de suspenso, giros inesperados e impacto emocional fuerte",
    "entretenimiento": "entretenido y dinámico, con ritmo ágil, momentos de sorpresa y enganche constante",
    "trading_psicologico": "revelador, directo y sin rodeos, confrontando los errores comunes de trading con mentalidad profesional",
}

# Niche Category Descriptions
CATEGORY_DESCRIPTIONS = {
    "trading_astrade": "trading disciplinado, psicología del trader, gestión de riesgo y métricas objetivas de AsTrade",
    "finanzas": "finanzas personales, reglas del dinero, ahorro inteligente e inversión",
    "horror": "horror psicológico, suspenso, fenómenos inexplicables y misterios oscuros",
    "motivacion": "superación personal, mentalidad de crecimiento, disciplina de acero y hábitos diarios",
    "ciencia_tech": "innovación, inteligencia artificial, curiosidades científicas y tecnología de vanguardia",
}

# 1. Master Script Generation Prompt
SCRIPT_GENERATION_PROMPT = """# 🎬 GENERADOR DE GUION AUTOMÁTICO — FORMATO CORTO (REELS / TIKTOK / SHORTS)

## CONTEXTO DE PRODUCCIÓN
**Idea Central:** {idea}
**Categoría:** {category_desc}
**Tono Narrativo:** {tone_desc}
**Formato de Video:** {aspect_ratio}

## ESTILO VISUAL OBLIGATORIO
Aplica EXACTAMENTE este estilo en el campo `style` de cada `image_prompt`:
`{style_desc}`
Formato de salida: `{aspect_ratio}`

## ARQUITECTURA DEL GUION (3 ACTOS ESTRICTOS)
1. **Acto 1 — Hook de Retención [Escenas 1-4]:**
   - El gancho DEBE detener el scroll en los primeros 3 segundos.
   - Rompe un patrón común o haz una pregunta incómoda / reveladora.
2. **Acto 2 — Desarrollo y Valor [Escenas 5-10]:**
   - Entrega la solución, regla o principio con datos o lógica irrefutable.
   - Ritmo constante, sin relleno ni palabras superfluas.
3. **Acto 3 — Resolución y CTA [Escenas 11-16]:**
   - Conclusión memorable y llamado a la acción concreto (ej. comentar, guardar, reflexionar o usar la herramienta).

## REGLAS OBLIGATORIAS
- **Narración (`narration`):** Una sola frase por escena, concisa y con ritmo, en ESPAÑOL LATINOAMERICANO neutro.
- **Visuales (`image_prompt`):** Todos los subcampos (subjects, environment, lighting, composition, style) en INGLÉS técnico.
- **Movimiento (`video_prompt`):** Instrucciones cinemáticas (motion, camera_movement, transition) en INGLÉS.
- **Duración Total:** 12 a 16 escenas (aprox. 50 a 65 segundos).
"""

# 2. Master Audio Narration Prompt
AUDIO_NARRATION_PROMPT = """Narra el siguiente guion con voz clara, expresiva y envolvente. 
Adapta el tono al contenido: mantén ritmo firme y seguro, proyecta autoridad y empatía, 
evita monotonía y modula pausas para enfatizar ideas clave. 
Lee exactamente el texto tal cual aparece, sin omitir ni agregar palabras:

{audio_text}"""

# 3. Master Audio Alignment Prompt (Whisper Segments -> Scene Timestamps)
AUDIO_ALIGNMENT_PROMPT = """# 🧠 PROMPT MAESTRO — ALINEACIÓN DE AUDIO Y TEXTO (SCENE SLICING)

Eres un ingeniero de sonido y sincronización audiovisual. Tu tarea es mapear los tiempos de inicio y fin para cada escena basándote en la transcripción con timestamps de Whisper.

## DATOS DE WHISPER (TIMESTAMPS):
{whisper_data}

## GUION ORIGINAL POR ESCENAS:
{scenes_data}

## INSTRUCCIONES CRÍTICAS:
1. Devuelve exactamente {expected_count} escenas en formato JSON.
2. Cada escena debe tener `scene_number`, `start_time` (segundos float) y `end_time` (segundos float).
3. `start_time` de la escena 1 siempre inicia en 0.000s.
4. El fin de una escena (`end_time`) debe enlazar directamente con el inicio de la siguiente.
5. Duración mínima por escena: 0.50s.
6. Responde ÚNICAMENTE en JSON con la clave `alignments`.
"""
