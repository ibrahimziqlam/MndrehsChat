import ctypes
import http.server
import json
import mimetypes
import os
import shutil
import socketserver
import subprocess
import sys
import tempfile
import threading
import time
import winreg
from pathlib import Path
from urllib.parse import urlparse

import webview

RUN_KEY_PATH = r"Software\Microsoft\Windows\CurrentVersion\Run"
RUN_VALUE_NAME = "MndrehsChat"


def resource_path(rel: str) -> Path:
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    return base / rel


def get_screen_size() -> tuple[int, int]:
    try:
        u = ctypes.windll.user32
        w = int(u.GetSystemMetrics(0))
        h = int(u.GetSystemMetrics(1))
        if w > 0 and h > 0:
            return w, h
    except Exception:
        pass
    return 1920, 1080


def _write_status(status_path: Path, done: bool = False, error: str | None = None) -> None:
    status_path.write_text(json.dumps({"done": done, "error": error}), encoding="utf-8")


def execute_uninstall_job(job: dict) -> None:
    status_path = Path(job["status_path"])
    try:
        install_dir = Path(job["install_dir"]).resolve()
        desktop_dir = Path(job["desktop_dir"]).resolve()
        appdata_dir = Path(job["appdata_dir"]).resolve()
        self_exe = Path(job.get("self_exe") or "")

        subprocess.run(
            ["taskkill", "/F", "/IM", "MndrehsChat.exe"],
            creationflags=subprocess.CREATE_NO_WINDOW,
            check=False,
        )

        (desktop_dir / "Mndreh'sChat.lnk").unlink(missing_ok=True)
        sm_root = appdata_dir / "Microsoft" / "Windows" / "Start Menu" / "Programs"
        (sm_root / "Mndreh'sChat.lnk").unlink(missing_ok=True)
        sm_folder = sm_root / "Mndreh'sChat"
        if sm_folder.exists():
            shutil.rmtree(sm_folder, ignore_errors=True)

        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY_PATH, 0, winreg.KEY_SET_VALUE) as key:
                winreg.DeleteValue(key, RUN_VALUE_NAME)
        except OSError:
            pass

        cfg_dir = appdata_dir / "MndrehsChat"
        if cfg_dir.exists():
            shutil.rmtree(cfg_dir, ignore_errors=True)

        for fname in ("MndrehsChat.exe", "config.json", "app.ico", "mndrehs_orange.ico"):
            (install_dir / fname).unlink(missing_ok=True)
        internal_dir = install_dir / "_internal"
        if internal_dir.exists():
            shutil.rmtree(internal_dir, ignore_errors=True)

        _write_status(status_path, done=True)

        if self_exe.is_file() and getattr(sys, "frozen", False):
            subprocess.Popen(
                ["cmd", "/c", f'ping 127.0.0.1 -n 3 >nul & del /f /q "{self_exe}" & rmdir "{install_dir}"'],
                creationflags=subprocess.CREATE_NO_WINDOW,
            )
    except Exception as exc:
        _write_status(status_path, done=False, error=str(exc))


def is_dir_writable(path: Path) -> bool:
    try:
        test_file = path / f".mndrehs_un_{os.getpid()}"
        with open(test_file, "wb"):
            pass
        test_file.unlink(missing_ok=True)
        return True
    except OSError:
        return False


def main() -> None:
    if len(sys.argv) >= 3 and sys.argv[1] == "--uninstall-worker":
        job = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
        execute_uninstall_job(job)
        return

    install_dir = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent
    temp_dir = Path(tempfile.mkdtemp(prefix="mndrehs_uninst_"))
    status_path = temp_dir / "status.json"
    _write_status(status_path, done=False)
    shutdown_event = threading.Event()
    win_holder: dict[str, webview.Window | None] = {"win": None}

    html_path = resource_path("static/uninstall.html")
    if not html_path.is_file():
        html_path = Path(__file__).resolve().parent / "static" / "uninstall.html"
    fonts_dir = resource_path("fonts")
    if not fonts_dir.is_dir():
        fonts_dir = Path(__file__).resolve().parent / "static" / "fonts"
    ico_path = resource_path("app.ico")
    if not ico_path.is_file():
        ico_path = Path(__file__).resolve().parent / "static" / "app.ico"
    orange_logo = resource_path("static/orange-logo.png")
    if not orange_logo.is_file():
        orange_logo = Path(__file__).resolve().parent / "static" / "orange-logo.png"

    def destroy_window() -> None:
        win = win_holder.get("win")
        if win is not None:
            try:
                win.destroy()
            except Exception:
                pass

    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, format, *args):
            pass

        def _send_json(self, obj: dict, code: int = 200) -> None:
            raw = json.dumps(obj).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def do_GET(self):
            p = urlparse(self.path).path
            if p == "/":
                raw = html_path.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)
                return
            if p == "/orange-logo.png":
                if orange_logo.is_file():
                    raw = orange_logo.read_bytes()
                    self.send_response(200)
                    self.send_header("Content-Type", "image/png")
                    self.send_header("Content-Length", str(len(raw)))
                    self.end_headers()
                    self.wfile.write(raw)
                    return
            if p.startswith("/fonts/"):
                fp = fonts_dir / Path(p).name
                if fp.is_file():
                    raw = fp.read_bytes()
                    self.send_response(200)
                    self.send_header("Content-Type", mimetypes.guess_type(fp.name)[0] or "font/ttf")
                    self.send_header("Content-Length", str(len(raw)))
                    self.end_headers()
                    self.wfile.write(raw)
                    return
            if p == "/api/status":
                try:
                    data = json.loads(status_path.read_text(encoding="utf-8"))
                except Exception:
                    data = {"done": False, "error": None}
                self._send_json(data)
                return
            self.send_response(404)
            self.end_headers()

        def do_POST(self):
            p = urlparse(self.path).path
            if p == "/api/uninstall":
                job = {
                    "install_dir": str(install_dir),
                    "desktop_dir": os.path.join(os.environ.get("USERPROFILE", str(Path.home())), "Desktop"),
                    "appdata_dir": os.environ.get("APPDATA", str(Path.home())),
                    "status_path": str(status_path),
                    "self_exe": sys.executable if getattr(sys, "frozen", False) else "",
                }
                if is_dir_writable(install_dir):
                    threading.Thread(target=execute_uninstall_job, args=(job,), daemon=True).start()
                    self._send_json({"ok": True})
                else:
                    job_path = temp_dir / "job.json"
                    job_path.write_text(json.dumps(job), encoding="utf-8")
                    params = (
                        f'--uninstall-worker "{job_path}"'
                        if getattr(sys, "frozen", False)
                        else f'"{Path(__file__).resolve()}" --uninstall-worker "{job_path}"'
                    )
                    rc = ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, params, None, 0)
                    if rc <= 32:
                        self._send_json({"error": "Cancelled"}, code=403)
                    else:
                        self._send_json({"ok": True})
                return
            if p == "/api/close":
                self._send_json({"ok": True})
                shutdown_event.set()
                threading.Timer(0.1, destroy_window).start()
                return
            self.send_response(404)
            self.end_headers()

    class ReusableServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
        daemon_threads = True
        allow_reuse_address = True

    srv = ReusableServer(("127.0.0.1", 0), Handler)
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()

    w, h = 440, 280
    sw, sh = get_screen_size()
    cx = max(0, (sw - w) // 2)
    cy = max(0, (sh - h) // 2)

    wv2_dir = temp_dir / "wv2"
    wv2_dir.mkdir(parents=True, exist_ok=True)
    icon_arg = str(ico_path) if ico_path.is_file() else None

    win = webview.create_window(
        "Uninstall Mndreh'sChat",
        url=f"http://127.0.0.1:{port}",
        width=w,
        height=h,
        x=cx,
        y=cy,
        resizable=False,
        background_color="#f0f0f0",
        easy_drag=False,
    )
    win_holder["win"] = win

    try:
        webview.start(
            gui="edgechromium",
            private_mode=True,
            storage_path=str(wv2_dir),
            icon=icon_arg,
        )
    finally:
        shutdown_event.set()
        srv.shutdown()
        time.sleep(0.15)
        shutil.rmtree(temp_dir, ignore_errors=True)


if __name__ == "__main__":
    main()
