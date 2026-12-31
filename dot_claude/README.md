# Claude Code

My [Claude Code](https://claude.com/claude-code) settings, plugins and skills. `chezmoi apply` sets them up on every Mac.

## What's here

- [`.chezmoidata/claude.toml`](../.chezmoidata/claude.toml): the plugins to install and the environment variables to set
- [`modify_settings.json.tmpl`](modify_settings.json.tmpl): sets those variables in `~/.claude/settings.json` and leaves the other settings alone
- [`run_after_setup-claude.sh.tmpl`](../run_after_setup-claude.sh.tmpl): installs the plugins on that list that are missing
- [`dot_agents/skills`](../dot_agents/skills): my own skills, shared with Codex
- [`skills`](skills): symlinks that make those skills available to Claude Code

## Settings

Environment variables for Claude Code go under `[claude.env]` in `.chezmoidata/claude.toml`. Run `chezmoi apply`, then restart Claude Code. Removing one from the list does not remove it from `~/.claude/settings.json`; delete it there too.

- `CLAUDE_CODE_NATIVE_CURSOR`: uses the terminal's own cursor, so it matches the one in herdr.

## Desktop app

[`modify_private_claude_desktop_config.json`](<../private_Library/private_Application Support/private_Claude/modify_private_claude_desktop_config.json>) turns off the Claude desktop app's Quick Entry shortcut (double-tap Option), which gets in the way when I use Option to move between words. It leaves the app's other settings alone. Quit the app before running `chezmoi apply`, because it can overwrite the file while it is open.

## Plugins

- [caveman](https://github.com/JuliusBrussee/caveman): makes replies shorter. It is on in every session; say `stop caveman` to turn it off for the current one.
- [ponytail](https://github.com/DietrichGebert/ponytail): pushes for the smallest change that solves the task. It is on in every session at level `full`; run `/ponytail off` to turn it off for the current one.

### Add a plugin

Add an entry to `.chezmoidata/claude.toml`, then run `chezmoi apply`:

    [[claude.plugins]]
    id = "plugin@marketplace"
    source = "owner/repo"

### Update plugins

`chezmoi apply` installs missing plugins but does not update installed ones. On each machine, run:

    claude plugin marketplace update caveman
    claude plugin update caveman@caveman
    claude plugin marketplace update ponytail
    claude plugin update ponytail@ponytail

Then restart Claude Code. Updates are manual on purpose: plugins can run hooks, so check a new release before installing it.

### Remove a plugin

Delete its entry from `.chezmoidata/claude.toml`, then uninstall it on each machine:

    claude plugin uninstall plugin@marketplace

## Skills

To add a skill, create `dot_agents/skills/<name>/SKILL.md`. Then create `dot_claude/skills/symlink_<name>.tmpl` containing:

    {{ .chezmoi.homeDir }}/.agents/skills/<name>
