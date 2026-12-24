#!/usr/bin/env python3
"""Save or restore iTerm settings.

  settings.py save    live iTerm settings -> iterm/settings.plist (then commit)
  settings.py apply   iterm/settings.plist -> live iTerm settings (then restart iTerm)
"""
import os
import plistlib
import subprocess
import sys

DOMAIN = "com.googlecode.iterm2"
FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "settings.plist")
# Machine-specific state and caches, not settings.
SKIP = ("NoSync", "NSWindow Frame", "NSSplitView", "NSToolbar", "NSNav", "kCPK", "SUHas", "SULast", "iTerm Version")


def live():
    done = subprocess.run(["defaults", "export", DOMAIN, "-"], capture_output=True)
    data = plistlib.loads(done.stdout) if done.returncode == 0 and done.stdout else {}
    data = {k: v for k, v in data.items() if not k.startswith(SKIP)}
    # Dynamic profiles live in their own JSON files; iTerm only caches them here.
    if "New Bookmarks" in data:
        data["New Bookmarks"] = [p for p in data["New Bookmarks"] if not p.get("Is Dynamic Profile")]
    return data


def main():
    mode = sys.argv[1] if len(sys.argv) == 2 else ""
    if mode == "save":
        with open(FILE, "wb") as f:
            plistlib.dump(live(), f)
        print("Saved iTerm settings to " + FILE)
    elif mode == "apply":
        with open(FILE, "rb") as f:
            wanted = plistlib.load(f)
        current = live()
        changed = {k: v for k, v in wanted.items() if current.get(k) != v}
        if not changed:
            print("iTerm settings already up to date")
            return
        subprocess.run(["defaults", "import", DOMAIN, "-"], input=plistlib.dumps(changed), check=True)
        print("Applied iTerm settings (%s). Quit and reopen iTerm." % ", ".join(sorted(changed)))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
