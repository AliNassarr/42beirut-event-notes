from __future__ import annotations

import argparse
from datetime import datetime, timedelta
from pathlib import Path


def cleanup(outputs_dir: Path, keep_hours: int) -> int:
    cutoff = datetime.now() - timedelta(hours=keep_hours)
    removed = 0

    for event_dir in outputs_dir.glob("*"):
        if not event_dir.is_dir():
            continue
        mtime = datetime.fromtimestamp(event_dir.stat().st_mtime)
        if mtime < cutoff:
            for p in sorted(event_dir.rglob("*"), reverse=True):
                try:
                    if p.is_file():
                        p.unlink()
                    else:
                        p.rmdir()
                except OSError:
                    pass
            try:
                event_dir.rmdir()
            except OSError:
                pass
            removed += 1

    return removed


def main() -> None:
    ap = argparse.ArgumentParser(description="Delete old outputs folders")
    ap.add_argument("--outputs", default="outputs", help="Outputs directory")
    ap.add_argument("--keep-hours", type=int, default=24, help="Keep outputs newer than N hours")
    args = ap.parse_args()

    n = cleanup(Path(args.outputs), args.keep_hours)
    print(f"Removed {n} event folders older than {args.keep_hours}h")


if __name__ == "__main__":
    main()
