# CLAUDE.md

This file provides guidance to Claude Code when working with this repository.

## Project Overview

Social Video Analysis Agent — a prototype CLI tool built on Google ADK that analyzes short-form social media videos and generates replicable scripts. Two core features: (1) multimodal video analysis, (2) script generation.

## Development Commands

```bash
# Setup
python -m venv .venv
.venv\Scripts\Activate.ps1          # Windows PowerShell
# source .venv/bin/activate          # macOS/Linux
pip install -r requirements.txt

# Run agent (CLI)
adk run video_analysis_agent

# Run agent (Dev UI)
adk web
# Open http://localhost:8000, select "video_strategist"
```

## Architecture

- **Framework:** Google ADK (Agent Development Kit)
- **Pipeline:** SequentialAgent → video_ingest → video_analysis → script_generation
- **Models:** Gemini 2.5 Pro (multimodal analysis), Gemini 2.5 Flash (orchestration + scripts)
- **Embeddings:** Google Multimodal Embedding 2 (`multimodal-embedding-002`)
- **Video download:** yt-dlp + ffmpeg (system dependencies)

## Project Structure

```
video_analysis_agent/       # ADK agent package
├── __init__.py
├── agent.py                # Agent definitions + pipeline
├── tools/
│   ├── video_tools.py      # download_video, validate_video
│   ├── analysis_tools.py   # analyze_video (Gemini File API)
│   └── embedding_tools.py  # compute_embedding
├── prompts/
│   ├── analysis_rubric.md  # Multimodal analysis framework
│   └── script_framework.md # Script generation framework
└── .env                    # GOOGLE_API_KEY (user provides)
```

## Key Patterns

- ADK tools are **sync functions** (not async) — use `subprocess.run` not `asyncio`
- Video upload uses `google.generativeai` library directly (Gemini File API)
- All agent state passes through ADK session state, no database
- Embeddings via `google.generativeai.embed_content` with `multimodal-embedding-002`

## Environment Variables

Required in `video_analysis_agent/.env`:
- `GOOGLE_API_KEY`: Google Gemini API key
- `GOOGLE_GENAI_USE_VERTEXAI`: Set to `FALSE` for AI Studio

## System Dependencies

```bash
# Required for video downloads
pip install yt-dlp
# or: brew install yt-dlp (macOS) / winget install yt-dlp (Windows)

# Required for video validation
# ffmpeg must be on PATH
# brew install ffmpeg (macOS) / winget install ffmpeg (Windows)
```

## Docs

- [PRD-001](docs/PRD-001-video-analysis.md) — Product requirements
- [SPEC-001](docs/SPEC-001-video-analysis.md) — Technical specification
