---
name: narration
description: Use when creating spoken audio or narrated video (TTS, voice-over, audio explainer, demo video). Covers kokoro-say usage, speech style, tutor persona (viewer questions, logical pauses), pacing, the default light cream and orange visual theme for videos, and ffmpeg muxing.
---

# Voice / narration / text-to-speech

For any spoken audio (video narration, voice-over, TTS, audio explainers), use the local Kokoro neural TTS command `kokoro-say`. Do not use macOS `say`, cloud TTS, or download another TTS model. It runs fully offline.

- Install: `~/.local/share/kokoro-tts/` (model + venv), command `~/.local/bin/kokoro-say`. Run `kokoro-say -h` for usage.
- One line: `kokoro-say -o out.wav [-v af_heart] [-s 1.0] "Text."`
- Scripted narration: `kokoro-say -o out.wav --script script.json [--lead 0.5]`, where `script.json` is `[{"text": "...", "pause": 0.4, "speed": 1.0}, ...]`. It also writes `out.timings.json` with each line's start/end. Use it to reveal visuals when their line starts, not on a fixed timer.
- Default voice `af_heart` (US female). Alternatives: `am_michael`, `am_fenrir` (US male); `bf_emma`, `bm_george` (UK). Output: 24 kHz mono WAV.

Speech style (make it sound human):
- Write narration to be spoken, not read: short sentences, contractions, conversational openers ("Okay.", "So...", "Here's the good news."), a rhetorical question then its answer ("And the verdict? Green... or red.").
- One idea per script entry. Pause 0.25 s between list items, 0.4–0.6 s between ideas. For part and section breaks and for questions, use the longer pauses under "Tutor persona".
- Speed 0.92–0.95 for key messages and turns ("But... it's not a perfect fit."), 1.0 normal, 1.03–1.05 for lists.
- Use "!", "?", "...", and commas to drive intonation. Warm opener, upbeat close.
- Spell out what TTS mispronounces: k8s → Kubernetes, e2e → end-to-end, pytest → pie-test, SHA → hash, YAML → yaml, other acronyms as words or letters.

Tutor persona (default for every informative video):
- Narrate as a patient one-on-one tutor, not a presenter. Talk to one learner ("you", "let's"), and explain why before how.
- Open each section with the problem it solves. Introduce one new idea at a time, defining each term when it first appears.
- Ask the viewer a question where thinking first helps: before a key design decision, a trade-off, or a non-obvious result. Usually 1 per major section, at most 2; skip it where it would feel forced.
- Make questions specific and answerable from what's been covered ("What happens if two users book the same seat at the same moment?"), not "Does that make sense?".
- After a question, leave 2.5–4 s of silence with the question on screen. For harder ones, say "Pause the video if you want more time." Then answer it, and explain why the tempting wrong answer fails.
- Pause where the logic breaks: 0.8–1.2 s after finishing part of a section, 1.5–2 s after a full section. Hold the finished visual during the pause; never pause mid-idea.
- Close each major section with a one-sentence recap and a link to the next ("So the cache handles reads. But what about writes?").
- Put the question, the answer and the recap in separate script entries, using `pause` for the silences, so visuals can follow `timings.json`. Don't reveal the answer on screen before it's spoken.

Visual theme (default for every video, unless the user asks for another):
- Light and warm, like Claude's own look: cream background, dark ink text, orange accent. Never default to a dark theme.
- Surfaces: background `#faf6eb` (optional soft glow to `#fdfaf3`, upper right), cards `#fffdf7` with a 2px `#e2d9c5` border and 14px corners, code panels `#f3ecdb` with a `#e0d6bf` border.
- Text: `#1f1e1b` body, `#141413` bold, `#4f4a42` secondary, `#6b6459` captions and table headers.
- Orange: `#c8613c` for fills (progress line, countdown bar, recap bar with `#fffdf7` text), and the darker `#b4532f` for orange text, so it stays readable on cream.
- Category colours, for the dot beside a card title, diagram parts and chart bars: teal `#2f8579`, red `#b23a2a`, violet `#7355b5`, blue `#2f6fb3`, green `#5b8233`, pink `#b04a7f`, grey `#6b6459`. Keep one colour per concept within a diagram.
- Code: plain `#2b2925`, keys `#1f7468`, values and inline code `#a84e28`, comments `#7a7264`. Tint the line being discussed with orange at 13% opacity and fade the other lines to 60%, no lower, or they wash out on cream.
- Fonts (macOS): Charter bold for titles and questions, Avenir Next for body text, Menlo for code. At 1920x1080, use about 56px for titles, 24px or more for card text and 19px at the very least for small labels.
- Highlight the active card with a border and soft glow in its own category colour.
- Viewer questions get a near-empty screen: a monospace `> Your turn` label in orange, the question in large serif, and a thin orange countdown bar. Hide the scene title too if it gives away the answer.
- Show progress through the chapters as a thin orange line with labelled stops along the bottom.
- Before the full render, check stills for overflow, overlaps and contrast (aim for 4.5:1 on normal text). Encode with BT.709 colour, and convert with the right matrix when sampling frames, or the cream looks green.

Muxing:
- With ffmpeg: `-af highpass=f=70,loudnorm=I=-16:TP=-1.5:LRA=11`, AAC 160k, 48 kHz.
