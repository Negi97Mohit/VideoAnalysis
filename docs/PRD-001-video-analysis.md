---
# === TRACEABILITY METADATA ===
id: PRD-001
title: "Social Video Analysis Agent"
status: draft
date: 2026-03-30
author: Joobin
sprint: S-01
priority: high
children:
  - SPEC-001
adrs: []
---

# PRD-001: Social Video Analysis Agent

## Problem statement

Agency strategists cannot systematically extract winning patterns from competitor and client social media videos because manual analysis is subjective, slow, and produces no reusable scripts — limiting their ability to replicate viral success.

---

## User stories (EARS format)

**US-001:**
WHEN a strategist provides a social media video file (TikTok, Instagram Reels, or YouTube Shorts), the system SHALL return an extracted transcript, a structured multimodal analysis, identified hooks and winning formula, and 3 script variations that replicate the detected patterns.

**US-002:**
WHEN a strategist provides a video along with a context brief (brand rules, audience persona, strategic goals), the system SHALL incorporate that context into the analysis and script generation outputs.

**US-003:**
IF the provided video cannot be processed (corrupt file, unsupported format, exceeds duration limit), THEN the system SHALL return a clear error message specifying the issue.

**US-004:**
WHEN a strategist provides a social media URL instead of a file, the system SHALL download the video via yt-dlp and proceed with analysis.

---

## Success metrics

| Metric | Baseline | Target | Measurement method |
|---|---|---|---|
| End-to-end processing time (30s video) | N/A | < 90 seconds | Wall clock, CLI run |
| Transcript extraction accuracy | N/A | Usable for script writing (human review) | Manual spot-check on 10 videos |
| Script variation distinctness | N/A | 3 outputs are structurally different | Human review |

**AI-native quality metrics:**

| AI Quality Metric | Threshold | N Runs | Evaluation method |
|---|---|---|---|
| Analysis completeness (covers virality, narrative, visual) | ≥ 0.85 | 10 | LLM-judge rubric |
| Script relevance to source video | ≥ 0.80 | 10 | LLM-judge rubric |
| Latency P95 | < 120s | 10 | Wall clock |

---

## Non-functional requirements

- **Performance:** Full pipeline completes in < 120 seconds P95 for a 60-second video
- **Security:** API keys loaded from environment variables only, never hardcoded; no user data persisted beyond the session
- **Cost:** Estimated Gemini API cost ≤ $0.10 per video analysis run
- **Compatibility:** Python 3.10+, runs on macOS and Windows

---

## Out of scope

The following are explicitly NOT part of this prototype:

- Frontend / web UI (use `adk web` dev UI or CLI only)
- User authentication or multi-tenancy
- Database or persistent storage (outputs are returned in-session or saved to local files)
- Batch processing of multiple videos in one run
- Video editing or caption overlay
- Airtable or any third-party export integration
- Performance metrics ingestion from platform APIs (metrics are provided as text context by the user)
- Embedding-based retrieval across historical analyses (Multimodal Embedding 2 is used for within-session similarity only)

---

## Constraints and assumptions

**Constraints:**
- Must use Google ADK (Agent Development Kit) as the agent framework
- Must use a Gemini multimodal model for video analysis (API key provided post-build)
- Must use Google Multimodal Embedding 2 for any embedding operations
- No new external API dependencies beyond Google Gemini and yt-dlp
- CLI / `adk web` interface only — no custom frontend

**Assumptions:**
- Input videos are short-form social content (≤ 180 seconds)
- Users can install Python 3.10+, yt-dlp, and ffmpeg locally
- Gemini models support direct video file upload for multimodal analysis
- User provides context briefs as free-text input (not structured forms)

---

## Dependencies

| Dependency | Type | Status |
|---|---|---|
| Google ADK (`google-adk`) | External | Available |
| Gemini multimodal model (2.5 Pro / 2.0 Flash) | External | Available (key needed) |
| Google Multimodal Embedding 2 | External | Available (key needed) |
| yt-dlp | External | Available (system install) |
| ffmpeg | External | Available (system install) |

---

## Feature scope — two core features

### Feature 1: Video Analysis Pipeline

**Inputs accepted (any combination):**
- Downloaded video file (mp4, mov, webm) or social media URL
- Context brief containing any of:
  - Performance metrics (e.g., "2.1M views, 15% engagement rate")
  - Brand rules and compliance guidelines
  - Client priorities and preferences
  - Competitor insights
  - Strategic goals
  - Distribution channel information
  - Target audience data / audience personas
  - Content or project briefing

**Outputs produced:**
1. **Extracted video transcript** — spoken words transcribed from audio
2. **Multimodal analysis** — structured assessment covering:
   - Virality indicators (hook strength, shareability triggers, trend alignment)
   - Narrative structure (story arc, pacing, emotional beats, CTA placement)
   - Visual style (editing rhythm, color grading, text overlays, transitions, framing)
3. **Hooks and winning formula** — the specific elements that drive the video's success, distilled into a reusable pattern

### Feature 2: Script Generation

**Inputs:** Analysis output from Feature 1 + context brief

**Outputs produced:**
1. **3 unique script variations** that replicate the winning formula detected in the source video, each with:
   - A distinct creative angle
   - Shot-by-shot structure
   - Suggested hooks and CTAs
   - Adherence to brand rules (if provided)

---

## Open questions

- [ ] Which specific Gemini model ID to use for multimodal video (e.g., `gemini-2.5-pro` vs `gemini-2.5-flash`) — Owner: Joobin, Due: post-API-key
- [ ] Maximum supported video upload size for Gemini File API — Owner: Dev, Due: S-01

---

## Approval checklist

Before setting `status: approved`:
- [x] Problem statement is one sentence with no solution hints
- [x] All user stories use EARS format
- [x] Success metrics are quantified
- [x] Out-of-scope items are listed
- [x] No implementation details appear in this document
- [ ] All open questions are resolved

---

*Template version 1.0 — BHIL AI-First Development Toolkit — [barryhurd.com](https://barryhurd.com)*
