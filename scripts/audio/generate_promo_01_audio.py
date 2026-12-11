"""
Generador de Audio Bilingüe para Video Promocional #1 — AsTrade TikTok & Instagram Reels
Genera:
1. Locución en Español (es-MX-JorgeNeural) con ritmo ágil para redes sociales (+5% speed).
2. Locución en Inglés (en-US-ChristopherNeural) con tono institucional de alta retención (+5% speed).
3. Manifest JSON estructurado con marcas de tiempo para sincronización de subtítulos karaoke.
"""

import os
import sys
import json
import asyncio
import subprocess
import re
import edge_tts

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
AUDIO_DIR = os.path.join(BASE_DIR, "scratch", "promo_01", "audio")
os.makedirs(AUDIO_DIR, exist_ok=True)

VOICE_ES = "es-MX-JorgeNeural"
VOICE_EN = "en-US-ChristopherNeural"
RATE = "+5%"
VOLUME = "+0%"

def to_phonetic_spanish(text: str) -> str:
    """
    Aplica normalización fonética estricta para la voz es-MX-JorgeNeural,
    siguiendo los estándares acordados en los tutoriales de AsTrade:
    - Términos de trading con pronunciación anglosajona precisa (tréider, tréiding, tréids).
    - Marca AsTrade con separación institucional ('As Trade').
    - Nombres técnicos (setups -> sétaps).
    - Métricas financieras (P&L / P and L -> Pé y Ele).
    - Eventos (Black Friday -> Black Fráidei).
    """
    replacements = [
        # Marcas y dominios
        (r'\bAsTrade\b', 'As Trade'),
        (r'\bAs-Trade\b', 'As Trade'),
        (r'\bastradehub punto com\b', 'As Trade jób punto com'),
        (r'\bastradehub\.com\b', 'As Trade jób punto com'),
        (r'\bastrade\b', 'as trade'),

        # Terminología Trading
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

        # P&L / P and L
        (r'\bP and L\b', 'Pé y Ele'),
        (r'\bp and l\b', 'Pé y Ele'),
        (r'\bP&L\b', 'Pé y Ele'),
        (r'\bp&l\b', 'Pé y Ele'),
        (r'\bP y L\b', 'Pé y Ele'),

        # Eventos y campañas
        (r'\bBlack Friday\b', 'Black Fráidei'),
        (r'\bblack friday\b', 'black fráidei'),

        # Sesiones
        (r'\bNew York\b', 'Nueva York'),
        (r'\bnew york\b', 'Nueva York'),

        # Restaurar As Trade en caso de que As Tréid haya ocurrido
        (r'\bAs Tréid\b', 'As Trade'),
        (r'\bas tréid\b', 'as trade'),
    ]

    res = text
    for pat, rep in replacements:
        res = re.sub(pat, rep, res)
    return res

SCRIPT_ES = [
    {
        "id": "scene1_hook",
        "scene": 1,
        "title": "El Hook",
        "text": "Pensabas que tu estrategia de trading no funcionaba... hasta que auditaste tus números reales."
    },
    {
        "id": "scene2_pain",
        "scene": 2,
        "title": "La Fuga de Capital",
        "text": "Muchos traders ganan miles de dólares en Nueva York, pero lo devuelven todo operando Londres sin darse cuenta."
    },
    {
        "id": "scene3_utility",
        "scene": 3,
        "title": "Calendario y Métricas AsTrade",
        "text": "El Calendario de Rendimiento de AsTrade audita tu P and L día a día. Filtra tus operaciones por sesión, descubre tus setups ganadores y elimina lo que te desangra."
    },
    {
        "id": "scene4_launch_cta",
        "scene": 4,
        "title": "Lanzamiento y Black Friday",
        "text": "Lanzamiento oficial este treinta de noviembre a las veintiún horas España. Descuento especial de Black Friday hasta el seis de diciembre. Entra al enlace de la bio."
    }
]

SCRIPT_EN = [
    {
        "id": "scene1_hook",
        "scene": 1,
        "title": "The Hook",
        "text": "You thought your trading strategy was broken... until you actually tracked your real data."
    },
    {
        "id": "scene2_pain",
        "scene": 2,
        "title": "The Hidden Leak",
        "text": "Most traders make thousands during New York session, only to give it all back trading London without even realizing it."
    },
    {
        "id": "scene3_utility",
        "scene": 3,
        "title": "AsTrade Calendar & Metrics",
        "text": "AsTrade's Performance Calendar tracks your P and L day by day. Filter trades by session, uncover your most profitable setups, and immediately eliminate what is draining your capital."
    },
    {
        "id": "scene4_launch_cta",
        "scene": 4,
        "title": "Official Launch & Black Friday",
        "text": "Official launch this November thirtieth at nine PM Spain time. Exclusive Black Friday discount until December sixth. Click the link in bio to secure your access."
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

async def synthesize(text, voice, out_path):
    communicate = edge_tts.Communicate(text, voice, rate=RATE, volume=VOLUME)
    await communicate.save(out_path)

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

def generate_silence(duration_sec, out_path):
    cmd = [
        "ffmpeg", "-y", "-f", "lavfi",
        "-i", "anullsrc=r=24000:cl=mono",
        "-t", str(duration_sec),
        "-c:a", "libmp3lame", "-q:a", "2",
        out_path
    ]
    subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)

async def process_language(lang_code, script_blocks, voice):
    print(f"\n🎙️ Generando locución en {lang_code.upper()} con {voice}...")
    seg_files = []
    blocks_meta = []
    cumulative_time = 0.0
    silence_dur = 0.45  # Breve pausa natural entre escenas

    for i, blk in enumerate(script_blocks):
        seg_name = f"{lang_code}_scene_{blk['scene']}_{blk['id']}.mp3"
        seg_path = os.path.join(AUDIO_DIR, seg_name)
        phonetic_text = to_phonetic_spanish(blk["text"]) if lang_code == "es" else blk.get("phonetic", blk["text"])
        await synthesize(phonetic_text, voice, seg_path)
        dur = get_audio_duration(seg_path)

        seg_files.append(seg_path)
        start_t = cumulative_time
        end_voice_t = start_t + dur

        if i < len(script_blocks) - 1:
            silence_path = os.path.join(AUDIO_DIR, f"{lang_code}_silence_{i+1}.mp3")
            generate_silence(silence_dur, silence_path)
            seg_files.append(silence_path)
            cumulative_time = end_voice_t + silence_dur
        else:
            cumulative_time = end_voice_t

        blocks_meta.append({
            "scene": blk["scene"],
            "id": blk["id"],
            "title": blk["title"],
            "text": blk["text"],
            "phonetic": phonetic_text,
            "audio_file": seg_name,
            "start": round(start_t, 2),
            "duration": round(dur, 2),
            "end": round(end_voice_t, 2)
        })
        print(f"   [Escena {blk['scene']}] {blk['title']} ({dur:.2f}s): {blk['text'][:45]}... ➔ '{phonetic_text[:45]}...'")

    # Pista continua
    master_path = os.path.join(AUDIO_DIR, f"promo_01_{lang_code}_master_voice.mp3")
    concatenate_audios(seg_files, master_path)
    total_dur = get_audio_duration(master_path)
    print(f"✅ Master {lang_code.upper()} finalizado: {master_path} ({total_dur:.2f}s)")

    return {
        "language": lang_code,
        "voice": voice,
        "master_audio": os.path.basename(master_path),
        "total_duration": round(total_dur, 2),
        "scenes": blocks_meta
    }

async def main():
    print("=" * 70)
    print("🚀 ASTRADE PROMO #1 — GENERADOR DE AUDIO MAESTRO BILINGÜE")
    print("=" * 70)

    es_result = await process_language("es", SCRIPT_ES, VOICE_ES)
    en_result = await process_language("en", SCRIPT_EN, VOICE_EN)

    manifest = {
        "campaign": "AsTrade Launch & Black Friday 2026",
        "launch_date": "2026-11-30 21:00:00 CET",
        "black_friday_end": "2026-12-06 23:59:59 CET",
        "spanish": es_result,
        "english": en_result
    }

    manifest_path = os.path.join(AUDIO_DIR, "manifest_promo_01.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)

    print("\n" + "=" * 70)
    print(f"📄 Manifest bilingüe guardado con éxito: {manifest_path}")
    print("=" * 70)

if __name__ == "__main__":
    asyncio.run(main())
