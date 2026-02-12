from __future__ import annotations

import os
import subprocess
from pathlib import Path

import typer
from rich.console import Console

from .config import DEFAULT_CONFIG, AppConfig
from .summarizer import render_summary_markdown, summarize_extractive
from .transcriber import transcribe
from .utils import ensure_dir, stable_event_id

app = typer.Typer(add_completion=False, help="Offline transcription + summary generator")
console = Console()


def _load_config() -> AppConfig:
    # For now we use defaults; can be expanded to read YAML.
    return DEFAULT_CONFIG


@app.command()
def run(
    input: Path = typer.Option(..., "--input", "-i", exists=True, readable=True, help="Audio/video file"),
    title: str = typer.Option("Event", "--title", help="Event title"),
    event_date: str = typer.Option("", "--event-date", help="YYYY-MM-DD"),
    model: str = typer.Option("", "--model", help="Whisper model name (default from config)"),
    language: str = typer.Option("", "--language", help="Language hint (ar/en/fr). Empty = auto"),
):
    """Transcribe then generate a safe (extractive) summary."""

    cfg = _load_config()
    if model:
        cfg = cfg.model_copy(update={"model": model})
    if language:
        cfg = cfg.model_copy(update={"language": language})

    eid = stable_event_id(title, event_date)
    out_dir = ensure_dir(cfg.outputs_dir / eid)

    console.print(f"[bold]Event ID:[/bold] {eid}")
    console.print(f"[bold]Input:[/bold] {input}")
    console.print(f"[bold]Output dir:[/bold] {out_dir}")

    # Transcribe
    console.print("\n[bold]1) Transcribing (local Whisper)...[/bold]")
    tr = transcribe(input_path=input, output_dir=out_dir, config=cfg)

    # Summarize
    console.print("\n[bold]2) Summarizing (extractive, no hallucinations)...[/bold]")
    bullets = summarize_extractive(segments=tr.segments, config=cfg)
    summary_md = render_summary_markdown(
        title=title,
        event_date=event_date or None,
        bullets=bullets,
    )
    summary_path = out_dir / "summary.md"
    summary_path.write_text(summary_md, encoding="utf-8")

    console.print(f"\n[green]Created[/green] {summary_path}")
    console.print("Next: review/edit the summary before sending to Slack/WhatsApp.")


@app.command()
def review(event_id: str = typer.Option(..., "--event-id", help="Event ID output folder")):
    """Open the generated summary in $EDITOR."""

    cfg = _load_config()
    summary_path = cfg.outputs_dir / event_id / "summary.md"
    if not summary_path.exists():
        raise typer.BadParameter(f"Summary not found: {summary_path}")

    editor = os.environ.get("EDITOR", "nano")
    console.print(f"Opening {summary_path} with {editor}...")
    subprocess.run([editor, str(summary_path)], check=False)


if __name__ == "__main__":
    app()
