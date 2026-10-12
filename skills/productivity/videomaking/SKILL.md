---
name: video-builder
description: Builds self-contained HTML "Video Studio" files that animate concepts and narrate them via Text-to-Speech, with user catchphrase enforcement, original content generation, and optimized UX for screen recording. Use when the user wants to create an animated explainer video, educational video, or tutorial from documentation.
when_to_use: "create video, make explainer, build tutorial, animated video, educational video, video studio, record presentation, text-to-speech video"
argument-hint: "[topic or path to documentation]"
---

# Video Builder Skill

## Overview
Creates self-contained HTML "Video Studios" optimized for external screen recording (OBS, Windows Recorder, etc.). Features a full-screen 16:9 recording area with discrete controls, TTS narration, and smooth animations.

**Core Principles:**
1. **Screen-Fit Design**: Everything fits viewport without scrolling
2. **Discrete Controls**: SVG icons (no emojis) at top-left, hidden during playback
3. **Delay & Fade**: 1s delay before start; controls fade out during playback, show on hover
4. **Dot Navigation**: Bottom center dots with hover thumbnails for slide jumping
5. **Originality**: Never copy source material verbatim; paraphrase and inspire
6. **Catchphrases**: Strictly enforce user's opening/closing phrases

## Workflow

### Step 1: Gather Requirements (Mandatory)
Use `<lollms_form>` to collect:
- **Topic**: Video title/subject
- **Tone**: Academic/Casual/Energetic/Dramatic
- **Catchphrases**: Exact opening (e.g., "Hi there!") and closing (e.g., "See ya!")
- **Visual Style**: Light/Minimalist (default), Dark/Cyberpunk, etc.
- **Source Materials**: Optional documents/URLs. If insufficient, ask for more or use `internet_search` for context.

### Step 2: Content Creation (Originality Mandate)
1. Analyze sources for concepts, not words
2. Create 8-12 slides with **original metaphors**:
   - If source says "AI is fast," say "AI accelerates like a rocket"
   - Never quote directly; always paraphrase
3. Structure:
   - **Slide 1**: Hook + Opening catchphrase ("Hi there! Welcome back...")
   - **Slides 2-11**: Body content with unique animations
   - **Slide 12**: Summary + Closing catchphrase ("...See ya!")

### Step 3: Technical Implementation

**A. Layout Structure (No Scrolling)**
```css
body { 
    overflow: hidden; 
    height: 100vh; 
}
#recording-area {
    width: 100vw;
    height: 100vh;
    /* No border: user records full screen */
}
```

**B. Control Buttons (SVG, Top-Left, Hover-Show)**
- Position: `top: 1rem; left: 1rem;`
- Icons: SVG paths (Play, Pause, Settings gear)
- Behavior: 
  - Default opacity: 0.6
  - Hover opacity: 1
  - During playback (`body.playing`): opacity: 0, show on:hover only
- Play button: Uses SVG polygon; Pause: Uses SVG rectangles

**C. Bottom Dot Navigation**
- 12 dots centered at bottom
- Active dot slightly larger (14px vs 12px)
- Hover reveals tooltip with canvas thumbnail (120x68) and slide title
- Click jumps to slide (if not playing)

**D. Settings Modal (Overlay)**
- Centered modal, backdrop blur
- Contains:
  - **Caption Toggle**: Switch show/hide narration bar (saved to localStorage)
  - **Voice Select**: With grep/search input (filters by name/lang)
  - **Speed Slider**: 0.5x to 2.0x
  - All choices persist via localStorage

**E. Playback Logic**
1. User clicks Play → 1-second delay (allows user to start recording software)
2. Controls fade out (`body.playing`)
3. TTS speaks narration for current slide
4. Slide advances on speech end
5. After slide 12: Reset to slide 1, fade controls back in

**F. Animation System**
- 12 canvas elements (1400x600 internal res, scaled via `ctx.scale()`)
- Continuous requestAnimationFrame loops
- Clean, minimalist geometric animations matching Light/Minimalist aesthetic
- No text overlap: Canvas centered, narration bar at bottom (bottom: 5rem)

### Step 4: Quality Checklist
Before outputting HTML, verify:
- [ ] First narration starts with exact opening catchphrase
- [ ] Last narration ends with exact closing catchphrase  
- [ ] No source text copied verbatim
- [ ] Uses SVG icons (no emojis in buttons)
- [ ] Top-left controls with hover opacity
- [ ] 1s delay before playback starts
- [ ] Controls hide during playback (show on hover)
- [ ] Bottom dots have hover thumbnails
- [ ] All content fits viewport (100vh, no scroll)
- [ ] Caption toggle works and persists

### Step 5: Output & Instructions
Provide the `video-studio.html` file with these instructions:
1. "Open this file in a browser (use local server for best TTS)"
2. "Hover top-left to see controls; click ⚙️ Settings to select voice/speed"
3. "Click ▶️ to play (1s delay allows you to start OBS/recorder)"
4. "Use bottom dots to jump between slides"
5. "Record full screen using your preferred screen recorder"

## Critical Implementation Details

**Voice Persistence Logic:**
```javascript
// Save as originalIndex to survive reordering when filtering
localStorage.setItem('videoStudioVoice', selectedOption.dataset.originalIndex);
```

**Delay Implementation:**
```javascript
await new Promise(resolve => setTimeout(resolve, 1000)); // 1s delay
```

**Hide Controls CSS:**
```css
body.playing #top-controls { opacity: 0; }
body.playing #top-controls:hover { opacity: 1; }
```

**Thumbnail Generation:**
Generate small canvas previews (120x68) for each dot tooltip using offscreen canvas or simplified representations.


## Originality Enforcement
If user provides transcripts/documents:
- Extract key points
- Rewrite with fresh analogies
- Add "why" explanations not just "what"
- Maintain user's chosen tone (Energetic = short sentences, exclamation points)