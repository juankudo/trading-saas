"""
Pydantic Schemas for AI Content Automation Engine.
Defines data contracts for scripts, scenes, audio alignment, and pipeline state.
"""

from enum import Enum
from pathlib import Path
from typing import List, Optional
from pydantic import BaseModel, Field


class State(str, Enum):
    CREATED = "CREATED"
    SCRIPT_GENERATED = "SCRIPT_GENERATED"
    AUDIO_GENERATED = "AUDIO_GENERATED"
    VIDEO_GENERATED = "VIDEO_GENERATED"
    VIDEO_SUBTITLED = "VIDEO_SUBTITLED"
    VIDEO_MUSIC_GENERATED = "VIDEO_MUSIC_GENERATED"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class VideoOrientation(str, Enum):
    PORTRAIT = "9:16"      # Shorts, Reels, TikTok (1080x1920)
    LANDSCAPE = "16:9"     # YouTube Long Form (1920x1080)
    SQUARE = "1:1"         # Instagram Post (1080x1080)


class ImagePrompt(BaseModel):
    subjects: str = Field(description="Main subject or character, actions, and key objects in English")
    environment: str = Field(description="Background, setting, atmosphere, and context in English")
    lighting: str = Field(description="Lighting style, shadows, illumination, and color temperature in English")
    composition: str = Field(description="Camera shot, angle, framing, depth of field in English")
    style: str = Field(description="Consistent visual art style description in English")


class VideoPrompt(BaseModel):
    motion: str = Field(description="Dynamic motion description inside the scene in English")
    camera_movement: str = Field(description="Camera motion (pan, tilt, zoom, dolly) in English")
    transition: str = Field(description="Visual transition hint into next scene in English")
    duration_hint: float = Field(default=3.5, description="Expected duration in seconds")


class Scene(BaseModel):
    scene_number: int = Field(description="Sequential 1-based scene index")
    narration: str = Field(description="Voiceover line in Latin American Spanish (one concise sentence)")
    image_prompt: ImagePrompt = Field(description="Visual generation specifications in English")
    video_prompt: VideoPrompt = Field(description="Animation and motion specifications in English")
    aspect_ratio: str = Field(default="9:16", description="Target aspect ratio")


class VideoScript(BaseModel):
    title: str = Field(description="Catchy short title for the video")
    hook: str = Field(description="The opening 3-second hook concept")
    target_audience: str = Field(description="Audience segment and persona")
    scenes: List[Scene] = Field(description="Sequence of 12 to 16 scenes")

    @classmethod
    def get_json_format_instructions(cls) -> str:
        return f"\nRespond ONLY with valid JSON matching the schema:\n{cls.model_json_schema()}"


class SceneAlignment(BaseModel):
    scene_number: int = Field(description="1-based scene number relative to chunk")
    start_time: float = Field(description="Audio start time in seconds")
    end_time: float = Field(description="Audio end time in seconds")


class AudioAlignment(BaseModel):
    alignments: List[SceneAlignment] = Field(description="List of timestamps per scene")


class ScriptFormData(BaseModel):
    idea: str = Field(description="Core central topic or prompt")
    category: str = Field(default="finanzas", description="Niche category")
    tone: str = Field(default="educativo", description="Narrative tone")
    style: str = Field(default="stickman", description="Visual style preset")
    aspect_ratio: str = Field(default="9:16", description="Video format")
