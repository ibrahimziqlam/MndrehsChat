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
import zipfile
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


def browse_folder_fallback(initial: str) -> str:
    safe_init = (initial or str(Path.home())).replace("'", "''")
    ps = (
        "Add-Type -AssemblyName System.Windows.Forms;"
        "$d = New-Object System.Windows.Forms.FolderBrowserDialog;"
        f"$d.SelectedPath = '{safe_init}';"
        "$d.Description = 'Choose a folder for Mndreh''sChat';"
        "if ($d.ShowDialog() -eq [System.Windows.Forms.DialogResult]::OK) { Write-Output $d.SelectedPath }"
    )
    res = subprocess.run(
        ["powershell", "-NoProfile", "-STA", "-Command", ps],
        capture_output=True,
        text=True,
        creationflags=subprocess.CREATE_NO_WINDOW,
        check=False,
    )
    return (res.stdout or "").strip()


def create_shortcut(target: Path, shortcut_path: Path, working_dir: Path, icon_path: Path | None = None) -> None:
    shortcut_path.parent.mkdir(parents=True, exist_ok=True)
    ps = (
        "$s=(New-Object -COM WScript.Shell).CreateShortcut('{sc}');"
        "$s.TargetPath='{tgt}';"
        "$s.WorkingDirectory='{wd}';"
    ).format(
        sc=str(shortcut_path).replace("'", "''"),
        tgt=str(target).replace("'", "''"),
        wd=str(working_dir).replace("'", "''"),
    )
    if icon_path and icon_path.exists():
        ps += "$s.IconLocation='{ico},0';".format(ico=str(icon_path).replace("'", "''"))
    ps += "$s.Save()"
    subprocess.run(
        ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps],
        creationflags=subprocess.CREATE_NO_WINDOW,
        check=False,
    )


def add_firewall_rule(port: int = 8000) -> None:
    try:
        subprocess.run(
            [
                "netsh", "advfirewall", "firewall", "add", "rule",
                "name=Mndreh'sChat", "dir=in", "action=allow",
                "protocol=TCP", f"localport={port}",
            ],
            creationflags=subprocess.CREATE_NO_WINDOW,
            check=False,
        )
    except Exception:
        pass


def set_autostart(exe_path: Path, enabled: bool) -> None:
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY_PATH, 0, winreg.KEY_SET_VALUE) as key:
            if enabled:
                winreg.SetValueEx(key, RUN_VALUE_NAME, 0, winreg.REG_SZ, f'"{exe_path}" --background')
            else:
                try:
                    winreg.DeleteValue(key, RUN_VALUE_NAME)
                except FileNotFoundError:
                    pass
    except OSError:
        pass


def _write_status(status_path: Path, pct: int, label: str, done: bool = False, error: str | None = None) -> None:
    status_path.write_text(
        json.dumps({"pct": pct, "label": label, "done": done, "error": error}, ensure_ascii=False),
        encoding="utf-8",
    )


def execute_install_job(job: dict) -> None:
    status_path = Path(job["status_path"])
    try:
        install_dir = Path(job["install_dir"]).resolve()
        save_dir = Path(job["save_dir"]).resolve()
        appdata_dir = Path(job["appdata_dir"]).resolve()
        desktop_dir = Path(job["desktop_dir"]).resolve()
        startmenu_dir = Path(job["startmenu_dir"]).resolve()
        make_desktop = bool(job.get("make_desktop", True))
        autostart = bool(job.get("autostart", False))
        app_zip = Path(job["app_zip"])
        uninst_exe = Path(job["uninst_exe"])
        ico_path = Path(job["ico_path"])

        _write_status(status_path, 15, "Creating folders...")
        install_dir.mkdir(parents=True, exist_ok=True)
        for sub in ("Photos", "Videos", "Files"):
            (save_dir / "downloads" / sub).mkdir(parents=True, exist_ok=True)
        (save_dir / "data").mkdir(parents=True, exist_ok=True)

        _write_status(status_path, 35, "Extracting Mndreh'sChat...")
        if app_zip.is_file():
            with zipfile.ZipFile(app_zip, "r") as zf:
                zf.extractall(install_dir)

        dst_exe = install_dir / "MndrehsChat.exe"
        dst_uninst = install_dir / "Uninstall_MndrehsChat.exe"
        if uninst_exe.is_file():
            shutil.copy2(uninst_exe, dst_uninst)

        dst_ico = install_dir / "mndrehs_orange.ico"
        (install_dir / "app.ico").unlink(missing_ok=True)
        if ico_path.is_file():
            shutil.copy2(ico_path, dst_ico)

        _write_status(status_path, 70, "Saving configuration...")
        cfg_path = appdata_dir / "MndrehsChat" / "config.json"
        cfg_path.parent.mkdir(parents=True, exist_ok=True)
        cfg_path.write_text(
            json.dumps(
                {
                    "save_dir": str(save_dir),
                    "theme": "light",
                    "accent": "#ff8a00",
                    "pc_name": "Windows",
                    "organize_folders": True,
                    "convert_heic": False,
                },
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )

        _write_status(status_path, 85, "Configuring firewall & shortcuts...")
        add_firewall_rule(8000)

        if make_desktop:
            create_shortcut(dst_exe, desktop_dir / "Mndreh'sChat.lnk", install_dir, dst_ico)

        sm_folder = startmenu_dir / "Mndreh'sChat"
        create_shortcut(dst_exe, sm_folder / "Mndreh'sChat.lnk", install_dir, dst_ico)
        if dst_uninst.is_file():
            create_shortcut(dst_uninst, sm_folder / "Uninstall Mndreh'sChat.lnk", install_dir, dst_ico)

        try:
            ctypes.windll.shell32.SHChangeNotify(0x08000000, 0x0000, None, None)
        except Exception:
            pass

        set_autostart(dst_exe, autostart)
        _write_status(status_path, 100, "Complete!", done=True)
    except Exception as exc:
        _write_status(status_path, 0, "Failed", done=False, error=str(exc))


def is_dir_writable(path: Path) -> bool:
    probe = path
    while not probe.exists() and probe.parent != probe:
        probe = probe.parent
    try:
        test_file = probe / f".mndrehs_probe_{os.getpid()}"
        with open(test_file, "wb"):
            pass
        test_file.unlink(missing_ok=True)
        return True
    except OSError:
        return False


def main() -> None:
    if len(sys.argv) >= 3 and sys.argv[1] == "--install-worker":
        job = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
        execute_install_job(job)
        return

    serve_port = 0
    if len(sys.argv) >= 3 and sys.argv[1] == "--serve-port":
        serve_port = int(sys.argv[2])

    temp_dir = Path(tempfile.mkdtemp(prefix="mndrehs_setup_"))
    status_path = temp_dir / "status.json"
    _write_status(status_path, 0, "Ready")
    shutdown_event = threading.Event()
    win_holder: dict[str, webview.Window | None] = {"win": None}

    setup_html = resource_path("static/setup.html")
    if not setup_html.is_file():
        setup_html = Path(__file__).resolve().parent / "static" / "setup.html"
    fonts_dir = resource_path("fonts")
    if not fonts_dir.is_dir():
        fonts_dir = Path(__file__).resolve().parent / "static" / "fonts"

    app_zip = resource_path("MndrehsChat_app.zip")
    if not app_zip.is_file():
        app_zip = Path(__file__).resolve().parent / "build" / "MndrehsChat_app.zip"
    uninst_exe = resource_path("Uninstall_MndrehsChat.exe")
    if not uninst_exe.is_file():
        uninst_exe = Path(__file__).resolve().parent / "dist" / "Uninstall_MndrehsChat.exe"
    ico_path = resource_path("app.ico")
    if not ico_path.is_file():
        ico_path = Path(__file__).resolve().parent / "static" / "app.ico"
    orange_logo = resource_path("static/orange-logo.png")
    if not orange_logo.is_file():
        orange_logo = Path(__file__).resolve().parent / "static" / "orange-logo.png"

    def pick_folder(initial: str) -> str:
        win = win_holder.get("win")
        init_dir = initial if initial and Path(initial).exists() else str(Path.home())
        if win is not None:
            try:
                res = win.create_file_dialog(webview.FileDialog.FOLDER, directory=init_dir)
                if res and len(res) > 0:
                    return str(res[0])
                return ""
            except Exception:
                pass
        return browse_folder_fallback(init_dir)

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
            raw = json.dumps(obj, ensure_ascii=False).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def do_GET(self):
            p = urlparse(self.path).path
            if p == "/":
                raw = setup_html.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Cache-Control", "no-store")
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
            if p == "/api/defaults":
                default_install = Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "Mndreh'sChat"
                default_save = Path.home() / "Documents" / "Mndreh'sChat"
                self._send_json({"install_dir": str(default_install), "save_dir": str(default_save)})
                return
            if p == "/api/status":
                try:
                    data = json.loads(status_path.read_text(encoding="utf-8"))
                except Exception:
                    data = {"pct": 0, "label": "Working...", "done": False, "error": None}
                self._send_json(data)
                return
            self.send_response(404)
            self.end_headers()

        def do_POST(self):
            p = urlparse(self.path).path
            length = int(self.headers.get("Content-Length") or "0")
            body = json.loads(self.rfile.read(length).decode("utf-8")) if length > 0 else {}
            if p == "/api/browse":
                picked = pick_folder(str(body.get("initial") or ""))
                self._send_json({"path": picked})
                return
            if p == "/api/install":
                install_dir = Path(str(body.get("install_dir") or "").strip()).resolve()
                job = {
                    "install_dir": str(install_dir),
                    "save_dir": str(body.get("save_dir") or "").strip(),
                    "appdata_dir": os.environ.get("APPDATA", str(Path.home())),
                    "desktop_dir": os.path.join(os.environ.get("USERPROFILE", str(Path.home())), "Desktop"),
                    "startmenu_dir": os.path.join(
                        os.environ.get("APPDATA", str(Path.home())),
                        "Microsoft",
                        "Windows",
                        "Start Menu",
                        "Programs",
                    ),
                    "make_desktop": bool(body.get("make_desktop", True)),
                    "autostart": bool(body.get("autostart", False)),
                    "status_path": str(status_path),
                    "app_zip": str(app_zip),
                    "uninst_exe": str(uninst_exe),
                    "ico_path": str(ico_path),
                }
                if is_dir_writable(install_dir):
                    threading.Thread(target=execute_install_job, args=(job,), daemon=True).start()
                    self._send_json({"ok": True})
                else:
                    job_path = temp_dir / "job.json"
                    job_path.write_text(json.dumps(job, ensure_ascii=False), encoding="utf-8")
                    if getattr(sys, "frozen", False):
                        exe = sys.executable
                        params = f'--install-worker "{job_path}"'
                    else:
                        exe = sys.executable
                        params = f'"{Path(__file__).resolve()}" --install-worker "{job_path}"'
                    rc = ctypes.windll.shell32.ShellExecuteW(None, "runas", exe, params, None, 0)
                    if rc <= 32:
                        self._send_json({"error": "Administrator permission was cancelled."}, code=403)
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

    srv = ReusableServer(("127.0.0.1", serve_port), Handler)
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()

    if serve_port > 0:
        try:
            while not shutdown_event.is_set():
                time.sleep(0.2)
        except KeyboardInterrupt:
            pass
        srv.shutdown()
        shutil.rmtree(temp_dir, ignore_errors=True)
        return

    w, h = 540, 440
    sw, sh = get_screen_size()
    cx = max(0, (sw - w) // 2)
    cy = max(0, (sh - h) // 2)

    wv2_dir = temp_dir / "wv2"
    wv2_dir.mkdir(parents=True, exist_ok=True)
    icon_arg = str(ico_path) if ico_path.is_file() else None

    win = webview.create_window(
        "Mndreh'sChat Setup",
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
