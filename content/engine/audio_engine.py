"""Motor de síntesis de voz neural y extracción de marcas temporales para AsTrade.

Utiliza Edge-TTS para sintetizar voz neural institucional (es-MX-JorgeNeural con fallback
a es-MX-DaliaNeural), procesa fonética de trading y extrae marcas temporales exactas
por palabra (WordBoundary) para subtítulos dinámicos de alta retención.
"""

import asyncio
import json
import os
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import edge_tts

# Asegurar directorios en sys.path
_content_dir = Path(__file__).resolve().parent.parent
if str(_content_dir) not in sys.path:
    sys.path.insert(0, str(_content_dir))
if str(_content_dir.parent) not in sys.path:
    sys.path.insert(0, str(_content_dir.parent))

try:
    from engine.phonetics import to_phonetic_spanish
except ImportError:
    try:
        from phonetics import to_phonetic_spanish
    except ImportError:
        from content.engine.phonetics import to_phonetic_spanish


@dataclass
class WordCue:
    """Marca temporal milimétrica para una palabra individual."""
    word: str
    start_ms: int
    end_ms: int
    duration_ms: int

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class AudioResult:
    """Resultado integral de la síntesis de audio y subtítulos."""
    audio_path: Path
    srt_path: Path
    cues_path: Path
    duration_seconds: float
    voice_used: str
    word_count: int
    word_cues: List[WordCue]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "audio_path": str(self.audio_path),
            "srt_path": str(self.srt_path),
            "cues_path": str(self.cues_path),
            "duration_seconds": self.duration_seconds,
            "voice_used": self.voice_used,
            "word_count": self.word_count,
            "word_cues": [c.to_dict() for c in self.word_cues],
        }


class AudioEngine:
    """Sintetizador neural de audio y generador de subtítulos sincronizados."""

    DEFAULT_VOICE = "es-MX-JorgeNeural"
    FALLBACK_VOICE = "es-MX-DaliaNeural"
    SECONDARY_FALLBACK = "es-ES-AlvaroNeural"

    def __init__(
        self,
        voice: str = DEFAULT_VOICE,
        fallback_voice: str = FALLBACK_VOICE,
        rate: str = "+0%",
        pitch: str = "+0Hz",
        volume: str = "+0%",
    ):
        self.voice = voice
        self.fallback_voice = fallback_voice
        self.rate = rate
        self.pitch = pitch
        self.volume = volume

    async def _stream_tts(
        self, text: str, voice: str
    ) -> Tuple[bytes, List[WordCue], str]:
        """Ejecuta el stream de Edge-TTS capturando audio y eventos WordBoundary."""
        communicate = edge_tts.Communicate(
            text=text,
            voice=voice,
            rate=self.rate,
            volume=self.volume,
            pitch=self.pitch,
            boundary="WordBoundary",
        )

        audio_buffer = bytearray()
        submaker = edge_tts.SubMaker()
        word_cues: List[WordCue] = []

        async for chunk in communicate.stream():
            chunk_type = chunk.get("type")
            if chunk_type == "audio":
                audio_buffer.extend(chunk.get("data", b""))
            elif chunk_type == "WordBoundary":
                submaker.feed(chunk)
                # offset y duration vienen en unidades de 100ns (10,000 por milisegundo)
                offset = chunk.get("offset", 0)
                duration = chunk.get("duration", 0)
                word_text = chunk.get("text", "").strip()

                start_ms = int(offset / 10_000)
                duration_ms = int(duration / 10_000)
                end_ms = start_ms + duration_ms

                if word_text:
                    word_cues.append(
                        WordCue(
                            word=word_text,
                            start_ms=start_ms,
                            end_ms=end_ms,
                            duration_ms=duration_ms,
                        )
                    )

        srt_content = submaker.get_srt()
        return bytes(audio_buffer), word_cues, srt_content

    async def synthesize_async(
        self,
        text: str,
        output_name: str,
        output_dir: Path,
        apply_phonetics: bool = True,
    ) -> AudioResult:
        """Sintetiza audio de forma asíncrona con fallback automático de voz."""
        if not text or not text.strip() or not re.search(r"\w", text):
            raise ValueError("Text contains no pronounceable characters")

        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        script_text = to_phonetic_spanish(text) if apply_phonetics else text
        if not script_text or not script_text.strip() or not re.search(r"\w", script_text):
            raise ValueError("Text contains no pronounceable characters")

        audio_bytes = b""
        word_cues: List[WordCue] = []
        srt_content = ""
        voice_selected = self.voice

        voices_to_try = [self.voice, self.fallback_voice, self.SECONDARY_FALLBACK]
        last_error: Optional[Exception] = None

        for voice in voices_to_try:
            try:
                audio_bytes, word_cues, srt_content = await self._stream_tts(
                    script_text, voice
                )
                if audio_bytes and len(audio_bytes) > 1024:
                    voice_selected = voice
                    break
            except Exception as e:
                last_error = e
                continue
        else:
            raise RuntimeError(
                f"Failed to synthesize audio with voices {voices_to_try}: {last_error}"
            )

        # Rutas de salida
        audio_path = output_dir / f"{output_name}.mp3"
        srt_path = output_dir / f"{output_name}.srt"
        cues_path = output_dir / f"{output_name}.cues.json"

        # Guardar archivo MP3
        with open(audio_path, "wb") as f:
            f.write(audio_bytes)

        # Guardar archivo SRT
        with open(srt_path, "w", encoding="utf-8") as f:
            f.write(srt_content)

        # Guardar archivo de marcas temporales JSON
        with open(cues_path, "w", encoding="utf-8") as f:
            json.dump(
                [c.to_dict() for c in word_cues],
                f,
                ensure_ascii=False,
                indent=2,
            )

        # Calcular duración total estimada en segundos
        if word_cues:
            duration_sec = word_cues[-1].end_ms / 1000.0
        else:
            duration_sec = len(audio_bytes) / 3000.0  # Aproximación conservadora

        return AudioResult(
            audio_path=audio_path,
            srt_path=srt_path,
            cues_path=cues_path,
            duration_seconds=duration_sec,
            voice_used=voice_selected,
            word_count=len(word_cues),
            word_cues=word_cues,
        )

    def synthesize(
        self,
        text: str,
        output_name: str,
        output_dir: Path,
        apply_phonetics: bool = True,
    ) -> AudioResult:
        """Punto de entrada síncrono para síntesis de audio."""
        return asyncio.run(
            self.synthesize_async(
                text=text,
                output_name=output_name,
                output_dir=output_dir,
                apply_phonetics=apply_phonetics,
            )
        )


if __name__ == "__main__":
    engine = AudioEngine()
    test_text = (
        "En AsTrade, cuando operas EURUSD con 1:3 RR y buscas tu TP en 60 pips, "
        "debes colocar el SL en 20 pips para proteger tu Drawdown. "
        "Visita astradehub.com para profesionalizar tu bitácora de trading."
    )
    test_dir = _content_dir / "deliverables" / "copies"
    result = engine.synthesize(test_text, "test_audio_sample", test_dir)
    print("Synthesized audio successfully!")
    print(f"Audio path: {result.audio_path} ({os.path.getsize(result.audio_path)} bytes)")
    print(f"SRT path: {result.srt_path} ({os.path.getsize(result.srt_path)} bytes)")
    print(f"Cues path: {result.cues_path}")
    print(f"Duration: {result.duration_seconds:.2f}s | Words: {result.word_count}")
    print(f"Voice used: {result.voice_used}")
