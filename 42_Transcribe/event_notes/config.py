from __future__ import annotations

from pathlib import Path
from pydantic import BaseModel, Field


class AppConfig(BaseModel):
    outputs_dir: Path = Field(default=Path("outputs"))
    model: str = Field(default="large-v3")
    language: str | None = Field(
        default=None,
        description="Optional language hint for Whisper (e.g., 'ar', 'en', 'fr'). None = auto-detect.",
    )
    compute_type: str = Field(default="float16", description="Whisper compute type: float16/int8/...")
    device: str = Field(default="auto", description="auto/cuda/cpu")
    max_summary_bullets: int = Field(default=10)
    min_segment_chars: int = Field(default=40)


DEFAULT_CONFIG = AppConfig()
