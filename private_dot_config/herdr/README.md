# herdr setup

My [herdr](https://herdr.dev) settings and plugins. chezmoi puts them in `~/.config/herdr`.

- `config.toml`: herdr settings
- `local-plugins/agent-notify`: my plugin for macOS notifications from Claude Code
- `local-plugins/agent-project`: my plugin that names and groups sidebar agents by project

## Install

Install herdr from [herdr.dev](https://herdr.dev), then run:

    chezmoi apply

This runs a [setup script](../../run_after_setup-tools.sh.tmpl) that:

- installs [terminal-notifier](https://github.com/julienXX/terminal-notifier) through Homebrew, which `agent-notify` uses to show macOS notifications
- links the `agent-notify` and `agent-project` plugins to herdr

If you installed herdr after the first `chezmoi apply`, run it again to link the plugins.

## Agent Notify

Shows a notification when a Claude Code pane needs input or finishes. Clicking it opens iTerm on that pane. You don't get one for the pane you're already looking at.

It needs herdr 0.9.0 or later, iTerm, and Homebrew in `/opt/homebrew` (the default on Apple Silicon).

If no notifications appear:

- Allow notifications for terminal-notifier in System Settings > Notifications.
- Check that `herdr plugin list` shows `local.agent-notify`.
- Check that `/opt/homebrew/bin/terminal-notifier` exists. If not, run `brew install terminal-notifier`.

## Agent Project

Names each agent in the sidebar after the git project it is working in, and lists agents in the same project together, even when they share a space. Without it, herdr shows the name of the space.

The name updates when an agent starts or its status changes. The grouping replaces herdr's own agent sort order. To go back, run `herdr plugin disable local.agent-project` and remove `[ui.sidebar.agents]` from `config.toml`.
