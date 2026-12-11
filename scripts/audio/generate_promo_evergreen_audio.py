"""
Generador de Audio Maestro Bilingüe — AsTrade Promo Evergreen (Estilo de Referencia 71s)
Produce:
1. Locución en Español (es-MX-JorgeNeural) con normalización fonética estricta y ritmo dinámico.
2. Locución en Inglés (en-US-ChristopherNeural) con cadencia clara e institucional.
3. Marcas de tiempo de oraciones y palabras (JSON manifest) para sincronización del motor Karaoke HTML.
"""

import os
import sys
import json
import asyncio
import subprocess
import re
import edge_tts

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
AUDIO_DIR = os.path.join(BASE_DIR, "scratch", "promo_evergreen", "audio")
os.makedirs(AUDIO_DIR, exist_ok=True)

VOICE_ES = "es-MX-JorgeNeural"
VOICE_EN = "en-US-ChristopherNeural"
RATE_ES = "+12%"
RATE_EN = "+7%"
VOLUME = "+0%"

def to_phonetic_spanish(text: str) -> str:
    """Normalización fonética estricta para es-MX-JorgeNeural en AsTrade."""
    replacements = [
        # Dominios y marca
        (r'\bAsTrade\b', 'As Trade'),
        (r'\bAs-Trade\b', 'As Trade'),
        (r'\bastradehub\.com\b', 'As Trade jób punto com'),
        (r'\bastradehub punto com\b', 'As Trade jób punto com'),
        (r'\bAs Trade jób punto com\b', 'As Trade jób punto com'),

        # Terminología de Trading
        (r'\btrading\b', 'tréiding'),
        (r'\bTrading\b', 'Tréiding'),
        (r'\btraders\b', 'tréiders'),
        (r'\bTraders\b', 'Tréiders'),
        (r'\btrader\b', 'tréider'),
        (r'\bTrader\b', 'Tréider'),
        (r'\btrades\b', 'tréids'),
        (r'\bTrades\b', 'Tréids'),
        (r'\btrade\b', 'tréid'),
        (r'\bTrade\b', 'Tréid'),

        # Setups y configuraciones
        (r'\bsetups\b', 'sétaps'),
        (r'\bSetups\b', 'Sétaps'),
        (r'\bsetup\b', 'sétap'),
        (r'\bSetup\b', 'Sétap'),

        # Risk and execution terms
        (r'\bstop loss\b', 'estóp los'),
        (r'\bStop Loss\b', 'Estóp Los'),
        (r'\bdrawdown\b', 'dróudaun'),
        (r'\bDrawdown\b', 'Dróudaun'),
        (r'\bP&L\b', 'Pé y Ele'),
        (r'\bPnL\b', 'Pé y Ele'),

        # Restaurar As Trade en caso de reemplazo indeseado
        (r'\bAs Tréid\b', 'As Trade'),
        (r'\bas tréid\b', 'as trade'),
    ]

    res = text
    for pat, rep in replacements:
        res = re.sub(pat, rep, res)
    return res

SCRIPT_ES = [
    # Escena 1: Hook (0s - ~13s)
    {
        "scene": 1,
        "id": "hook_1",
        "title": "Hook - El error de 3 segundos",
        "text": "El noventa por ciento de los traders no pierde sus cuentas por un mal análisis del mercado.",
        "display_text": "El 90% de los traders no pierde por su análisis del mercado.",
        "badge_word": "traders",
        "badge_color": "blue"
    },
    {
        "scene": 1,
        "id": "hook_2",
        "title": "Hook - La pérdida bajo presión",
        "text": "Pierden por un error de cálculo de tres segundos bajo presión.",
        "display_text": "Pierden por un error de cálculo de 3 segundos bajo presión.",
        "badge_word": "3 segundos",
        "badge_color": "red"
    },
    {
        "scene": 1,
        "id": "hook_3",
        "title": "Hook - ¿Eres tú?",
        "text": "Y seguramente, tú eres uno de ellos.",
        "display_text": "Y seguramente, tú eres uno de ellos.",
        "badge_word": "tú",
        "badge_color": "orange"
    },

    # Escena 2: Duelo A/B (13s - ~27s)
    {
        "scene": 2,
        "id": "duel_1",
        "title": "Duelo - Misma entrada",
        "text": "Mira esto. Dos traders ven exactamente la misma oportunidad de entrada.",
        "display_text": "Dos traders ven exactamente la misma oportunidad de entrada.",
        "badge_word": "Dos traders",
        "badge_color": "blue"
    },
    {
        "scene": 2,
        "id": "duel_2",
        "title": "Trader A - Cálculo manual",
        "text": "El primero abre una calculadora web lenta o hace números de memoria.",
        "display_text": "El Trader A abre una calculadora lenta o calcula de memoria.",
        "badge_word": "Trader A",
        "badge_color": "orange"
    },
    {
        "scene": 2,
        "id": "duel_3",
        "title": "Trader A - Sobreapalancado",
        "text": "Tarda cuarenta y cinco segundos, redondea el lotaje a ojo y entra sobreapalancado.",
        "display_text": "Tarda 45 segundos, redondea a ojo y entra sobreapalancado.",
        "badge_word": "45 segundos",
        "badge_color": "red"
    },

    # Escena 3: Calculadora con Setups en Grupo (27s - ~42s)
    {
        "scene": 3,
        "id": "calc_1",
        "title": "Trader B - Con AsTrade",
        "text": "El segundo trader usa AsTrade.",
        "display_text": "El Trader B usa AsTrade.",
        "badge_word": "AsTrade",
        "badge_color": "green"
    },
    {
        "scene": 3,
        "id": "calc_2",
        "title": "Calculadora - Grupos y setups",
        "text": "Tiene sus activos organizados por grupos y sus setups favoritos guardados.",
        "display_text": "Tiene sus activos organizados por grupos y setups guardados.",
        "badge_word": "setups",
        "badge_color": "green"
    },
    {
        "scene": 3,
        "id": "calc_3",
        "title": "Calculadora - Cálculo milimétrico",
        "text": "Solo ingresa su stop loss en pips, y en menos de dos segundos tiene el lotaje exacto milimétrico.",
        "display_text": "Ingresa su stop loss, y en menos de 2 segundos tiene el lotaje exacto.",
        "badge_word": "2 segundos",
        "badge_color": "green"
    },
    {
        "scene": 3,
        "id": "calc_4",
        "title": "Calculadora - Riesgo blindado",
        "text": "Cero estrés, cero dudas y riesgo matemáticamente blindado.",
        "display_text": "Cero estrés, cero dudas y riesgo matemáticamente blindado.",
        "badge_word": "blindado",
        "badge_color": "green"
    },

    # Escena 4: Bitácora Multicuenta y Drawdown (42s - ~58s)
    {
        "scene": 4,
        "id": "journal_1",
        "title": "Bitácora - La mitad del camino",
        "text": "Pero calcular bien es solo la mitad del camino.",
        "display_text": "Pero calcular bien es solo la mitad del camino.",
        "badge_word": "la mitad",
        "badge_color": "blue"
    },
    {
        "scene": 4,
        "id": "journal_2",
        "title": "Bitácora - No mezclar cuentas",
        "text": "Si mezclas tu capital personal con tus cuentas de fondeo, estás operando a ciegas.",
        "display_text": "Si mezclas tu capital con cuentas de fondeo, operas a ciegas.",
        "badge_word": "fondeo",
        "badge_color": "red"
    },
    {
        "scene": 4,
        "id": "journal_3",
        "title": "Bitácora - Control de drawdown en vivo",
        "text": "Con la bitácora de AsTrade gestionas cada cuenta por separado, defines metas claras y monitoreas tu drawdown en tiempo real.",
        "display_text": "Con AsTrade gestionas cuentas separadas y controlas tu drawdown en vivo.",
        "badge_word": "drawdown",
        "badge_color": "blue"
    },

    # Escena 5: Filosofía y CTA Evergreen (58s - ~71s)
    {
        "scene": 5,
        "id": "cta_1",
        "title": "Filosofía - Matemática > Adivinar",
        "text": "El trading no consiste en adivinar el mercado. Consiste en dominar la matemática del riesgo.",
        "display_text": "El trading no es adivinar. Es dominar la matemática del riesgo.",
        "badge_word": "matemática",
        "badge_color": "green"
    },
    {
        "scene": 5,
        "id": "cta_2",
        "title": "CTA - Deja de operar a ciegas",
        "text": "Deja de operar a ciegas.",
        "display_text": "Deja de operar a ciegas.",
        "badge_word": "a ciegas",
        "badge_color": "orange"
    },
    {
        "scene": 5,
        "id": "cta_3",
        "title": "CTA - Prueba gratuita",
        "text": "Entra ahora en astradehub.com y empieza tu prueba gratuita hoy mismo.",
        "display_text": "Entra en astradehub.com y empieza tu prueba gratuita.",
        "badge_word": "prueba gratuita",
        "badge_color": "green"
    }
]

SCRIPT_EN = [
    # Scene 1: Hook (0s - ~13s)
    {
        "scene": 1,
        "id": "hook_1",
        "title": "Hook - 90% of traders",
        "text": "Ninety percent of traders don't blow their accounts because of bad market analysis.",
        "display_text": "90% of traders don't blow accounts from bad market analysis.",
        "badge_word": "traders",
        "badge_color": "blue"
    },
    {
        "scene": 1,
        "id": "hook_2",
        "title": "Hook - 3 second mistake",
        "text": "They lose them from a three-second calculation mistake under pressure.",
        "display_text": "They lose them from a 3-second calculation mistake under pressure.",
        "badge_word": "3 seconds",
        "badge_color": "red"
    },
    {
        "scene": 1,
        "id": "hook_3",
        "title": "Hook - Are you one?",
        "text": "And honestly, you might be one of them.",
        "display_text": "And honestly, you might be one of them.",
        "badge_word": "you",
        "badge_color": "orange"
    },

    # Scene 2: Duel A/B (13s - ~27s)
    {
        "scene": 2,
        "id": "duel_1",
        "title": "Duel - Same setup",
        "text": "Watch this. Two traders spot the exact same market setup.",
        "display_text": "Two traders spot the exact same market setup.",
        "badge_word": "Two traders",
        "badge_color": "blue"
    },
    {
        "scene": 2,
        "id": "duel_2",
        "title": "Trader A - Slow calculator",
        "text": "The first one opens a clunky web calculator or tries doing mental math.",
        "display_text": "Trader A opens a clunky calculator or does mental math.",
        "badge_word": "Trader A",
        "badge_color": "orange"
    },
    {
        "scene": 2,
        "id": "duel_3",
        "title": "Trader A - Overleveraged",
        "text": "He wastes forty-five seconds, guesses his position size, and enters overleveraged.",
        "display_text": "He wastes 45 seconds, guesses size, and enters overleveraged.",
        "badge_word": "45 seconds",
        "badge_color": "red"
    },

    # Scene 3: Calculator with Group Setups (27s - ~42s)
    {
        "scene": 3,
        "id": "calc_1",
        "title": "Trader B - Uses AsTrade",
        "text": "The second trader uses AsTrade.",
        "display_text": "Trader B uses AsTrade.",
        "badge_word": "AsTrade",
        "badge_color": "green"
    },
    {
        "scene": 3,
        "id": "calc_2",
        "title": "Calculator - Saved setups",
        "text": "All his assets are organized into groups with his saved setups.",
        "display_text": "His assets are organized into groups with saved setups.",
        "badge_word": "setups",
        "badge_color": "green"
    },
    {
        "scene": 3,
        "id": "calc_3",
        "title": "Calculator - Exact lot size",
        "text": "He types his stop loss in pips, and in less than two seconds, gets the exact lot size.",
        "display_text": "Types his stop loss, and in under 2 seconds gets exact lot size.",
        "badge_word": "2 seconds",
        "badge_color": "green"
    },
    {
        "scene": 3,
        "id": "calc_4",
        "title": "Calculator - Locked risk",
        "text": "Zero panic, zero guesswork, and mathematically locked risk.",
        "display_text": "Zero panic, zero guesswork, and mathematically locked risk.",
        "badge_word": "locked risk",
        "badge_color": "green"
    },

    # Scene 4: Multi-Account Journal & Drawdown (42s - ~58s)
    {
        "scene": 4,
        "id": "journal_1",
        "title": "Journal - Half the battle",
        "text": "Sizing your trade right is only half the battle.",
        "display_text": "Sizing your trade right is only half the battle.",
        "badge_word": "half the battle",
        "badge_color": "blue"
    },
    {
        "scene": 4,
        "id": "journal_2",
        "title": "Journal - Don't mix accounts",
        "text": "If you mix your personal capital with your prop firm evaluations, you are trading blind.",
        "display_text": "Mixing personal capital with prop firm evals leaves you blind.",
        "badge_word": "prop firm",
        "badge_color": "red"
    },
    {
        "scene": 4,
        "id": "journal_3",
        "title": "Journal - Drawdown in real time",
        "text": "With AsTrade's multi-account journal, you track each account independently, set clear targets, and monitor your drawdown in real time.",
        "display_text": "With AsTrade you track separate accounts and monitor drawdown live.",
        "badge_word": "drawdown",
        "badge_color": "blue"
    },

    # Scene 5: Philosophy & Evergreen CTA (58s - ~71s)
    {
        "scene": 5,
        "id": "cta_1",
        "title": "Philosophy - Math over guessing",
        "text": "Trading isn't about predicting the market. It's about mastering the math of risk.",
        "display_text": "Trading isn't predicting. It's mastering the math of risk.",
        "badge_word": "math of risk",
        "badge_color": "green"
    },
    {
        "scene": 5,
        "id": "cta_2",
        "title": "CTA - Stop trading blind",
        "text": "Stop trading in the dark.",
        "display_text": "Stop trading in the dark.",
        "badge_word": "in the dark",
        "badge_color": "orange"
    },
    {
        "scene": 5,
        "id": "cta_3",
        "title": "CTA - Start free trial",
        "text": "Visit astradehub.com right now and start your free trial today.",
        "display_text": "Visit astradehub.com and start your free trial today.",
        "badge_word": "free trial",
        "badge_color": "green"
    }
]

def get_audio_duration(file_path):
    cmd = [
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        file_path
    ]
    try:
        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
        return float(res.stdout.strip())
    except Exception:
        return 0.0

async def synthesize_with_boundaries(text, voice, rate, out_path, max_retries=3):
    """Sintetiza audio con reintentos y extrae marcas de tiempo de oraciones."""
    for attempt in range(max_retries):
        try:
            communicate = edge_tts.Communicate(text, voice, rate=rate, volume=VOLUME)
            audio_data = bytearray()
            boundaries = []

            async for chunk in communicate.stream():
                if chunk["type"] == "audio":
                    audio_data.extend(chunk["data"])
                elif chunk["type"] == "SentenceBoundary":
                    boundaries.append({
                        "offset": chunk["offset"] / 10_000_000.0,
                        "duration": chunk["duration"] / 10_000_000.0,
                        "text": chunk["text"]
                    })

            if len(audio_data) > 0:
                with open(out_path, "wb") as f:
                    f.write(audio_data)
                return boundaries
        except Exception as e:
            print(f"      ⚠️ Reintento {attempt+1}/{max_retries} para '{text[:30]}...': {e}")
            await asyncio.sleep(1.2)

    raise RuntimeError(f"Fallo definitivo al sintetizar texto: '{text[:40]}...'")

def generate_silence(duration_sec, out_path):
    cmd = [
        "ffmpeg", "-y", "-f", "lavfi",
        "-i", "anullsrc=r=24000:cl=mono",
        "-t", str(duration_sec),
        "-c:a", "libmp3lame", "-q:a", "2",
        out_path
    ]
    subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)

def concatenate_audios(input_files, output_file):
    concat_list_path = os.path.join(AUDIO_DIR, "concat_temp.txt")
    with open(concat_list_path, "w", encoding="utf-8") as f:
        for fpath in input_files:
            fpath_clean = fpath.replace("\\", "/")
            f.write(f"file '{fpath_clean}'\n")

    cmd = [
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", concat_list_path,
        "-c:a", "libmp3lame", "-q:a", "2",
        output_file
    ]
    subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
    if os.path.exists(concat_list_path):
        os.remove(concat_list_path)

def compute_word_timings(display_text, start_time, duration):
    """Calcula marcas de tiempo para cada palabra ponderadas por longitud."""
    words = display_text.strip().split()
    if not words:
        return []

    weights = [len(w) + (1.5 if w.endswith((',', '.', ':', '?', '!')) else 0.0) for w in words]
    total_weight = sum(weights) or 1.0

    word_items = []
    current_t = start_time
    for w, wt in zip(words, weights):
        w_dur = (wt / total_weight) * duration
        word_items.append({
            "word": w,
            "start": round(current_t, 3),
            "end": round(current_t + w_dur, 3),
            "duration": round(w_dur, 3)
        })
        current_t += w_dur

    return word_items

async def process_language(lang_code, script_items, voice, rate):
    print(f"\n🎙️ Sintetizando audio {lang_code.upper()} con voz {voice} (rate: {rate})...")
    seg_files = []
    processed_items = []
    cumulative_time = 0.0

    for idx, item in enumerate(script_items):
        seg_filename = f"{lang_code}_item_{item['scene']}_{item['id']}.mp3"
        seg_path = os.path.join(AUDIO_DIR, seg_filename)

        spoken_text = to_phonetic_spanish(item["text"]) if lang_code == "es" else item["text"]
        await synthesize_with_boundaries(spoken_text, voice, rate, seg_path)
        dur = get_audio_duration(seg_path)

        seg_files.append(seg_path)
        item_start = cumulative_time
        item_end = item_start + dur

        is_scene_break = (idx < len(script_items) - 1 and script_items[idx + 1]["scene"] != item["scene"])
        silence_dur = 0.28 if is_scene_break else 0.12

        words_timing = compute_word_timings(item["display_text"], item_start, dur)

        processed_items.append({
            "scene": item["scene"],
            "id": item["id"],
            "title": item["title"],
            "text": item["text"],
            "display_text": item["display_text"],
            "badge_word": item.get("badge_word", ""),
            "badge_color": item.get("badge_color", "blue"),
            "audio_file": seg_filename,
            "start": round(item_start, 3),
            "duration": round(dur, 3),
            "end": round(item_end, 3),
            "words": words_timing
        })

        if idx < len(script_items) - 1:
            silence_filename = f"{lang_code}_silence_{idx}.mp3"
            silence_path = os.path.join(AUDIO_DIR, silence_filename)
            generate_silence(silence_dur, silence_path)
            seg_files.append(silence_path)
            cumulative_time = item_end + silence_dur
        else:
            cumulative_time = item_end

        print(f"   [{idx+1}/{len(script_items)}] Escena {item['scene']} ({dur:.2f}s): {item['display_text'][:42]}...")

    master_voice_filename = f"promo_evergreen_{lang_code}_master_voice.mp3"
    master_voice_path = os.path.join(AUDIO_DIR, master_voice_filename)
    concatenate_audios(seg_files, master_voice_path)
    total_duration = get_audio_duration(master_voice_path)

    print(f"✅ Master {lang_code.upper()} generado: {master_voice_path} ({total_duration:.2f}s)")

    return {
        "language": lang_code,
        "voice": voice,
        "master_audio": master_voice_filename,
        "total_duration": round(total_duration, 2),
        "items": processed_items
    }

async def main():
    print("=" * 70)
    print("🎬 ASTRADE PROMO EVERGREEN — GENERADOR DE AUDIO Y KARAOKE BILINGÜE")
    print("=" * 70)

    es_result = await process_language("es", SCRIPT_ES, VOICE_ES, RATE_ES)
    en_result = await process_language("en", SCRIPT_EN, VOICE_EN, RATE_EN)

    manifest = {
        "campaign": "AsTrade Promo Evergreen - Reference Style 71s",
        "reference_short_id": "hnh6Vc-R570",
        "target_aspect_ratio": "9:16 (1080x1920)",
        "fps": 60,
        "spanish": es_result,
        "english": en_result
    }

    manifest_path = os.path.join(AUDIO_DIR, "manifest_promo_evergreen.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)

    print("\n" + "=" * 70)
    print(f"📄 Manifest guardado en: {manifest_path}")
    print(f"⏱️ Duración Español: {es_result['total_duration']}s | Duración Inglés: {en_result['total_duration']}s")
    print("=" * 70)

if __name__ == "__main__":
    asyncio.run(main())
