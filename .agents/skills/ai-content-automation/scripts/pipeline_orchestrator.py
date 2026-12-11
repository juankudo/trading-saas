"""
Pipeline Orchestrator Script for Short-Form Video Automation.
Demonstrates end-to-end execution:
1. Script generation via Gemini
2. Voice synthesis via TTS (Gemini or Edge-TTS)
3. Whisper transcription & scene alignment
4. FFmpeg visual motion & speed synchronization
5. Subtitle rendering & background music mixing
"""

import asyncio
import json
import os
import subprocess
from pathlib import Path
from typing import Optional


class VideoAutomationPipeline:
    def __init__(self, workspace_dir: Path, gemini_api_key: Optional[str] = None):
        self.workspace_dir = Path(workspace_dir)
        self.workspace_dir.mkdir(parents=True, exist_ok=True)
        self.api_key = gemini_api_key or os.getenv("GEMINI_API_KEY")

    def run_command(self, cmd: list[str]) -> str:
        """Executes a subprocess command safely."""
        res = subprocess.run(cmd, capture_output=True, text=True, check=True)
        return res.stdout

    async def generate_tts_edge(self, text: str, output_wav: Path, voice: str = "es-MX-JorgeNeural"):
        """Alternative local/free TTS using edge-tts."""
        import edge_tts
        communicate = edge_tts.Communicate(text, voice)
        mp3_temp = output_wav.with_suffix(".mp3")
        await communicate.save(str(mp3_temp))
        
        # Convert MP3 to standard 24kHz Mono WAV
        cmd = [
            "ffmpeg", "-y", "-i", str(mp3_temp),
            "-ar", "24000", "-ac", "1", str(output_wav)
        ]
        subprocess.run(cmd, capture_output=True, check=True)
        if mp3_temp.exists():
            mp3_temp.unlink()

    def apply_ken_burns(self, image_path: Path, duration: float, output_mp4: Path, fps: int = 30):
        """Creates dynamic pan/zoom motion on a still image using FFmpeg."""
        total_frames = int(duration * fps)
        # Smooth zoom from 1.0 to 1.15 centered
        vf_filter = (
            f"scale=1080:1920:force_original_aspect_ratio=increase,"
            f"crop=1080:1920,"
            f"zoompan=z='min(zoom+0.0015,1.15)':d={total_frames}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1080x1920:fps={fps}"
        )
        cmd = [
            "ffmpeg", "-y", "-loop", "1", "-i", str(image_path),
            "-vf", vf_filter,
            "-t", f"{duration:.3f}",
            "-c:v", "libx264", "-pix_fmt", "yuv420p",
            str(output_mp4)
        ]
        subprocess.run(cmd, capture_output=True, check=True)

    def mix_audio_and_music(self, speech_wav: Path, bg_music: Path, output_wav: Path, bg_volume: float = 0.12):
        """Ducks background music under main voiceover."""
        filter_complex = (
            f"[1:a]volume={bg_volume}[bg];"
            f"[0:a][bg]amix=inputs=2:duration=first:dropout_transition=2[out]"
        )
        cmd = [
            "ffmpeg", "-y",
            "-i", str(speech_wav),
            "-i", str(bg_music),
            "-filter_complex", filter_complex,
            "-map", "[out]",
            "-c:a", "pcm_s16le",
            str(output_wav)
        ]
        subprocess.run(cmd, capture_output=True, check=True)

    def burn_styled_subtitles(self, video_mp4: Path, srt_path: Path, output_mp4: Path):
        """Burns dynamic stylized subtitles in bottom third."""
        # Convert path forward slashes for ffmpeg filter syntax
        srt_clean = str(srt_path).replace("\\", "/").replace(":", "\\:")
        subtitle_filter = (
            f"subtitles='{srt_clean}':force_style="
            f"'FontName=Montserrat,FontSize=18,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,"
            f"BackColour=&H80000000,BorderStyle=3,Outline=2,Shadow=0,Alignment=2,MarginV=120'"
        )
        cmd = [
            "ffmpeg", "-y",
            "-i", str(video_mp4),
            "-vf", subtitle_filter,
            "-c:v", "libx264", "-c:a", "copy",
            str(output_mp4)
        ]
        subprocess.run(cmd, capture_output=True, check=True)


if __name__ == "__main__":
    print("Video Automation Pipeline initialized.")
