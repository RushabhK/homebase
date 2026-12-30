"""Report each agent's project as the $project token and sort the sidebar agents by it."""
import json
import os
import socket
import subprocess

HERDR = os.environ.get("HERDR_BIN_PATH", "herdr")
PLUGIN = "local.agent-project"


def project_name(cwd):
    """Return the name of the git checkout containing cwd, or of cwd outside git."""
    result = subprocess.run(
        ["git", "-C", cwd, "rev-parse", "--show-toplevel"],
        capture_output=True, text=True, timeout=5,
    )
    path = result.stdout.strip() if result.returncode == 0 else cwd
    if path == os.path.expanduser("~"):
        return "~"
    return os.path.basename(path.rstrip("/")) or path


def report_projects():
    out = subprocess.run([HERDR, "agent", "list"], capture_output=True, text=True, timeout=10, check=True)
    for agent in json.loads(out.stdout)["result"]["agents"]:
        cwd = agent.get("foreground_cwd") or agent.get("cwd")
        if not cwd:
            continue
        name = project_name(cwd)
        if (agent.get("tokens") or {}).get("project") == name:
            continue
        subprocess.run(
            [HERDR, "pane", "report-metadata", agent["pane_id"],
             "--source", "plugin:" + PLUGIN, "--token", "project=" + name],
            timeout=10,
        )


def group_agents():
    """Sort the sidebar agents by project. The herdr CLI has no command for this."""
    request = {
        "id": "agent-project",
        "method": "agent.view.set",
        "params": {
            "source": "plugin:" + PLUGIN,
            "sort": [
                {"field": {"token": "project"}},
                {"field": "workspace_order"},
                {"field": "tab_order"},
                {"field": "pane_order"},
            ],
        },
    }
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as client:
        client.settimeout(10)
        client.connect(os.environ["HERDR_SOCKET_PATH"])
        client.sendall((json.dumps(request) + "\n").encode())
        reply = json.loads(client.makefile().readline())
    if "error" in reply:
        raise SystemExit("agent.view.set failed: %s" % reply["error"])


if __name__ == "__main__":
    report_projects()
    # The view lasts until the server exits, so status changes don't need to set it again.
    if os.environ.get("HERDR_PLUGIN_EVENT") != "pane.agent_status_changed":
        group_agents()
