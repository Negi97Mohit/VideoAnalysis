# Social Video Analysis Agent

A prototype CLI agent that analyzes short-form social media videos and generates replicable winning scripts. Built on Google ADK.

## What it does

1. **Video Analysis** — Extracts transcripts, assesses virality/narrative/visual style, identifies hooks and winning formula
2. **Script Generation** — Produces 3 unique script variations that replicate the detected winning patterns

## Prerequisites

- Python 3.10+
- [yt-dlp](https://github.com/yt-dlp/yt-dlp) (for URL downloads)
- [ffmpeg](https://ffmpeg.org/) (for video validation)
- Google Gemini API key ([get one here](https://aistudio.google.com/apikey))

## Quick Start

```bash
# 1. Setup
python -m venv .venv
.venv\Scripts\Activate.ps1    # Windows
# source .venv/bin/activate   # macOS/Linux
pip install -r requirements.txt

# 2. Add your API key
# Edit video_analysis_agent/.env and set GOOGLE_API_KEY

# 3. Run
adk web
# Open http://localhost:8000, select "video_strategist"
```

## Usage

Provide a video file path or social media URL, plus an optional context brief:

```
> Analyze this video: ./tmp_videos/competitor_reel.mp4
> Brand: Fitness brand targeting 18-25 gym-goers
> Goal: Increase saves and shares
> Competitor context: Top performer had 2.1M views with 15% engagement
```

The agent returns:
- Extracted transcript
- Multimodal analysis (virality, narrative, visual style)
- Hooks and winning formula
- 3 unique script variations

## Docs

- [PRD-001](docs/PRD-001-video-analysis.md) — What we're building and why
- [SPEC-001](docs/SPEC-001-video-analysis.md) — How it's built (architecture, agents, tools, acceptance criteria)
