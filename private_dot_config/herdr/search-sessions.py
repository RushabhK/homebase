"""Search every herdr pane by type, project and summary, and jump to the chosen one.

Runs in a herdr popup; see [[keys.command]] in config.toml.
"""
import json
import os
import re
import socket
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(HERE, "local-plugins", "agent-project"))
from project import project_name  # noqa: E402

SHELLS = {"zsh", "bash", "sh", "fish", "login"}
RECENT_COMMANDS = 3
BLUE, GREEN, YELLOW, RESET = "\033[34m", "\033[32m", "\033[33m", "\033[0m"


def call(method, **params):
    """Send one request to the herdr server and return its result."""
    request = {"id": "search-sessions", "method": method, "params": params}
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as client:
        client.settimeout(10)
        client.connect(os.environ["HERDR_SOCKET_PATH"])
        client.sendall((json.dumps(request) + "\n").encode())
        reply = json.loads(client.makefile(encoding="utf-8").readline())
    if "error" in reply:
        raise RuntimeError("%s failed: %s" % (method, reply["error"]))
    return reply["result"]


def typed_commands(text):
    """Return the commands typed at a robbyrussell prompt (the zsh theme in .zshrc)."""
    commands = []
    for line in text.splitlines():
        prompt = re.match(r"➜\s+\S+\s*(.*)", line)
        if prompt:
            command = re.sub(r"^git:\([^)]*\)\s*(✗\s*)?", "", prompt.group(1)).strip()
            if command:
                commands.append(command)
    return commands


def terminal_summary(pane):
    """Return what a terminal is running, or the last commands typed in it."""
    info = call("pane.process_info", pane_id=pane["pane_id"])["process_info"]
    for process in info.get("foreground_processes") or []:
        if process["name"].lstrip("-") not in SHELLS:
            return "running: " + (process.get("cmdline") or process["name"])
    read = call("pane.read", pane_id=pane["pane_id"], source="recent_unwrapped", lines=500)["read"]
    newest_first = dict.fromkeys(reversed(typed_commands(read["text"])))
    return " · ".join(list(newest_first)[:RECENT_COMMANDS]) or "no recent commands"


def describe(pane):
    """Return (type, project, summary) for a pane."""
    is_agent = bool(pane.get("agent"))
    cwd = pane.get("foreground_cwd") or pane.get("cwd")
    try:
        project = project_name(cwd) if cwd else "?"
        summary = pane.get("label") or (
            pane.get("terminal_title_stripped") or pane["agent"] if is_agent else terminal_summary(pane)
        )
    except (RuntimeError, OSError, KeyError, subprocess.SubprocessError):
        # The pane closed or did not answer; still list it.
        project, summary = os.path.basename(cwd or "?"), pane.get("terminal_title_stripped") or ""
    return "Agent" if is_agent else "Terminal", project, " ".join(summary.split())


def main():
    panes = call("session.snapshot")["snapshot"]["panes"]
    with ThreadPoolExecutor(8) as pool:
        rows = list(zip(panes, pool.map(describe, panes)))
    rows.sort(key=lambda row: row[1][0])  # agents first, otherwise herdr's order
    width = max(len(project) for _, (_, project, _) in rows) + 2
    lines = [
        "%s\t%s%-10s%s  %s%-*s%s  %s" % (
            pane["pane_id"],
            BLUE if kind == "Agent" else GREEN, "[%s]" % kind, RESET,
            YELLOW, width, "[%s]" % project, RESET,
            summary,
        )
        for pane, (kind, project, summary) in rows
    ]
    if "--list" in sys.argv:
        print("\n".join(lines))
        return

    env = dict(os.environ, PATH="/opt/homebrew/bin:/usr/local/bin:" + os.environ.get("PATH", ""))
    env.pop("FZF_DEFAULT_OPTS", None)
    chosen = subprocess.run(
        ["fzf", "--ansi", "--delimiter=\t", "--with-nth=2", "--layout=reverse", "--info=inline-right",
         "--prompt=Search: ", "--color=light", "--tiebreak=index"],
        input="\n".join(lines), stdout=subprocess.PIPE, encoding="utf-8", env=env,
    ).stdout
    if chosen:
        call("pane.focus", pane_id=chosen.split("\t")[0])


if __name__ == "__main__":
    main()
