Analyze this social media video and return a structured JSON response with the following sections:

1. **transcript**: Full transcription of all spoken words in the video audio. If there is no speech, return an empty string and note "no spoken audio detected."

2. **virality_assessment**:
   - **hook_strength**: Rate the first 3 seconds on a scale of 1-10 and describe exactly what happens — what grabs attention? Is it a bold statement, visual shock, question, or pattern interrupt?
   - **shareability_triggers**: List the specific elements that would make a viewer share this (relatability, humor, controversy, aspiration, education, emotional impact)
   - **trend_alignment**: What current social media trends, formats, or audio trends does this video tap into? Be specific about the trend name or pattern.
   - **emotional_resonance**: Map the emotional journey — what does the viewer feel at the start, middle, and end? What emotions drive engagement?
   - **pattern_interrupts**: What unexpected elements break the viewer's scroll or keep them watching? (visual surprises, tonal shifts, reveals, etc.)

3. **narrative_structure**:
   - **story_arc_type**: Identify the narrative pattern (problem→solution, transformation/before-after, day-in-life, tutorial, rant, storytime, POV, listicle, reaction, hot-take)
   - **pacing_rhythm**: Describe the tempo — fast cuts, slow build, rhythmic editing, conversational flow? How does pacing serve retention?
   - **emotional_beats**: List each distinct emotional shift with approximate timestamps
   - **tension_release_patterns**: Where does tension or curiosity build? Where does it resolve? Is there a payoff?
   - **cta_placement**: Where is the call-to-action? Is it explicit or implicit? How does it relate to the content flow?

4. **visual_style**:
   - **editing_rhythm**: Estimate cuts per second. Is it fast/choppy, medium/conversational, or slow/cinematic?
   - **color_grading**: Describe the color palette — warm, cool, saturated, desaturated, filtered, natural?
   - **text_overlays**: Describe on-screen text — style, font weight, animation, timing, position. How does it reinforce the message?
   - **transitions**: List transition types (hard cut, swipe, zoom, whip pan, morph, none)
   - **framing**: Describe camera angles, aspect ratio usage, composition rules (centered, rule of thirds, close-up, wide shot)
   - **b_roll_usage**: Is there B-roll? What purpose does it serve?

5. **hooks_and_winning_formula**:
   - **primary_hook**: Transcribe or describe the exact first 3 seconds — the opening hook verbatim
   - **supporting_hooks**: List 2-3 retention hooks that appear later in the video (mid-roll hooks that prevent drop-off)
   - **winning_formula**: Write a reusable pattern template in this format: "[Hook type] + [Content structure] + [Emotional driver] + [CTA style] = [Why it works]"
   - **key_success_factors**: The top 3-5 specific, actionable factors that make this video succeed (not generic advice — tied to this exact video)

Return valid JSON only. No markdown code fences. No explanatory text outside the JSON structure.