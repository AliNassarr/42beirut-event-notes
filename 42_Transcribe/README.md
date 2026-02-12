# 42_Transcribe — Offline Event Notes Generator

Offline-first pipeline to **transcribe** campus talks/events and produce an **English bullet summary** with **timestamp citations**.

## Why
- Many students can’t attend events.
- Notes should be shareable (Slack/WhatsApp) while keeping audio/transcripts **local**.

## Features (MVP)
- Local transcription using **faster-whisper** (OpenAI Whisper model running locally).
- Output:
  - `outputs/<event_id>/transcript.txt`
  - `outputs/<event_id>/segments.json` (timestamped segments)
  - `outputs/<event_id>/summary.md` (English bullets with timestamp references)
- **Human approval step**: generated `summary.md` is meant to be reviewed/edited before publishing.
- **Retention**: optional cleanup to remove raw audio and intermediate files after a period.

## Local-only / privacy
This project is designed to run offline after model download.

## Quick start (Python venv)
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Transcribe + summarize
python -m event_notes.cli run --input ./recordings/talk.wav --title "My Talk" --event-date 2026-02-12

# Open the summary for review (optional)
python -m event_notes.cli review --event-id <event_id>
```

## Docker (optional)
If Docker is available on the target machine, use `Dockerfile` + `docker compose` to make handoff easier.

## Slack integration
Planned via a `Publisher` interface. Once your campus bot (Marvin) integration method is known (webhook/token/slash command), we’ll implement `SlackPublisher`.

## Project layout
- `event_notes/` — Python package
- `scripts/` — helper scripts
- `outputs/` — generated artifacts (gitignored)

## Notes
- For best recognition quality with Arabic/English/French mixed speech, use model `large-v3`.
