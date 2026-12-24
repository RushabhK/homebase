# homebase

zsh, herdr and iTerm settings, managed with [chezmoi](https://www.chezmoi.io).

New Mac: install Homebrew, iTerm and herdr, then

    brew install chezmoi
    chezmoi init --apply --source ~/.local/share/homebase <repo-url>

After changing settings in iTerm:

    python3 "$(chezmoi source-path)/iterm/settings.py" save

then commit and push. Other machines pick it up with `chezmoi update`.
