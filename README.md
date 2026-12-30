# homebase

My local system configuration, maintained with [chezmoi](https://www.chezmoi.io) so I can use the same setup across all my machines.

I'm starting with my personal settings and plugins for herdr, zsh, iTerm and Claude Code. Over time I plan to maintain a lot more here, especially settings for my coding agents and persistent agents.

## Setup

New Mac: install Homebrew, iTerm and herdr, then

    brew install chezmoi
    chezmoi init --apply --source ~/projects/homebase <repo-url>

See the [herdr setup](private_dot_config/herdr/README.md) for its plugin and macOS notifications.

## Text-to-speech

`kokoro-say` turns text into speech offline with the Kokoro model. `chezmoi apply` installs it on macOS and Linux, including its Python environment and models (about 470 MB). It needs [uv](https://docs.astral.sh/uv/), which is installed through Homebrew if missing.

    kokoro-say -o out.wav "Hello from Kokoro."

## Default video player

`chezmoi apply` makes VLC the default app for common video types on macOS, using [duti](https://github.com/moretension/duti), which it installs through Homebrew. VLC itself must already be installed. To add a type, edit the list in `run_after_setup-video-player.sh.tmpl`.

## Claude Code

See the [Claude Code setup](dot_claude/README.md) for its plugins and skills, including how to add and update them.

### Sandbox

`yolo` runs Claude Code without permission prompts, inside the sandbox runtime (`srt`, installed by `chezmoi apply`). The filesystem and network rules are in `~/.srt-claude.json`; after changing them, run `chezmoi add ~/.srt-claude.json`.

## Saving changes

After changing settings in iTerm:

    python3 "$(chezmoi source-path)/iterm/settings.py" save

then commit and push. Other machines pick it up with `chezmoi update`.

Commits here must use my personal email. In a new clone, turn on the hook that checks it:

    git config core.hooksPath .githooks
