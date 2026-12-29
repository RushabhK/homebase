# Claude Code

My [Claude Code](https://claude.com/claude-code) plugins and skills. `chezmoi apply` sets them up on every Mac.

## What's here

- [`.chezmoidata/claude.toml`](../.chezmoidata/claude.toml): the plugins to install
- [`run_after_setup-claude.sh.tmpl`](../run_after_setup-claude.sh.tmpl): installs the plugins on that list that are missing
- [`dot_agents/skills`](../dot_agents/skills): my own skills, shared with Codex
- [`skills`](skills): symlinks that make those skills available to Claude Code

## Plugins

- [caveman](https://github.com/JuliusBrussee/caveman): makes replies shorter. It is on in every session; say `stop caveman` to turn it off for the current one.

### Add a plugin

Add an entry to `.chezmoidata/claude.toml`, then run `chezmoi apply`:

    [[claude.plugins]]
    id = "plugin@marketplace"
    source = "owner/repo"

### Update caveman

`chezmoi apply` installs missing plugins but does not update installed ones. On each machine, run:

    claude plugin marketplace update caveman
    claude plugin update caveman@caveman

Then restart Claude Code. To update automatically instead, turn on auto-update in Claude Code under `/plugin` > Marketplaces > caveman.

### Remove a plugin

Delete its entry from `.chezmoidata/claude.toml`, then uninstall it on each machine:

    claude plugin uninstall caveman@caveman

## Skills

To add a skill, create `dot_agents/skills/<name>/SKILL.md`. Then create `dot_claude/skills/symlink_<name>.tmpl` containing:

    {{ .chezmoi.homeDir }}/.agents/skills/<name>
