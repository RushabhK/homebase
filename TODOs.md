# TODOs

## Try Keepresso in place of Sleepless and KeepingYouAwake

[Keepresso](https://github.com/gyorgysh/keepresso) could replace both apps that keep my Mac awake. The facts below are from its README and GitHub on 1 January 2027; I have not run it yet.

### Why switch

- **Sleepless looks unmaintained.** It has one contributor, and its last release and commit were on 3 June 2026.
- **Keepresso is active.** Its latest release is v1.31.0 (4 December 2026), with regular releases before it.
- **One app instead of two.** It prevents idle sleep with the lid open, like KeepingYouAwake, and keeps the Mac awake with the lid closed, like Sleepless.
- **No time limit needed.** It can stay on indefinitely or for a set time.
- **Battery protection.** It can let the Mac sleep when the charge drops below a level I choose.
- **Heat protection.** It can watch macOS's thermal pressure or chosen temperature sensors.
- **Easier to install.** It is signed and notarized, and has a Homebrew cask: `brew install --cask gyorgysh/keepresso/keepresso`. Sleepless is not notarized.
- **No fork to maintain**, if its menu covers the on/off switch I added to KeepingYouAwake.

### Concerns

- It is mostly the work of one developer, and the project only dates from June 2026.
- It has many features I may not need.
- I found no confirmation that it works on macOS 27.

### Test before switching

Turn off Sleepless first. Both apps change `pmset disablesleep`, so one could undo the other. Keep the Mac on a hard, ventilated surface for the lid-closed tests.

- [ ] It installs and opens on macOS 27.
- [ ] Its administrator helper can be approved once, with no password prompts after that.
- [ ] Lid open: the Mac does not go to sleep when idle.
- [ ] Lid closed, on battery, no external display: an agent keeps running for at least an hour.
- [ ] Lid closed: it keeps running when the charger is plugged in and unplugged.
- [ ] Lid closed with the monitor connected, then disconnected: it keeps running.
- [ ] It lets the Mac sleep at the chosen battery level, with the lid closed.
- [ ] Heat protection works, and the Mac does not get too hot with the lid closed.
- [ ] After turning it off, quitting it or restarting, the Mac sleeps normally and `pmset -g | grep SleepDisabled` does not show `1`.
- [ ] It starts at login.
- [ ] Turning it on and off is as quick as the switch in my KeepingYouAwake fork.

### If it passes

- [ ] Add an install script for Keepresso, and delete `run_after_setup-sleepless.sh.tmpl` and `run_after_setup-keepingyouawake.sh.tmpl`. Otherwise `chezmoi apply` installs the old apps again.
- [ ] Remove Sleepless with `/Applications/Sleepless.app/Contents/Resources/uninstall.sh`, which also removes its sudo rule.
- [ ] Uninstall KeepingYouAwake.
- [ ] Update "Keeping the Mac awake" in `README.md`.

### Other options

- [Capsomnia](https://github.com/fuji-mak/Capsomnia): active, signed and notarized, but uses Caps Lock as its switch by default.
- [Insomnia](https://github.com/krishhgg/Insomnia): the most popular, but calls itself experimental and is built around timed sessions.
- [Amphetamine](https://apps.apple.com/us/app/amphetamine/id937984704): closed source, last updated in November 2023.
