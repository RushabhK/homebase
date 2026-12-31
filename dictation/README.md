# Dictation

[Hex](https://github.com/anomalyco/hex) turns speech into text on the Mac itself and pastes it wherever I am typing. It needs an Apple Silicon Mac with macOS 15 or later.

## Install

1. Run `chezmoi apply`. It installs Hex if missing, the same as `brew install --cask anomaly-hex`.
2. Open Hex, follow its first-run setup and grant the permissions it asks for.
3. Download the speech model and switch to it, with Hex open:

       /Applications/Hex.app/Contents/MacOS/hex model install parakeet_unified_en

## Model

I use **Parakeet Unified English** (`parakeet_unified_en`, 731 MB, English only). It is the only speech model I have installed. `hex model list` shows the others, and marks the one in use with `*`.

## Shortcuts

- **Start dictation:** double-tap Option
- **Stop and paste:** tap Option
- **Paste the last dictation again:** Option+Shift+V

Holding Option does not start dictation, because I use it to move between words.

`chezmoi apply` sets the dictation shortcut through [`run_after_setup-hex.sh.tmpl`](run_after_setup-hex.sh.tmpl); edit that file to change it. Option+Shift+V is Hex's default. Hex's other settings are not tracked.
