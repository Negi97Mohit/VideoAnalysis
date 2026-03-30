"""Analysis tool — upload video to Gemini File API for multimodal analysis."""

import json
import os
import time
from pathlib import Path

import google.generativeai as genai

# Analysis rubric prompt loaded from file if available, otherwise inline
_PROMPTS_DIR = Path(__file__).parent.parent / "prompts"


def _load_prompt(filename: str, fallback: str) -> str:
    """Load a prompt from the prompts directory, falling back to inline text."""
    prompt_file = _PROMPTS_DIR / filename
    if prompt_file.exists():
        return prompt_file.read_text(encoding="utf-8")
    return fallback


ANALYSIS_PROMPT_FALLBACK = """Analyze this social media video and return a structured JSON response with the following sections:

1. **transcript**: Full transcription of all spoken words in the video audio.

2. **virality_assessment**:
   - hook_strength: Rate and describe the first 3 seconds — what grabs attention?
   - shareability_triggers: List specific elements that make viewers want to share
   - trend_alignment: What current trends or formats does this video tap into?
   - emotional_resonance: What emotions does the video evoke and how?
   - pattern_interrupts: What unexpected elements break the viewer's scroll?

3. **narrative_structure**:
   - story_arc_type: What narrative pattern is used (e.g., problem-solution, transformation, day-in-life)?
   - pacing_rhythm: How does the pacing flow — fast cuts, slow build, etc.?
   - emotional_beats: List the emotional shifts throughout the video
   - tension_release_patterns: Where does tension build and resolve?
   - cta_placement: Where and how is the call-to-action delivered?

4. **visual_style**:
   - editing_rhythm: Estimated cuts per second and editing pace
   - color_grading: Describe the color palette and grading approach
   - text_overlays: Describe any on-screen text, its style and timing
   - transitions: List transition types used
   - framing: Describe camera angles, composition, and framing choices

5. **hooks_and_winning_formula**:
   - primary_hook: The exact opening hook (first 3 seconds)
   - supporting_hooks: Additional retention hooks throughout the video
   - winning_formula: A reusable pattern template describing WHY this video works
   - key_success_factors: List the top 3-5 factors driving this video's success

Return valid JSON only. No markdown fencing."""


def analyze_video(file_path: str, context_brief: str = "") -> dict:
    """Uploads a video to Gemini and performs multimodal analysis.

    Args:
        file_path: Local path to the video file.
        context_brief: Optional context (brand rules, audience, metrics, goals, etc.).

    Returns:
        dict with transcript, virality_assessment, narrative_structure,
        visual_style, hooks_and_winning_formula.
    """
    api_key = os.environ.get("GOOGLE_API_KEY", "")
    if not api_key:
        return {"status": "error", "message": "GOOGLE_API_KEY environment variable is not set."}

    genai.configure(api_key=api_key)

    path = Path(file_path)
    if not path.exists():
        return {"status": "error", "message": f"Video file not found: {file_path}"}

    # Determine mime type
    ext = path.suffix.lower()
    mime_types = {
        ".mp4": "video/mp4",
        ".mov": "video/quicktime",
        ".webm": "video/webm",
        ".mkv": "video/x-matroska",
    }
    mime_type = mime_types.get(ext, "video/mp4")

    # Upload video to Gemini File API
    try:
        video_file = genai.upload_file(path=str(path), mime_type=mime_type)
    except Exception as e:
        return {"status": "error", "message": f"Failed to upload video to Gemini: {str(e)}"}

    # Poll until processing completes
    try:
        while video_file.state.name == "PROCESSING":
            time.sleep(2)
            video_file = genai.get_file(video_file.name)

        if video_file.state.name == "FAILED":
            return {"status": "error", "message": "Gemini video processing failed."}
    except Exception as e:
        return {"status": "error", "message": f"Error polling video status: {str(e)}"}

    # Build prompt
    analysis_prompt = _load_prompt("analysis_rubric.md", ANALYSIS_PROMPT_FALLBACK)

    if context_brief:
        analysis_prompt += f"\n\n**Additional Context from Strategist:**\n{context_brief}\n\nIncorporate this context into your analysis — especially when assessing virality and identifying what the winning formula means for this specific brand/audience."

    # Call Gemini multimodal model
    try:
        model = genai.GenerativeModel("gemini-2.5-pro")
        response = model.generate_content(
            [video_file, analysis_prompt],
            generation_config=genai.GenerationConfig(
                temperature=0.3,
                response_mime_type="application/json",
            ),
        )
    except Exception as e:
        return {"status": "error", "message": f"Gemini API call failed: {str(e)}"}

    # Clean up uploaded file
    try:
        genai.delete_file(video_file.name)
    except Exception:
        pass  # Non-critical cleanup failure

    # Parse response
    try:
        parsed = json.loads(response.text)
        if isinstance(parsed, list) and len(parsed) > 0:
            parsed = parsed[0]
        if isinstance(parsed, dict):
            parsed["status"] = "success"
            return parsed
        return {"status": "success", "raw_analysis": str(parsed)}
    except json.JSONDecodeError:
        return {
            "status": "success",
            "raw_analysis": response.text,
            "message": "Analysis returned but could not be parsed as JSON. Raw text included.",
        }
