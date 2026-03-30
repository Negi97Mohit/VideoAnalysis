---
# === TRACEABILITY METADATA ===
id: SPEC-001
title: "Social Video Analysis Agent"
status: draft
date: 2026-03-30
parent: PRD-001
sprint: S-01
adrs: []
tasks: []
---

# SPEC-001: Social Video Analysis Agent — Technical Specification

## Specification summary

This specification describes the implementation of the two-feature video analysis prototype (PRD-001) using Google ADK's SequentialAgent pipeline pattern. The implementation introduces a multi-agent pipeline where a video ingestion tool feeds into an analysis agent, then a script generation agent — orchestrated by a root agent that handles user interaction and context assembly.

---

## Architecture overview

```
User (CLI / adk web)
        │
        ▼
┌─────────────────────────────┐
│  root_agent (LlmAgent)      │  ← Orchestrates flow, assembles context
│  model: gemini-2.5-flash    │
└──────────┬──────────────────┘
           │ delegates to
           ▼
┌─────────────────────────────────────────────────────────────┐
│  analysis_pipeline (SequentialAgent)                         │
│                                                              │
│  Step 1: video_ingest_agent ─► download/validate video       │
│  Step 2: video_analysis_agent ─► multimodal analysis         │
│  Step 3: script_generation_agent ─► 3 script variations      │
└─────────────────────────────────────────────────────────────┘
           │
           ▼
     Structured output (JSON + markdown)
```

**New components introduced:**
- `root_agent` — LlmAgent that receives user input, manages context brief, and delegates to the sequential pipeline
- `video_ingest_agent` — LlmAgent with tools for downloading (yt-dlp) and validating video files
- `video_analysis_agent` — LlmAgent that performs multimodal analysis using Gemini 2.5 Pro via video upload
- `script_generation_agent` — LlmAgent that generates 3 script variations from analysis results

**Existing components modified:**
- None (greenfield prototype)

---

## Agent definitions

### root_agent

**Role:** Entry point. Receives the user's video (file path or URL) and optional context brief. Routes to the analysis pipeline and returns final output.

```python
root_agent = Agent(
    name="video_strategist",
    model="gemini-2.5-flash",
    description="Social media video analysis strategist that extracts winning patterns and generates replicable scripts.",
    instruction="""You are a social media video strategist for agencies.

Your job:
1. Collect the video (file path or URL) and any context brief from the user.
2. Delegate to the analysis_pipeline to process the video.
3. Present the final output: transcript, multimodal analysis, hooks/winning formula, and 3 script variations.

Context brief may include any of: performance metrics, brand rules, audience personas, competitor insights, strategic goals, distribution channel info, content briefings, client priorities.

Always confirm what you received before starting analysis.""",
    sub_agents=[analysis_pipeline],
)
```

### video_ingest_agent

**Role:** Handles video file validation or URL download. Outputs a local file path to a valid video.

```python
video_ingest_agent = Agent(
    name="video_ingest_agent",
    model="gemini-2.5-flash",
    description="Downloads and validates social media videos for analysis.",
    instruction="""You handle video ingestion.

If given a URL (TikTok, Instagram, YouTube), use the download_video tool.
If given a file path, use the validate_video tool.

Return the validated local file path and basic metadata (duration, format).
Reject videos over 180 seconds.""",
    tools=[download_video, validate_video],
)
```

### video_analysis_agent

**Role:** Core multimodal analysis. Uploads video to Gemini, extracts transcript, assesses virality/narrative/visual style, identifies hooks and winning formula.

```python
video_analysis_agent = Agent(
    name="video_analysis_agent",
    model="gemini-2.5-pro",  # Multimodal model for video understanding
    description="Performs multimodal analysis on social media videos.",
    instruction="""You are an expert social media video analyst.

Given a video file and optional context brief, perform:

1. TRANSCRIPT EXTRACTION: Transcribe all spoken words from the video audio.

2. MULTIMODAL ANALYSIS with three dimensions:
   a) Virality Assessment: hook strength (first 3 seconds), shareability triggers,
      trend alignment, emotional resonance, pattern interrupts.
   b) Narrative Structure: story arc type, pacing rhythm, emotional beats,
      tension/release patterns, CTA placement and effectiveness.
   c) Visual Style: editing rhythm (cuts per second), color grading approach,
      text overlay usage, transition types, framing and composition, b-roll usage.

3. HOOKS & WINNING FORMULA: Distill the specific combination of elements that
   make this video work. Output as a reusable pattern template.

If performance metrics or context brief are provided, incorporate them into
your virality assessment (e.g., what the metrics confirm about the formula).

Use the analyze_video tool to upload and process the video.
Use the compute_embedding tool to generate an embedding of the analysis for similarity reference.

Return structured JSON output.""",
    tools=[analyze_video, compute_embedding],
)
```

### script_generation_agent

**Role:** Takes analysis output and produces 3 distinct script variations.

```python
script_generation_agent = Agent(
    name="script_generation_agent",
    model="gemini-2.5-flash",  # Fast model sufficient for text generation
    description="Generates script variations that replicate winning video formulas.",
    instruction="""You are an expert social media scriptwriter for agencies.

Given the video analysis (transcript, multimodal analysis, hooks, winning formula)
and any context brief (brand rules, audience, goals), generate exactly 3 unique
script variations.

Each script MUST:
1. Replicate the winning formula identified in the analysis
2. Have a DISTINCT creative angle (don't just rephrase the same idea)
3. Include: hook (first 3 seconds), shot-by-shot structure, dialogue/voiceover,
   visual directions, CTA
4. Respect brand rules and compliance guidelines if provided
5. Target the specified audience persona if provided

Output format for each script:
- Title / Creative Angle
- Hook (first 3 seconds — exact words + visual direction)
- Shot-by-shot breakdown (timestamp, visual, audio/dialogue)
- CTA
- Why this variation works (1-2 sentences connecting back to the winning formula)

Use the compute_embedding tool on each script to enable similarity comparison with the source.""",
    tools=[compute_embedding],
)
```

### analysis_pipeline (SequentialAgent)

**Role:** Orchestrates the three agents in order.

```python
from google.adk.agents import SequentialAgent

analysis_pipeline = SequentialAgent(
    name="analysis_pipeline",
    description="Sequentially ingests, analyzes, and generates scripts from a social media video.",
    sub_agents=[video_ingest_agent, video_analysis_agent, script_generation_agent],
)
```

---

## Tool definitions

### download_video

**Responsibility:** Download a video from a social media URL using yt-dlp.

```python
def download_video(url: str) -> dict:
    """Downloads a video from a TikTok, Instagram, or YouTube URL using yt-dlp.

    Args:
        url: The social media video URL to download.

    Returns:
        dict with status, file_path, duration_seconds, format, and title.
    """
```

**Implementation notes:**
- Shells out to `yt-dlp` via `subprocess.run` (sync — ADK tools are sync functions)
- Downloads to a `./tmp_videos/` directory
- Validates duration ≤ 180 seconds before returning
- Returns `{"status": "error", "message": "..."}` on failure

### validate_video

**Responsibility:** Validate a local video file exists, is a supported format, and is within duration limits.

```python
def validate_video(file_path: str) -> dict:
    """Validates a local video file for analysis.

    Args:
        file_path: Absolute or relative path to the video file.

    Returns:
        dict with status, file_path, duration_seconds, and format.
    """
```

**Implementation notes:**
- Uses `ffprobe` (from ffmpeg) to extract duration and format
- Supported formats: mp4, mov, webm, mkv
- Rejects files > 180 seconds

### analyze_video

**Responsibility:** Upload video to Gemini File API and perform multimodal analysis.

```python
def analyze_video(file_path: str, context_brief: str = "") -> dict:
    """Uploads a video to Gemini and performs multimodal analysis.

    Args:
        file_path: Local path to the video file.
        context_brief: Optional context (brand rules, audience, metrics, etc.).

    Returns:
        dict with transcript, virality_assessment, narrative_structure, visual_style, hooks, winning_formula.
    """
```

**Implementation notes:**
- Uses `google.generativeai` library to upload file and call Gemini 2.5 Pro
- Structured JSON output via `response_mime_type: "application/json"`
- Prompt includes the analysis framework (virality, narrative, visual) as a rubric
- Context brief is appended to the prompt if provided
- API key from environment variable `GOOGLE_API_KEY`

### compute_embedding

**Responsibility:** Generate a multimodal embedding using Google Multimodal Embedding 2.

```python
def compute_embedding(text: str, task_type: str = "SEMANTIC_SIMILARITY") -> dict:
    """Generates a multimodal embedding using Google Multimodal Embedding 2.

    Args:
        text: The text content to embed.
        task_type: The embedding task type (SEMANTIC_SIMILARITY, RETRIEVAL_DOCUMENT, etc.).

    Returns:
        dict with status and embedding vector (list of floats).
    """
```

**Implementation notes:**
- Uses `google.generativeai.embed_content` with model `models/multimodal-embedding-002`
- Returns the embedding vector for downstream similarity comparison
- Used by analysis agent (embed the winning formula) and script agent (embed each script for similarity check against source)

---

## API contracts

This prototype has no REST API. Interaction is via ADK interfaces:

### CLI (`adk run`)

```
$ adk run video_analysis_agent

> Analyze this video: ./videos/competitor_reel.mp4
> Context: Brand is fitness-focused, audience is 18-25 gym-goers, goal is to increase saves.
```

### Dev UI (`adk web`)

Standard ADK web interface on `http://localhost:8000`. User selects `video_strategist` agent, provides video path/URL and context in chat.

### Output schema

The final output returned by the pipeline:

```json
{
  "transcript": "string — full spoken transcript",
  "multimodal_analysis": {
    "virality_assessment": {
      "hook_strength": "string — rating and description",
      "shareability_triggers": ["string"],
      "trend_alignment": "string",
      "emotional_resonance": "string",
      "pattern_interrupts": ["string"]
    },
    "narrative_structure": {
      "story_arc_type": "string",
      "pacing_rhythm": "string",
      "emotional_beats": ["string"],
      "tension_release_patterns": "string",
      "cta_placement": "string"
    },
    "visual_style": {
      "editing_rhythm": "string — cuts per second estimate",
      "color_grading": "string",
      "text_overlays": "string",
      "transitions": ["string"],
      "framing": "string"
    }
  },
  "hooks_and_winning_formula": {
    "primary_hook": "string — the first 3 seconds",
    "supporting_hooks": ["string"],
    "winning_formula": "string — reusable pattern template",
    "key_success_factors": ["string"]
  },
  "script_variations": [
    {
      "title": "string",
      "creative_angle": "string",
      "hook": {
        "duration": "string — e.g. 0-3s",
        "dialogue": "string",
        "visual_direction": "string"
      },
      "shots": [
        {
          "timestamp": "string",
          "visual": "string",
          "audio": "string"
        }
      ],
      "cta": "string",
      "rationale": "string — why this variation works"
    }
  ],
  "embeddings": {
    "winning_formula": [0.0],
    "script_1": [0.0],
    "script_2": [0.0],
    "script_3": [0.0]
  }
}
```

---

## Data models

No database for this prototype. All data is in-memory during the ADK session.

### Session state (ADK state)

| Field | Type | Description |
|---|---|---|
| `video_path` | string | Local path to validated video file |
| `video_metadata` | dict | Duration, format, source URL |
| `context_brief` | string | User-provided context (brand, audience, goals) |
| `transcript` | string | Extracted transcript |
| `analysis` | dict | Full multimodal analysis result |
| `hooks_and_formula` | dict | Identified hooks and winning formula |
| `scripts` | list[dict] | 3 generated script variations |

### Embedding storage (in-memory)

| Field | Type | Dimensions | Index |
|---|---|---|---|
| `winning_formula_embedding` | list[float] | 768 | N/A (in-memory) |
| `script_embeddings` | list[list[float]] | 768 each | N/A (in-memory) |

---

## Component design

### Project structure (ADK convention)

```
video-analysis-agent/
├── video_analysis_agent/          # ADK agent package
│   ├── __init__.py                # from . import agent
│   ├── agent.py                   # Agent definitions + pipeline
│   ├── tools/
│   │   ├── __init__.py
│   │   ├── video_tools.py         # download_video, validate_video
│   │   ├── analysis_tools.py      # analyze_video
│   │   └── embedding_tools.py     # compute_embedding
│   ├── prompts/
│   │   ├── analysis_rubric.md     # Multimodal analysis framework prompt
│   │   └── script_framework.md    # Script generation framework prompt
│   └── .env                       # GOOGLE_API_KEY (user-provided)
├── docs/
│   ├── PRD-001-video-analysis.md
│   └── SPEC-001-video-analysis.md
├── tmp_videos/                    # Downloaded videos (gitignored)
├── output/                        # Saved analysis outputs (gitignored)
├── requirements.txt
├── CLAUDE.md
├── .gitignore
└── README.md
```

### video_tools.py

**Responsibility:** Video ingestion — download from URL or validate local file.

**Implementation notes:**
- `download_video` uses `subprocess.run(["yt-dlp", ...])` — sync, not async (ADK tools are sync)
- `validate_video` uses `subprocess.run(["ffprobe", ...])` to read duration/format
- Both return `dict` with `status` key ("success" or "error")
- Downloaded files are saved to `./tmp_videos/{hash}.mp4`

### analysis_tools.py

**Responsibility:** Upload video to Gemini File API, perform multimodal analysis, return structured results.

**Implementation notes:**
- Uses `google.generativeai` library directly (not ADK — ADK doesn't wrap file upload)
- Uploads file via `genai.upload_file()`, polls until `state != PROCESSING`
- Calls `model.generate_content([video_file, prompt])` with JSON response mode
- Cleans up uploaded file after analysis via `genai.delete_file()`
- API key read from `os.environ["GOOGLE_API_KEY"]`

### embedding_tools.py

**Responsibility:** Generate multimodal embeddings for similarity comparison.

**Implementation notes:**
- Uses `google.generativeai.embed_content(model="models/multimodal-embedding-002", content=text)`
- Returns `{"status": "success", "embedding": [...], "dimensions": 768}`
- Used to compare winning formula → generated scripts for relevance scoring

---

## Dependency boundaries

```
ALLOWED:
  video_analysis_agent/ → google-adk, google-generativeai, subprocess (yt-dlp, ffprobe)

FORBIDDEN:
  video_analysis_agent/ ✗ fastapi, sqlalchemy, httpx, aiofiles
  video_analysis_agent/ ✗ any database driver
  video_analysis_agent/ ✗ any frontend framework
```

---

## Acceptance criteria

### Functional
- [ ] **AC-001:** GIVEN a local mp4 file path, WHEN the agent processes it, THEN it returns a transcript, multimodal analysis, hooks/formula, and 3 scripts
- [ ] **AC-002:** GIVEN a TikTok/Instagram/YouTube URL, WHEN the agent processes it, THEN it downloads the video and produces the same outputs as AC-001
- [ ] **AC-003:** GIVEN a video and a context brief with brand rules, WHEN scripts are generated, THEN all 3 scripts adhere to the stated brand guidelines
- [ ] **AC-004:** GIVEN a video longer than 180 seconds, WHEN submitted, THEN the agent returns an error without attempting analysis
- [ ] **AC-005:** GIVEN no context brief, WHEN the agent analyzes a video, THEN it still produces all outputs using general best practices

### Performance
- [ ] **AC-006:** Full pipeline completes in < 120 seconds for a 60-second video (P95, measured over 5 runs)
- [ ] **AC-007:** Video download via yt-dlp completes in < 30 seconds for standard-quality social media videos

### AI-native quality
- [ ] **AC-008:** Multimodal analysis covers all three dimensions (virality, narrative, visual) with specific observations — not generic filler — in ≥ 8/10 test runs (LLM-judge)
- [ ] **AC-009:** 3 script variations are structurally distinct (different hooks, different angles) in ≥ 8/10 test runs (LLM-judge)
- [ ] **AC-010:** Cosine similarity between winning formula embedding and each script embedding is ≥ 0.65 (confirming scripts are relevant to the source)

### Safety and compliance
- [ ] **AC-011:** API keys are never logged, printed, or included in output
- [ ] **AC-012:** Downloaded videos are stored only in `tmp_videos/` and can be cleaned up

---

## Test requirements

**Manual testing (prototype scope):**
- Run against 5 diverse videos (different platforms, topics, styles)
- Verify transcript accuracy by spot-checking against video audio
- Verify analysis covers all three assessed dimensions
- Verify 3 scripts are distinct and relevant

**Evaluation suite (stretch goal):**
- `evals/analysis-quality.yaml` — 5 test cases with LLM-judge rubric
- Golden dataset: 5 videos with human-written reference analyses in `evals/golden/`
- Pass threshold: analysis completeness ≥ 0.85 across all test cases

---

## Implementation order

1. [ ] Project scaffolding — ADK structure, requirements.txt, .env template (TASK-001)
2. [ ] Video ingestion tools — download_video, validate_video (TASK-002)
3. [ ] Multimodal analysis tool — analyze_video with Gemini File API (TASK-003) [P]
4. [ ] Embedding tool — compute_embedding with Multimodal Embedding 2 (TASK-004) [P]
5. [ ] Agent definitions — all 4 agents + SequentialAgent pipeline (TASK-005)
6. [ ] Prompt engineering — analysis rubric and script framework prompts (TASK-006)
7. [ ] Integration test — end-to-end run with a real video (TASK-007)

---

## Open technical questions

- [ ] Gemini 2.5 Pro video upload size limit — need to test with actual API key
- [ ] Whether `multimodal-embedding-002` can embed video directly or only text/image — will fall back to text embedding of analysis if video embedding unsupported

---

*Template version 1.0 — BHIL AI-First Development Toolkit — [barryhurd.com](https://barryhurd.com)*
