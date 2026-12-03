"""File-watching command bridge for the user's running Blender session (local files only, no network, not persistent).

Run once inside Blender (Scripting > Python console):
    exec(open(r"D:/shyammohan-dev/scripts/character/fb_bridge.py").read())

A timer then polls BRIDGE_DIR every 0.4 s. When `cmd.py` appears it is renamed to `cmd.py.last`, executed in a persistent
namespace on Blender's main thread, and the status plus captured stdout/stderr (or the traceback) are written to `out.txt`.
The client side is `scripts/character/fb_run.ps1`. The timer dies with the Blender session; call `fb_bridge_stop()` to end it earlier.
"""
import bpy
import io
import os
import sys
import time
import traceback

BRIDGE_DIR = r"D:\shyammohan-dev\assets\character\facebuilder\output\_bridge"
POLL_SECONDS = 0.4
HEARTBEAT_SECONDS = 2.0

os.makedirs(BRIDGE_DIR, exist_ok=True)
_state = bpy.app.driver_namespace
_namespace = _state.setdefault("fb_bridge_ns", {"bpy": bpy, "__name__": "fb_bridge_cmd"})
_last_beat = [0.0]


def _write(name, text):
    tmp = os.path.join(BRIDGE_DIR, name + ".tmp")
    with open(tmp, "w", encoding="utf-8") as handle:
        handle.write(text)
    os.replace(tmp, os.path.join(BRIDGE_DIR, name))


def _run_command(path):
    with open(path, encoding="utf-8") as handle:
        source = handle.read()
    os.replace(path, path + ".last")
    buffer = io.StringIO()
    saved = sys.stdout, sys.stderr
    sys.stdout = sys.stderr = buffer
    status = "ok"
    try:
        exec(compile(source, path, "exec"), _namespace)
    except BaseException:
        status = "error"
        traceback.print_exc()
    finally:
        sys.stdout, sys.stderr = saved
    _write("out.txt", status + "\n" + buffer.getvalue())


def _poll():
    command = os.path.join(BRIDGE_DIR, "cmd.py")
    if os.path.exists(command):
        _run_command(command)
    now = time.time()
    if now - _last_beat[0] >= HEARTBEAT_SECONDS:
        _last_beat[0] = now
        _write("alive.txt", "%s pid=%d file=%s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), os.getpid(), bpy.data.filepath))
    return POLL_SECONDS


def fb_bridge_stop():
    old = _state.pop("fb_bridge_poll", None)
    if old is not None and bpy.app.timers.is_registered(old):
        bpy.app.timers.unregister(old)


fb_bridge_stop()
_state["fb_bridge_poll"] = _poll
bpy.app.timers.register(_poll, first_interval=0.2, persistent=False)
print("fb_bridge: watching", BRIDGE_DIR)
