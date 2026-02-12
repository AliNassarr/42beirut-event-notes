from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from faster_whisper import WhisperModel

from .config import AppConfig


@dataclass
class Segment:
    start: float
    end: float
    text: str


@dataclass
class TranscriptResult:
    transcript_text: str
    segments: list[Segment]


def _pick_device(device: str) -> str:
    if device == "auto":
        # faster-whisper will pick GPU if available when device="cuda".
        # For auto, try cuda first; it will fail fast if not available.
        return "cuda"
    return device


def transcribe(
    *,
    input_path: Path,
    output_dir: Path,
    config: AppConfig,
) -> TranscriptResult:
    """Transcribe input audio/video file into timestamped segments and plain transcript."""

    output_dir.mkdir(parents=True, exist_ok=True)

    device = _pick_device(config.device)
    model = WhisperModel(config.model, device=device, compute_type=config.compute_type)

    segments_iter, info = model.transcribe(
        str(input_path),
        language=config.language,
        vad_filter=True,
        vad_parameters={"min_silence_duration_ms": 400},
        beam_size=5,
        best_of=5,
    )

    segments: list[Segment] = []
    lines: list[str] = []
    for s in segments_iter:
        text = (s.text or "").strip()
        if not text:
            continue
        segments.append(Segment(start=float(s.start), end=float(s.end), text=text))
        lines.append(text)

    transcript_text = "\n".join(lines).strip() + "\n"

    # Persist outputs
    (output_dir / "transcript.txt").write_text(transcript_text, encoding="utf-8")

    json_segments: list[dict[str, Any]] = [
        {"start": seg.start, "end": seg.end, "text": seg.text} for seg in segments
    ]
    (output_dir / "segments.json").write_text(
        json.dumps(
            {
                "model": config.model,
                "device": device,
                "language": info.language,
                "duration": info.duration,
                "segments": json_segments,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    return TranscriptResult(transcript_text=transcript_text, segments=segments)
