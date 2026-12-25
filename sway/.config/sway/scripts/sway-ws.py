#!/usr/bin/env python3
import argparse
import shlex
import subprocess

from i3ipc import Connection, Event


def escape_sway_str(value):
    return value.replace("\\", "\\\\").replace('"', '\\"')


def get_focused_output_name(i3, outputs):
    for out in outputs:
        if out.focused:
            return out.name
    workspaces = i3.get_workspaces()
    focused = next((w for w in workspaces if w.focused), None)
    if focused:
        return focused.output
    return outputs[0].name


def on_output(i3, event):
    pass


def on_tick(i3, event):
    pass


def run_daemon(i3):
    i3.on(Event.OUTPUT, on_output)
    i3.on(Event.TICK, on_tick)
    i3.main()


def find_scratch_window(tree, target):
    for node in tree.descendants():
        if node.type not in ("con", "floating_con") or node.pid is None:
            continue
        app_id = node.app_id or ""
        wm_class = node.window_class or ""
        marks = node.marks or []
        if target in (app_id, wm_class) or target in marks:
            if target == "org.telegram.desktop" and node.name == "Media viewer":
                continue
            return node
    return None


def toggle_scratchpad(i3, target, launch_args):
    if launch_args and launch_args[0] == "--":
        launch_args = launch_args[1:]
    tree = i3.get_tree()
    node = find_scratch_window(tree, target)
    if not node:
        if not launch_args:
            return
        i3.command(f"exec {shlex.join(launch_args)}")
        return
    if node.focused:
        i3.command(f"[con_id={node.id}] move scratchpad")
        return
    node_ws = node.workspace()
    focused = tree.find_focused()
    focused_ws = focused.workspace() if focused else None
    if node_ws and node_ws.name == "__i3_scratch":
        i3.command(f"[con_id={node.id}] scratchpad show, move position center")
    elif focused_ws and node_ws and node_ws.id != focused_ws.id:
        i3.command(f"[con_id={node.id}] move to workspace current, focus, move position center")
    else:
        i3.command(f"[con_id={node.id}] focus")


def get_windows(tree):
    windows = []
    seen_ids = set()
    for node in tree.descendants():
        if node.id in seen_ids:
            continue
        if node.type not in ("con", "floating_con"):
            continue
        if node.name in ("root", "__i3", "__i3_scratch"):
            continue
        if (node.pid is None and not node.app_id and not node.window_class) or node.nodes:
            continue
        ws = node.workspace()
        if not ws or ws.name in ("root", "__i3"):
            continue
        seen_ids.add(node.id)
        windows.append(node)
    return windows


def workspace_tag(ws):
    if not ws:
        return "[?]"
    if ws.name == "__i3_scratch":
        return "[S]"
    if ws.num > 0:
        return f"[{ws.num}]"
    return f"[{ws.name[:3]}]"


def fuzzel_menu(i3):
    windows = get_windows(i3.get_tree())
    if not windows:
        return

    lines = []
    for win in windows:
        ws = win.workspace()
        app = win.app_id or win.window_class or "Unknown"
        icon = (win.app_id or win.window_class or "unknown").lower()
        title = (win.name or "").replace("\r", " ").replace("\n", " ")
        tag = workspace_tag(ws)
        label = f"{tag}  {app} — {title}" if title else f"{tag}  {app}"
        lines.append(f"{label}\x00icon\x1f{icon}")

    result = subprocess.run(
        ["fuzzel", "--dmenu", "--index", "--prompt=Windows: ", "--lines=10"],
        input="\n".join(lines) + "\n",
        text=True,
        capture_output=True,
    )
    choice = result.stdout.strip()
    if result.returncode != 0 or not choice.isdigit():
        return

    idx = int(choice)
    if not (0 <= idx < len(windows)):
        return

    window_id = windows[idx].id
    i3.command(f"[con_id={window_id}] focus")


def build_parser():
    parser = argparse.ArgumentParser(
        prog="sway-ws",
        description="Manage Sway workspaces across ordered outputs.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    p_daemon = subparsers.add_parser("daemon", help="run the workspace daemon")
    p_daemon.set_defaults(handler=lambda i3, args: run_daemon(i3))

    p_scratchpad = subparsers.add_parser("scratch", help="show app in a center of screen and back")
    p_scratchpad.add_argument("target")
    p_scratchpad.add_argument("launch_args", nargs=argparse.REMAINDER)
    p_scratchpad.set_defaults(handler=lambda i3, args: toggle_scratchpad(i3, args.target, args.launch_args))

    p_pad = subparsers.add_parser("fuzzel-menu", help="show active app list and focus")
    p_pad.set_defaults(handler=lambda i3, args: fuzzel_menu(i3))

    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    i3 = Connection()
    args.handler(i3, args)


if __name__ == "__main__":
    main()
