from __future__ import annotations

import hashlib
from datetime import datetime
from pathlib import Path


def stable_event_id(title: str | None, event_date: str | None) -> str:
    """Create a stable-ish id used for output folders."""
    base = f"{(title or 'event').strip().lower()}|{(event_date or '').strip()}|{datetime.now().date().isoformat()}"
    h = hashlib.sha1(base.encode("utf-8")).hexdigest()[:10]
    slug = "".join(ch for ch in (title or "event") if ch.isalnum() or ch in ("-", "_", " ")).strip()
    slug = "-".join(slug.lower().split())[:24] or "event"
    return f"{datetime.now().strftime('%Y%m%d')}-{slug}-{h}"


def ensure_dir(p: Path) -> Path:
    p.mkdir(parents=True, exist_ok=True)
    return p


def fmt_ts(seconds: float) -> str:
    s = int(round(seconds))
    m, s = divmod(s, 60)
    h, m = divmod(m, 60)
    if h:
        return f"{h:02d}:{m:02d}:{s:02d}"
    return f"{m:02d}:{s:02d}"
