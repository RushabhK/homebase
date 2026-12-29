---
name: narration
description: Use when creating spoken audio or narrated video (TTS, voice-over, audio explainer, demo video). Covers kokoro-say usage, speech style, pacing and ffmpeg muxing.
---

# Voice / narration / text-to-speech

For any spoken audio (video narration, voice-over, TTS, audio explainers), use the local Kokoro neural TTS command `kokoro-say`. Do not use macOS `say`, cloud TTS, or download another TTS model. It runs fully offline.

- Install: `~/.local/share/kokoro-tts/` (model + venv), command `~/.local/bin/kokoro-say`. Run `kokoro-say -h` for usage.
- One line: `kokoro-say -o out.wav [-v af_heart] [-s 1.0] "Text."`
- Scripted narration: `kokoro-say -o out.wav --script script.json [--lead 0.5]`, where `script.json` is `[{"text": "...", "pause": 0.4, "speed": 1.0}, ...]`. It also writes `out.timings.json` with each line's start/end. Use it to reveal visuals when their line starts, not on a fixed timer.
- Default voice `af_heart` (US female). Alternatives: `am_michael`, `am_fenrir` (US male); `bf_emma`, `bm_george` (UK). Output: 24 kHz mono WAV.

Speech style (make it sound human):
- Write narration to be spoken, not read: short sentences, contractions, conversational openers ("Okay.", "So...", "Here's the good news."), a rhetorical question then its answer ("And the verdict? Green... or red.").
- One idea per script entry. Pause 0.25 s between list items, 0.4–0.6 s between ideas, 0.8–1.5 s at the end of a section.
- Speed 0.92–0.95 for key messages and turns ("But... it's not a perfect fit."), 1.0 normal, 1.03–1.05 for lists.
- Use "!", "?", "...", and commas to drive intonation. Warm opener, upbeat close.
- Spell out what TTS mispronounces: k8s → Kubernetes, e2e → end-to-end, pytest → pie-test, SHA → hash, YAML → yaml, other acronyms as words or letters.
- Muxing with ffmpeg: `-af highpass=f=70,loudnorm=I=-16:TP=-1.5:LRA=11`, AAC 160k, 48 kHz.
