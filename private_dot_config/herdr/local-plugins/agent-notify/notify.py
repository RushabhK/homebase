"""Send a clickable macOS notification when a Claude Code pane needs input or finishes."""
import glob
import json
import os
import re
import shlex
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
HERDR = os.environ.get("HERDR_BIN_PATH", "herdr")
SOCKET = os.environ.get("HERDR_SOCKET_PATH", "")
STATE = os.environ.get("HERDR_PLUGIN_STATE_DIR", "/tmp")
NOTIFIER = "/opt/homebrew/bin/terminal-notifier"
TERMINAL = "com.googlecode.iterm2"
SETTLE_SECONDS = 1.5  # ignore status flickers and let the transcript be written


def run(*args, **kwargs):
    return subprocess.run(args, capture_output=True, text=True, timeout=10, **kwargs).stdout


def get_agent(pane):
    try:
        return json.loads(run(HERDR, "agent", "get", pane))["result"]["agent"]
    except (ValueError, KeyError):
        return None


def clean(text, limit=230):
    text = re.sub(r"[*`#]+", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text if len(text) <= limit else text[: limit - 1] + "…"


def read_transcript(session):
    """Return (last assistant text, tool calls that have no result yet)."""
    if not re.fullmatch(r"[\w-]+", session or ""):
        return "", []
    files = glob.glob(os.path.expanduser("~/.claude/projects/*/%s.jsonl" % session))
    if not files:
        return "", []
    text, pending = "", {}
    with open(max(files, key=os.path.getmtime), errors="replace") as f:
        for line in f:
            try:
                row = json.loads(line)
            except ValueError:
                continue
            if row.get("type") == "call-started":  # written before the full message is
                pending[row.get("toolUseId")] = {"name": row.get("name"), "input": row.get("input")}
                continue
            if row.get("isSidechain") or row.get("type") not in ("user", "assistant"):
                continue
            content = (row.get("message") or {}).get("content")
            if row["type"] == "user" and not row.get("isMeta"):
                if isinstance(content, str) or any(b.get("type") == "text" for b in content or []):
                    text, pending = "", {}  # a new prompt starts a new turn
            if not isinstance(content, list):
                continue
            for block in content:
                kind = block.get("type")
                if kind == "text" and row["type"] == "assistant" and block["text"].strip():
                    text = block["text"]
                elif kind == "tool_use":
                    pending[block["id"]] = block
                elif kind == "tool_result":
                    pending.pop(block.get("tool_use_id"), None)
    return text, list(pending.values())


def screen_question(pane):
    """Return (question, the dialog text above it) from the visible pane."""
    out = run(HERDR, "agent", "read", pane, "--source", "visible", "--format", "text")
    try:
        out = json.loads(out)["result"]["read"]["text"]
    except (ValueError, KeyError, TypeError):
        pass
    lines = out.splitlines()
    hits = [i for i, l in enumerate(lines) if l.strip(" │┃").endswith("?")]
    if not hits:
        return "", ""
    end = start = hits[-1]
    # The dialog starts below the nearest solid horizontal rule.
    while start > 0 and end - start < 14 and not re.search(r"[─━]{8,}", lines[start - 1]):
        start -= 1
    strip = lambda l: re.sub(r"[│┃╭╮╰╯─━╌❯]+", " ", l).strip()
    return strip(lines[end]), " ".join(strip(l) for l in lines[start:end])


def describe_blocked(pane, pending):
    question, context = screen_question(pane)
    if re.match(r"(Do you want|Would you like)", question):
        return "Needs approval", context or question
    fallback = (context + " " + question).strip()
    for tool in pending:
        name, args = tool.get("name", ""), tool.get("input") or {}
        if name == "AskUserQuestion":
            asked = [q.get("question", "") for q in args.get("questions", [])]
            return "Has a question for you", " / ".join(asked)
        if name == "ExitPlanMode":
            return "Plan ready for approval", args.get("plan", "")
    asking = [t for t in pending if t.get("name") not in ("Agent", "Task")]
    if asking:
        name, args = asking[0].get("name", ""), asking[0].get("input") or {}
        detail = args.get("command") or args.get("file_path") or args.get("url") or ""
        if args.get("description"):
            detail = "%s: %s" % (args["description"], detail)
        return "Needs approval: " + name, detail or fallback
    return "Needs your input", fallback


def main():
    event = json.loads(os.environ["HERDR_PLUGIN_EVENT_JSON"])
    event = event.get("data", event)
    pane, status = event["pane_id"], event["agent_status"]
    if event.get("agent") != "claude" or not re.fullmatch(r"[\w:.-]+", pane):
        return

    os.makedirs(STATE, exist_ok=True)
    state_file = os.path.join(STATE, re.sub(r"\W", "_", pane))
    try:
        with open(state_file) as f:
            previous = f.read()
    except OSError:
        previous = ""
    with open(state_file, "w") as f:
        f.write(status)

    group = "herdr-" + pane
    if status == "working":  # already handled, so clear the old notification
        run(NOTIFIER, "-remove", group)
        return
    # herdr reports "done" for a background pane and "idle" for the one in view.
    finished = status == "done" or (status == "idle" and previous == "working")
    if status != "blocked" and not finished:
        return

    time.sleep(SETTLE_SECONDS)
    agent = get_agent(pane)
    settled = ("blocked",) if status == "blocked" else ("done", "idle")
    if not agent or agent.get("agent_status") not in settled:
        return
    if agent.get("focused") and TERMINAL in run(
        "/bin/sh", "-c", 'lsappinfo info -only bundleID "$(lsappinfo front)"'
    ):
        return  # you're already looking at it

    text, pending = read_transcript((agent.get("agent_session") or {}).get("value"))
    if status == "blocked":
        subtitle, body = describe_blocked(pane, pending)
    else:
        subtitle, body = "Finished", text
    name = agent.get("terminal_title_stripped") or os.path.basename(agent.get("cwd", ""))
    click = " ".join(shlex.quote(a) for a in (os.path.join(ROOT, "focus.sh"), HERDR, SOCKET, pane))
    result = subprocess.run(
        [NOTIFIER, "-title", "Claude: " + clean(name, 60), "-subtitle", clean(subtitle, 60),
         "-group", group, "-execute", click],
        input=clean(body) or "Click to open the session",
        capture_output=True, text=True, timeout=15,
    )
    print("sent %s for %s (exit %d) %s" % (status, pane, result.returncode, result.stderr.strip()))
    sys.exit(result.returncode)


if __name__ == "__main__":
    main()
