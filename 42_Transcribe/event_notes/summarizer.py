from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from .config import AppConfig
from .utils import fmt_ts


@dataclass
class SummaryBullet:
    text: str
    start: float
    end: float


def _clean_segment_text(t: str) -> str:
    return " ".join(t.strip().split())


def summarize_extractive(*, segments: list, config: AppConfig) -> list[SummaryBullet]:
    """Extractive summary: selects representative transcript segments.

    This avoids LLM hallucinations by only selecting spoken sentences.
    """

    # Filter tiny segments
    filtered = [s for s in segments if len(_clean_segment_text(s.text)) >= config.min_segment_chars]
    if not filtered:
        filtered = segments

    texts = [_clean_segment_text(s.text) for s in filtered]
    if not texts:
        return []

    # TF-IDF scores; use average weight as importance proxy
    vec = TfidfVectorizer(
        lowercase=True,
        ngram_range=(1, 2),
        max_features=5000,
    )

    X = vec.fit_transform(texts)
    scores = np.asarray(X.mean(axis=1)).reshape(-1)

    # Choose top-k, keep chronological ordering
    k = min(config.max_summary_bullets, len(filtered))
    top_idx = np.argsort(scores)[-k:]
    top_idx_sorted = sorted(int(i) for i in top_idx)

    bullets: list[SummaryBullet] = []
    for i in top_idx_sorted:
        s = filtered[i]
        bullets.append(SummaryBullet(text=texts[i], start=float(s.start), end=float(s.end)))

    return bullets


def render_summary_markdown(
    *,
    title: str | None,
    event_date: str | None,
    bullets: list[SummaryBullet],
) -> str:
    lines: list[str] = []
    lines.append(f"# {title or 'Event notes'}")
    if event_date:
        lines.append(f"Date: {event_date}")
    lines.append("")
    lines.append("## Summary (auto-generated, please review)")
    lines.append("")

    if not bullets:
        lines.append("- (No content extracted. Check audio quality.)")
        lines.append("")
        return "\n".join(lines)

    for b in bullets:
        lines.append(f"- {b.text}  _(ref {fmt_ts(b.start)}–{fmt_ts(b.end)})_")

    lines.append("")
    lines.append("---")
    lines.append("Generated locally using faster-whisper + extractive summarization (no cloud).")
    return "\n".join(lines)
