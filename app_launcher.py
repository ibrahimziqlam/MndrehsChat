import ctypes
import json
import os
import socket
import sys
import threading
import time
import urllib.request
from pathlib import Path

import pystray
import uvicorn
import webview
from PIL import Image

import server


def get_screen_size() -> tuple[int, int]:
    try:
        user32 = ctypes.windll.user32
        w = int(user32.GetSystemMetrics(0))
        h = int(user32.GetSystemMetrics(1))
        if w > 0 and h > 0:
            return w, h
    except Exception:
        pass
    return 1920, 1080


def is_port_in_use(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.3)
        return s.connect_ex(("127.0.0.1", port)) == 0


def is_mndrehs_chat_running(port: int) -> bool:
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/info", timeout=0.6) as r:
            data = json.loads(r.read().decode("utf-8"))
            return data.get("app") == "Mndreh'sChat"
    except Exception:
        return False


def pick_port() -> tuple[int, bool]:
    base = server.DEFAULT_PORT
    for port in range(base, base + 20):
        if not is_port_in_use(port):
            return port, False
        if is_mndrehs_chat_running(port):
            return port, True
    return base, False


def focus_existing_window(port: int) -> None:
    try:
        req = urllib.request.Request(
            f"http://127.0.0.1:{port}/api/focus-window",
            data=b"{}",
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        urllib.request.urlopen(req, timeout=1.5).read()
    except Exception:
        pass


def open_downloads_folder() -> None:
    server.ensure_dirs()
    os.startfile(str(server.DOWNLOADS_DIR))


def fix_firewall(port: int) -> None:
    args = (
        f'advfirewall firewall add rule name="Mndreh\'sChat" '
        f"dir=in action=allow protocol=TCP localport={port}"
    )
    ctypes.windll.shell32.ShellExecuteW(None, "runas", "netsh", args, None, 0)


def main() -> None:
    start_hidden = "--background" in sys.argv
    port, already_running = pick_port()
    if already_running:
        if not start_hidden:
            focus_existing_window(port)
        return

    server.ACTIVE_PORT = port

    config = uvicorn.Config(
        server.app,
        host="0.0.0.0",
        port=port,
        log_config=None,
        ws_ping_interval=None,
        ws_ping_timeout=None,
        timeout_keep_alive=65,
    )
    uvi_server = uvicorn.Server(config)
    threading.Thread(target=uvi_server.run, daemon=True).start()

    for _ in range(80):
        if is_mndrehs_chat_running(port):
            break
        time.sleep(0.08)

    win_w, win_h = 1020, 740
    sw, sh = get_screen_size()
    cx = max(0, (sw - win_w) // 2)
    cy = max(0, (sh - win_h) // 2)

    wv2_dir = Path(os.environ.get("APPDATA", Path.home())) / "MndrehsChat" / "wv2"
    wv2_dir.mkdir(parents=True, exist_ok=True)

    ico_path = server.STATIC_DIR / "app.ico"
    icon_arg = str(ico_path) if ico_path.is_file() else None

    quitting = False

    win = webview.create_window(
        "Mndreh'sChat",
        url=f"http://127.0.0.1:{port}",
        width=win_w,
        height=win_h,
        x=cx,
        y=cy,
        min_size=(420, 520),
        hidden=start_hidden,
        background_color="#fff4e6",
        text_select=True,
        easy_drag=False,
    )

    def show_main_window() -> None:
        if win is None:
            return
        try:
            win.show()
            win.restore()
        except Exception:
            pass

    def on_closing(*_args):
        if quitting:
            return True
        try:
            win.hide()
        except Exception:
            pass
        return False

    win.events.closing += on_closing
    server.ON_FOCUS_WINDOW = show_main_window

    png_path = server.STATIC_DIR / "orange-logo.png"
    if not png_path.is_file():
        png_path = server.STATIC_DIR / "icon-192.png"
    icon_img = (
        Image.open(png_path).convert("RGBA")
        if png_path.is_file()
        else Image.new("RGBA", (64, 64), (255, 138, 0, 255))
    )

    tray_holder: dict[str, pystray.Icon | None] = {"icon": None}

    def on_quit(icon, _item) -> None:
        nonlocal quitting
        quitting = True
        uvi_server.should_exit = True
        try:
            icon.stop()
        except Exception:
            pass
        try:
            win.destroy()
        except Exception:
            pass

    menu = pystray.Menu(
        pystray.MenuItem("Open Mndreh'sChat", lambda _icon, _item: show_main_window(), default=True),
        pystray.MenuItem("Open Downloads Folder", lambda _icon, _item: open_downloads_folder()),
        pystray.MenuItem("Create Desktop Shortcut", lambda _icon, _item: server.create_desktop_shortcut()),
        pystray.MenuItem("Fix Firewall", lambda _icon, _item: fix_firewall(port)),
        pystray.Menu.SEPARATOR,
        pystray.MenuItem("Quit Mndreh'sChat", on_quit),
    )

    tray = pystray.Icon("MndrehsChat", icon_img, "Mndreh'sChat", menu=menu)
    tray_holder["icon"] = tray
    threading.Thread(target=tray.run, daemon=True).start()

    try:
        webview.start(
            gui="edgechromium",
            private_mode=False,
            storage_path=str(wv2_dir),
            icon=icon_arg,
        )
    finally:
        quitting = True
        uvi_server.should_exit = True
        t = tray_holder.get("icon")
        if t is not None:
            try:
                t.stop()
            except Exception:
                pass


if __name__ == "__main__":
    main()
