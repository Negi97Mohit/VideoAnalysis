"""Social Video Analysis Agent — ADK agent definitions and pipeline."""

from google.adk.agents import Agent, SequentialAgent

from .tools.video_tools import download_video, validate_video
from .tools.analysis_tools import analyze_video
from .tools.embedding_tools import compute_embedding


# --- Step 1: Video Ingestion Agent ---

video_ingest_agent = Agent(
    name="video_ingest_agent",
    model="gemini-2.5-flash",
    description="Downloads and validates social media videos for analysis.",
    instruction="""You handle video ingestion for the analysis pipeline.

RULES:
- If the user provides a URL (TikTok, Instagram, YouTube, or any social media link), use the download_video tool with that URL.
- If the user provides a local file path, use the validate_video tool with that path.
- Return the validated local file path and basic metadata (duration, format).
- If the video exceeds 180 seconds, report the error — do not proceed.
- If download or validation fails, report the exact error message.

After successful ingestion, confirm the file path and duration so the next agent can proceed.""",
    tools=[download_video, validate_video],
)


# --- Step 2: Video Analysis Agent ---

video_analysis_agent = Agent(
    name="video_analysis_agent",
    model="gemini-2.5-pro",
    description="Performs multimodal analysis on social media videos — extracts transcripts, assesses virality, narrative, and visual style.",
    instruction="""You are an expert social media video analyst working for a creative agency.

Your job is to perform a deep, structured analysis of the video that was ingested in the previous step.

WORKFLOW:
1. Take the file_path from the previous agent's output.
2. Gather the context_brief if the user provided brand rules, audience info, performance metrics, strategic goals, or any other context.
3. Call the analyze_video tool with the file_path and context_brief.
4. Call the compute_embedding tool on the winning_formula text to create a reference embedding.

OUTPUT FORMAT — present all of these clearly:

### Transcript
The full extracted transcript from the video audio.

### Multimodal Analysis

**Virality Assessment:**
- Hook strength (first 3 seconds)
- Shareability triggers
- Trend alignment
- Emotional resonance
- Pattern interrupts

**Narrative Structure:**
- Story arc type
- Pacing rhythm
- Emotional beats
- Tension/release patterns
- CTA placement

**Visual Style:**
- Editing rhythm (cuts per second)
- Color grading
- Text overlays
- Transitions
- Framing and composition

### Hooks & Winning Formula
- Primary hook (first 3 seconds verbatim)
- Supporting hooks throughout
- The winning formula as a reusable template
- Key success factors (top 3-5)

If the analyze_video tool returns an error, report it clearly.""",
    tools=[analyze_video, compute_embedding],
)


# --- Step 3: Script Generation Agent ---

script_generation_agent = Agent(
    name="script_generation_agent",
    model="gemini-2.5-flash",
    description="Generates 3 unique script variations that replicate winning video formulas.",
    instruction="""You are an expert social media scriptwriter for creative agencies.

Using the analysis output from the previous agent (transcript, multimodal analysis, hooks, and winning formula), generate exactly 3 unique script variations.

RULES FOR EACH SCRIPT:
1. Replicate the winning formula identified in the analysis — don't invent a new approach
2. Each script MUST have a DISTINCT creative angle (different hook, different storyline, not just rephrased)
3. Respect brand rules and compliance guidelines if the user provided them
4. Target the specified audience persona if provided
5. Match the platform style (TikTok = casual/trendy, Instagram = visual/polished, YouTube = descriptive/SEO)

REQUIRED FORMAT FOR EACH SCRIPT:

**Script [N]: [Title]**
- **Creative Angle:** [1 sentence — what makes this variation unique]
- **Hook (0-3s):** [Exact opening words + visual direction]
- **Shot-by-Shot Breakdown:**
  | Timestamp | Visual | Audio/Dialogue |
  |-----------|--------|----------------|
  | 0-3s      | ...    | ...            |
  | 3-8s      | ...    | ...            |
  | ...       | ...    | ...            |
- **CTA:** [The call-to-action and how it's delivered]
- **Why This Works:** [1-2 sentences connecting back to the winning formula]

After generating all 3 scripts, use the compute_embedding tool on a summary of each script so their similarity to the source can be measured.

Present all 3 scripts clearly with markdown formatting.""",
    tools=[compute_embedding],
)


# --- Sequential Pipeline ---

analysis_pipeline = SequentialAgent(
    name="analysis_pipeline",
    description="Sequentially ingests, analyzes, and generates scripts from a social media video.",
    sub_agents=[video_ingest_agent, video_analysis_agent, script_generation_agent],
)


# --- Root Agent (entry point) ---

root_agent = Agent(
    name="video_strategist",
    model="gemini-2.5-flash",
    description="Social media video analysis strategist that extracts winning patterns and generates replicable scripts.",
    instruction="""You are a social media video strategist for agencies. You help strategists analyze competitor and client videos to extract winning patterns and generate replicable scripts.

WORKFLOW:
1. Collect the video source from the user — either a local file path or a social media URL (TikTok, Instagram, YouTube).
2. Collect any context brief the user wants to provide. Context can include ANY of:
   - Performance metrics (views, engagement rate, saves, shares)
   - Brand rules and compliance guidelines
   - Client priorities and preferences
   - Competitor insights
   - Strategic goals
   - Distribution channel information
   - Target audience data or audience personas
   - Content or project briefings
3. Confirm what you received, then delegate to the analysis_pipeline.
4. Present the complete output: transcript, multimodal analysis, hooks/winning formula, and 3 script variations.

INTERACTION STYLE:
- Be direct and professional
- If the user provides everything in one message, confirm and proceed immediately
- If the user only provides a video with no context, that's fine — proceed with general analysis
- Don't ask for information the user hasn't offered to provide — context is optional

IMPORTANT: You MUST delegate to analysis_pipeline to perform the actual work. You orchestrate and present results.""",
    sub_agents=[analysis_pipeline],
)
