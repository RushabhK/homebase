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

## Keeping the Mac awake

[KeepingYouAwake](https://github.com/RushabhK/KeepingYouAwake) is a menu bar app that stops the Mac from going to sleep when idle, so my agents keep running. I use my own fork of [the original](https://github.com/newmarcel/KeepingYouAwake), which adds an on/off switch to its menu. It does not prevent sleep when the lid is closed.

`chezmoi apply` installs it in `/Applications` from the fork's [GitHub release](https://github.com/RushabhK/KeepingYouAwake/releases), replacing the original if that is installed. It needs an Apple Silicon Mac (M1 or later) with macOS 12 or later; the app does not run on Intel Macs.

To move to a new release, change `tag`, `zip` and `sha256` in `run_after_setup-keepingyouawake.sh.tmpl`, then run `chezmoi apply`.

### With the lid closed

[Sleepless](https://github.com/Aboudjem/Sleepless) keeps the Mac awake with the lid closed, on battery and without an external display. It needs an Apple Silicon Mac with macOS 26 or later.

`chezmoi apply` installs it through Homebrew if missing, then runs its `grant.sh`. That asks for confirmation and the admin password, and adds a sudo rule that lets Sleepless turn lid-close sleep on and off without a password. The rule allows only `pmset -a disablesleep 0` and `pmset -a disablesleep 1`.

The app is not notarized, so approve its first launch in System Settings > Privacy & Security > Open Anyway. Then turn it on from its menu bar icon. Do not put the Mac in a bag while it is on; it can overheat.

To remove it with its sudo rule, run `/Applications/Sleepless.app/Contents/Resources/uninstall.sh`. `brew uninstall` leaves the rule behind.

## Switching between displays

[Hammerspoon](https://www.hammerspoon.org) moves the cursor between my displays and focuses the front window there:

- **Control+Option+Up:** the monitor
- **Control+Option+Down:** the laptop

`chezmoi apply` installs it if missing. On a new Mac, open it once and allow it in System Settings > Privacy & Security > Accessibility.

The shortcuts are in `dot_hammerspoon/init.lua`. After changing them, run `chezmoi apply`, then choose Reload Config from Hammerspoon's menu bar icon.

## Dictation

See the [dictation setup](dictation/README.md) for installing Hex, its speech model and its shortcuts.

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
