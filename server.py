import asyncio
import base64
import ctypes
import hashlib
import io
import json
import mimetypes
import os
import re
import shutil
import socket
import sqlite3
import subprocess
import sys
import threading
import uuid
import winreg
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import quote, unquote

import aiofiles
import qrcode
from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from PIL import Image
from starlette.background import BackgroundTask

try:
    import pillow_heif

    pillow_heif.register_heif_opener()
    HEIF_SUPPORTED = True
except Exception:
    HEIF_SUPPORTED = False

if getattr(sys, "frozen", False):
    BASE_DIR = Path(sys.executable).resolve().parent
    BUNDLE_DIR = Path(getattr(sys, "_MEIPASS", BASE_DIR))
else:
    BASE_DIR = Path(__file__).resolve().parent
    BUNDLE_DIR = BASE_DIR

APPDATA_CONFIG_DIR = Path(os.environ.get("APPDATA", Path.home())) / "MndrehsChat"
CONFIG_PATH = APPDATA_CONFIG_DIR / "config.json"
LEGACY_CONFIG_PATH = BASE_DIR / "config.json"
RUN_KEY_PATH = r"Software\Microsoft\Windows\CurrentVersion\Run"
RUN_VALUE_NAME = "MndrehsChat"


def _default_save_dir() -> Path:
    base_str = str(BASE_DIR).lower()
    if getattr(sys, "frozen", False) and ("program files" in base_str or "windows" in base_str):
        return Path.home() / "Documents" / "Mndreh'sChat"
    return BASE_DIR


def load_config() -> dict[str, Any]:
    defaults: dict[str, Any] = {
        "save_dir": str(_default_save_dir()),
        "theme": "light",
        "accent": "#ff8a00",
        "pc_name": "Windows",
        "organize_folders": True,
        "convert_heic": False,
    }
    for path in (CONFIG_PATH, LEGACY_CONFIG_PATH):
        if path.exists():
            try:
                raw = json.loads(path.read_text(encoding="utf-8"))
                if isinstance(raw, dict):
                    for key in ("save_dir", "theme", "accent", "pc_name"):
                        val = raw.get(key)
                        if isinstance(val, str) and val.strip():
                            defaults[key] = val.strip()
                    for bkey in ("convert_heic",):
                        if isinstance(raw.get(bkey), bool):
                            defaults[bkey] = raw[bkey]
                break
            except Exception:
                pass
    defaults["organize_folders"] = True
    if defaults["theme"] not in ("light", "dark"):
        defaults["theme"] = "light"
    return defaults


APP_CONFIG = load_config()
SAVE_DIR = Path(APP_CONFIG["save_dir"])
DOWNLOADS_DIR = SAVE_DIR / "downloads"
DATA_DIR = SAVE_DIR / "data"
INBOX_DIR = DATA_DIR / "inbox"
PREVIEWS_DIR = DATA_DIR / "previews"
THUMBS_DIR = DATA_DIR / "thumbs"
TMP_UPLOADS_DIR = DATA_DIR / "tmp_uploads"
TMP_ZIPS_DIR = DATA_DIR / "tmp_zips"
STATIC_DIR = BUNDLE_DIR / "static"
DB_PATH = DATA_DIR / "chat.db"

DEFAULT_PORT = int(os.environ.get("CHAT_PORT", "8000"))
ACTIVE_PORT = DEFAULT_PORT

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".heic", ".heif", ".bmp", ".svg"}
HEIC_EXTS = {".heic", ".heif"}
VIDEO_EXTS = {".mp4", ".mov", ".m4v", ".webm", ".avi", ".mkv", ".3gp"}
SUBFOLDER_MAP = {"image": "Photos", "video": "Videos", "file": "Files"}
HEX_RE = re.compile(r"^[0-9a-f]{32}$")
CHUNK_BUFFER = 4 * 1024 * 1024

_path_lock = threading.Lock()
_upload_locks_guard = threading.Lock()
_upload_locks: dict[str, threading.Lock] = {}


def _get_upload_lock(upload_id: str) -> threading.Lock:
    with _upload_locks_guard:
        lock = _upload_locks.get(upload_id)
        if lock is None:
            lock = threading.Lock()
            _upload_locks[upload_id] = lock
        return lock


def _drop_upload_lock(upload_id: str) -> None:
    with _upload_locks_guard:
        _upload_locks.pop(upload_id, None)


def apply_paths_from_config(cfg: dict[str, Any]) -> None:
    global APP_CONFIG, SAVE_DIR, DOWNLOADS_DIR, DATA_DIR, INBOX_DIR, PREVIEWS_DIR, THUMBS_DIR, TMP_UPLOADS_DIR, TMP_ZIPS_DIR, DB_PATH
    APP_CONFIG = dict(cfg)
    SAVE_DIR = Path(cfg["save_dir"])
    DOWNLOADS_DIR = SAVE_DIR / "downloads"
    DATA_DIR = SAVE_DIR / "data"
    INBOX_DIR = DATA_DIR / "inbox"
    PREVIEWS_DIR = DATA_DIR / "previews"
    THUMBS_DIR = DATA_DIR / "thumbs"
    TMP_UPLOADS_DIR = DATA_DIR / "tmp_uploads"
    TMP_ZIPS_DIR = DATA_DIR / "tmp_zips"
    DB_PATH = DATA_DIR / "chat.db"


def save_config(new_cfg: dict[str, Any]) -> dict[str, Any]:
    merged = load_config()
    for key in ("save_dir", "theme", "accent", "pc_name"):
        if key in new_cfg and isinstance(new_cfg[key], str) and new_cfg[key].strip():
            merged[key] = new_cfg[key].strip()
    for bkey in ("convert_heic",):
        if bkey in new_cfg and isinstance(new_cfg[bkey], bool):
            merged[bkey] = new_cfg[bkey]
    merged["organize_folders"] = True
    if merged["theme"] not in ("light", "dark"):
        merged["theme"] = "light"
    CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    CONFIG_PATH.write_text(json.dumps(merged, ensure_ascii=False, indent=2), encoding="utf-8")
    apply_paths_from_config(merged)
    init_db()
    return merged


def ensure_dirs() -> None:
    DOWNLOADS_DIR.mkdir(parents=True, exist_ok=True)
    for sub in ("Photos", "Videos", "Files"):
        (DOWNLOADS_DIR / sub).mkdir(parents=True, exist_ok=True)
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    INBOX_DIR.mkdir(parents=True, exist_ok=True)
    for sub in ("Photos", "Videos", "Files"):
        (INBOX_DIR / sub).mkdir(parents=True, exist_ok=True)
    PREVIEWS_DIR.mkdir(parents=True, exist_ok=True)
    THUMBS_DIR.mkdir(parents=True, exist_ok=True)
    TMP_UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
    TMP_ZIPS_DIR.mkdir(parents=True, exist_ok=True)
    STATIC_DIR.mkdir(parents=True, exist_ok=True)


def get_db() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, timeout=15)
    conn.row_factory = sqlite3.Row
    return conn


def cleanup_stale_temp_files() -> None:
    import time

    cutoff = time.time() - (6 * 3600)
    try:
        for p in DOWNLOADS_DIR.rglob("*.part"):
            try:
                if p.is_file() and p.stat().st_mtime < cutoff:
                    p.unlink(missing_ok=True)
            except OSError:
                pass
        for p in TMP_UPLOADS_DIR.glob("*.json"):
            try:
                if p.is_file() and p.stat().st_mtime < cutoff:
                    p.unlink(missing_ok=True)
            except OSError:
                pass
        for p in TMP_ZIPS_DIR.glob("*.zip"):
            try:
                p.unlink(missing_ok=True)
            except OSError:
                pass
    except OSError:
        pass


def init_db() -> None:
    ensure_dirs()
    cleanup_stale_temp_files()
    with get_db() as conn:
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA synchronous=NORMAL;")
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sender TEXT NOT NULL,
                msg_type TEXT NOT NULL,
                content TEXT,
                file_name TEXT,
                original_name TEXT,
                file_size INTEGER,
                mime_type TEXT,
                batch_id TEXT,
                created_at TEXT NOT NULL
            )
            """
        )
        cols = {r["name"] for r in conn.execute("PRAGMA table_info(messages)").fetchall()}
        if "batch_id" not in cols:
            conn.execute("ALTER TABLE messages ADD COLUMN batch_id TEXT")
        if "saved_to_downloads" not in cols:
            conn.execute("ALTER TABLE messages ADD COLUMN saved_to_downloads INTEGER NOT NULL DEFAULT 0")
        if "saved_path" not in cols:
            conn.execute("ALTER TABLE messages ADD COLUMN saved_path TEXT")
        conn.commit()


def is_safe_child(base: Path, target: Path) -> bool:
    base_res = base.resolve()
    target_res = target.resolve()
    return target_res == base_res or base_res in target_res.parents


def is_localhost(request: Request) -> bool:
    host = request.client.host if request.client else ""
    return host in ("127.0.0.1", "::1", "localhost")


def is_autostart_enabled() -> bool:
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY_PATH, 0, winreg.KEY_READ) as key:
            winreg.QueryValueEx(key, RUN_VALUE_NAME)
            return True
    except OSError:
        return False


def resolve_stored_file(rel: str | None) -> Path | None:
    if not rel:
        return None
    cleaned = str(rel).replace("\\", "/").lstrip("/")
    for root in (INBOX_DIR, DOWNLOADS_DIR):
        fp = (root / cleaned).resolve()
        if is_safe_child(root, fp) and fp.is_file():
            return fp
    return None


def unique_inbox_path(filename: str, msg_type: str = "file", reserve: bool = True) -> tuple[Path, str]:
    safe_name = sanitize_filename(filename)
    sub = SUBFOLDER_MAP.get(msg_type, "Files")
    folder = INBOX_DIR / sub
    rel_prefix = f"{sub}/"
    folder.mkdir(parents=True, exist_ok=True)
    stem = Path(safe_name).stem
    suffix = Path(safe_name).suffix

    with _path_lock:
        counter = 0
        while True:
            name = safe_name if counter == 0 else f"{stem}_{counter}{suffix}"
            candidate = folder / name
            if not candidate.exists():
                if reserve:
                    try:
                        with open(candidate, "xb"):
                            pass
                    except FileExistsError:
                        counter += 1
                        continue
                return candidate, f"{rel_prefix}{candidate.name}"
            counter += 1


def _save_message_file_to_downloads(msg_id: int) -> tuple[dict[str, Any] | None, str | None]:
    if not DB_PATH.exists():
        init_db()
    with get_db() as conn:
        row = conn.execute("SELECT * FROM messages WHERE id = ?", (msg_id,)).fetchone()
    if not row:
        return None, None
    rel = row["file_name"]
    if not rel:
        return None, None

    if row["saved_to_downloads"] and row["saved_path"]:
        existing = (DOWNLOADS_DIR / str(row["saved_path"])).resolve()
        if is_safe_child(DOWNLOADS_DIR, existing) and existing.is_file():
            return row_to_dict(row), str(row["saved_path"])

    src = resolve_stored_file(rel)
    if not src:
        return None, None

    orig_name = row["original_name"] or src.name
    msg_type = row["msg_type"] or detect_msg_type(orig_name, row["mime_type"])
    dst_path, dst_rel = unique_download_path(orig_name, msg_type, reserve=False)
    shutil.copy2(src, dst_path)

    with get_db() as conn:
        conn.execute(
            "UPDATE messages SET saved_to_downloads = 1, saved_path = ? WHERE id = ?",
            (dst_rel, msg_id),
        )
        conn.commit()
        updated = conn.execute("SELECT * FROM messages WHERE id = ?", (msg_id,)).fetchone()
    return row_to_dict(updated), dst_rel


def set_autostart(enabled: bool) -> None:
    exe = Path(sys.executable).resolve() if getattr(sys, "frozen", False) else Path(__file__).resolve().parent / "app_launcher.py"
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY_PATH, 0, winreg.KEY_SET_VALUE) as key:
            if enabled:
                winreg.SetValueEx(key, RUN_VALUE_NAME, 0, winreg.REG_SZ, f'"{exe}" --background')
            else:
                try:
                    winreg.DeleteValue(key, RUN_VALUE_NAME)
                except FileNotFoundError:
                    pass
    except OSError:
        pass


def create_desktop_shortcut() -> Path:
    exe = Path(sys.executable).resolve() if getattr(sys, "frozen", False) else Path(__file__).resolve().parent / "app_launcher.py"
    desktop_lnk = Path(os.path.join(os.environ["USERPROFILE"], "Desktop")) / "Mndreh'sChat.lnk"
    icon_path = exe.parent / "mndrehs_orange.ico"
    if not icon_path.exists():
        icon_path = exe.parent / "app.ico"
    if not icon_path.exists():
        icon_path = STATIC_DIR / "app.ico"
    icon_target = icon_path if icon_path.exists() else exe

    ps = (
        "$s=(New-Object -COM WScript.Shell).CreateShortcut('{sc}');"
        "$s.TargetPath='{tgt}';"
        "$s.WorkingDirectory='{wd}';"
        "$s.IconLocation='{ico},0';"
        "$s.Save()"
    ).format(
        sc=str(desktop_lnk).replace("'", "''"),
        tgt=str(exe).replace("'", "''"),
        wd=str(exe.parent).replace("'", "''"),
        ico=str(icon_target).replace("'", "''"),
    )
    subprocess.run(
        ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps],
        creationflags=subprocess.CREATE_NO_WINDOW,
        check=False,
    )
    try:
        ctypes.windll.shell32.SHChangeNotify(0x08000000, 0x0000, None, None)
    except Exception:
        pass
    return desktop_lnk


def row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
    d = dict(row)
    d["saved_to_downloads"] = bool(d.get("saved_to_downloads"))
    d["saved_path"] = d.get("saved_path") or None
    if d.get("file_name"):
        rel = str(d["file_name"]).replace("\\", "/").lstrip("/")
        encoded = quote(rel, safe="/")
        d["file_url"] = f"/downloads/{encoded}"
        ext = Path(rel).suffix.lower()
        if ext in HEIC_EXTS:
            d["preview_url"] = f"/api/preview/{encoded}"
        else:
            d["preview_url"] = d["file_url"]
        if d.get("msg_type") == "image":
            d["thumb_url"] = f"/api/thumb/{encoded}"
        else:
            d["thumb_url"] = None
    else:
        d["file_url"] = None
        d["preview_url"] = None
        d["thumb_url"] = None
    return d


def get_messages(limit: int = 400, after_id: int | None = None) -> list[dict[str, Any]]:
    if not DB_PATH.exists():
        init_db()
    with get_db() as conn:
        if after_id is not None:
            rows = conn.execute(
                "SELECT * FROM messages WHERE id > ? ORDER BY id ASC LIMIT ?",
                (after_id, limit),
            ).fetchall()
            return [row_to_dict(r) for r in rows]
        rows = conn.execute(
            "SELECT * FROM messages ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()
    return [row_to_dict(r) for r in reversed(rows)]


def insert_message(
    sender: str,
    msg_type: str,
    content: str | None = None,
    file_name: str | None = None,
    original_name: str | None = None,
    file_size: int | None = None,
    mime_type: str | None = None,
    batch_id: str | None = None,
) -> dict[str, Any]:
    if not DB_PATH.exists():
        init_db()
    created_at = datetime.now(timezone.utc).isoformat()
    cleaned_batch = (batch_id or "").strip()[:64] or None
    with get_db() as conn:
        cur = conn.execute(
            """
            INSERT INTO messages (sender, msg_type, content, file_name, original_name, file_size, mime_type, batch_id, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (sender, msg_type, content, file_name, original_name, file_size, mime_type, cleaned_batch, created_at),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM messages WHERE id = ?", (cur.lastrowid,)).fetchone()
    return row_to_dict(row)


def sanitize_filename(name: str) -> str:
    base = Path(name).name.strip()
    base = re.sub(r'[\\/:*?"<>|\x00-\x1f]', "_", base)
    if not base:
        return "file"
    p = Path(base)
    ext = p.suffix[:16]
    stem = p.stem[:110].strip(" .") or "file"
    return f"{stem}{ext}"


def detect_msg_type(filename: str, mime_type: str | None) -> str:
    ext = Path(filename).suffix.lower()
    if (mime_type and mime_type.startswith("image/")) or ext in IMAGE_EXTS:
        return "image"
    if (mime_type and mime_type.startswith("video/")) or ext in VIDEO_EXTS:
        return "video"
    return "file"


def unique_download_path(filename: str, msg_type: str = "file", reserve: bool = True) -> tuple[Path, str]:
    safe_name = sanitize_filename(filename)
    sub = SUBFOLDER_MAP.get(msg_type, "Files")
    folder = DOWNLOADS_DIR / sub
    rel_prefix = f"{sub}/"
    folder.mkdir(parents=True, exist_ok=True)
    stem = Path(safe_name).stem
    suffix = Path(safe_name).suffix

    with _path_lock:
        counter = 0
        while True:
            name = safe_name if counter == 0 else f"{stem}_{counter}{suffix}"
            candidate = folder / name
            if not candidate.exists():
                if reserve:
                    try:
                        with open(candidate, "xb"):
                            pass
                    except FileExistsError:
                        counter += 1
                        continue
                return candidate, f"{rel_prefix}{candidate.name}"
            counter += 1


def _is_virtual_ip(ip: str) -> bool:
    if ip.startswith(("127.", "169.254.", "100.64.")):
        return True
    parts = ip.split(".")
    if len(parts) == 4 and parts[0] == "172":
        try:
            second = int(parts[1])
            if 16 <= second <= 31:
                return True
        except ValueError:
            pass
    return False


def get_lan_ip() -> str:
    udp_ip = ""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80))
            udp_ip = s.getsockname()[0]
            if udp_ip.startswith(("192.168.", "10.")):
                return udp_ip
    except OSError:
        pass

    preferred_192: list[str] = []
    preferred_10: list[str] = []
    others: list[str] = []
    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            ip = info[4][0]
            if ip.startswith("192.168.") and ip not in preferred_192:
                preferred_192.append(ip)
            elif ip.startswith("10.") and ip not in preferred_10:
                preferred_10.append(ip)
            elif not _is_virtual_ip(ip) and ip not in others:
                others.append(ip)
    except OSError:
        pass

    if preferred_192:
        return preferred_192[0]
    if preferred_10:
        return preferred_10[0]
    if udp_ip and not udp_ip.startswith("127."):
        return udp_ip
    if others:
        return others[0]
    return "127.0.0.1"


def _write_chunk_at_offset(part_path: Path, offset: int, data: bytes, upload_id: str) -> None:
    lock = _get_upload_lock(upload_id)
    with lock:
        part_path.parent.mkdir(parents=True, exist_ok=True)
        mode = "r+b" if part_path.exists() else "wb"
        with open(part_path, mode) as f:
            f.seek(offset)
            f.write(data)


def _generate_cached_jpeg(src: Path, dest: Path, max_dim: int, quality: int) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(src) as im:
        rgb = im.convert("RGB")
        rgb.thumbnail((max_dim, max_dim))
        rgb.save(dest, format="JPEG", quality=quality, optimize=True)


def _build_zip(rows: list[sqlite3.Row], zip_path: Path) -> int:
    added = 0
    seen_arc: set[str] = set()
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_STORED) as zf:
        for row in rows:
            rel = row["file_name"]
            if not rel:
                continue
            fp = resolve_stored_file(rel)
            if not fp:
                continue
            arc = str(rel).replace("\\", "/")
            if arc in seen_arc:
                continue
            seen_arc.add(arc)
            zf.write(fp, arcname=arc)
            added += 1
    return added


def _unlink_file(path: Path) -> None:
    try:
        path.unlink(missing_ok=True)
    except Exception:
        pass


def _browse_folder_dialog(initial_dir: str) -> str:
    safe_init = (initial_dir or str(Path.home())).replace("'", "''")
    ps = (
        "Add-Type -AssemblyName System.Windows.Forms;"
        "$d = New-Object System.Windows.Forms.FolderBrowserDialog;"
        f"$d.SelectedPath = '{safe_init}';"
        "$d.Description = 'Choose folder for Mndreh''sChat chats and downloads';"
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


class ConnectionManager:
    def __init__(self) -> None:
        self.clients: dict[WebSocket, dict[str, str]] = {}

    async def connect(self, websocket: WebSocket) -> None:
        await websocket.accept()
        self.clients[websocket] = {"id": uuid.uuid4().hex[:8], "device": "Device"}

    def disconnect(self, websocket: WebSocket) -> None:
        self.clients.pop(websocket, None)

    def set_device(self, websocket: WebSocket, device: str) -> None:
        if websocket in self.clients:
            cleaned = (device or "Device").strip()[:40] or "Device"
            self.clients[websocket]["device"] = cleaned

    def presence_payload(self) -> dict[str, Any]:
        devices = [meta["device"] for meta in self.clients.values()]
        return {"type": "presence", "devices": devices, "count": len(devices)}

    async def broadcast(self, payload: dict[str, Any], exclude: WebSocket | None = None) -> None:
        data = json.dumps(payload, ensure_ascii=False)
        stale: list[WebSocket] = []
        for ws in list(self.clients.keys()):
            if exclude is not None and ws is exclude:
                continue
            try:
                await ws.send_text(data)
            except Exception:
                stale.append(ws)
        for ws in stale:
            self.disconnect(ws)


init_db()
manager = ConnectionManager()
app = FastAPI(title="Mndreh'sChat")


@app.middleware("http")
async def add_no_cache_headers(request: Request, call_next):
    response = await call_next(request)
    path = request.url.path
    if path == "/" or path.startswith("/static/"):
        response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"
    return response


def make_qr_png_bytes(target: str) -> bytes:
    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=8,
        border=2,
    )
    qr.add_data(target)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white").convert("RGB")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


@app.get("/api/info")
async def api_info() -> JSONResponse:
    cfg = load_config()
    lan_ip = await asyncio.to_thread(get_lan_ip)
    hostname = socket.gethostname()
    lan_url = f"http://{lan_ip}:{ACTIVE_PORT}"
    qr_bytes = await asyncio.to_thread(make_qr_png_bytes, lan_url)
    qr_b64 = base64.b64encode(qr_bytes).decode("ascii")
    return JSONResponse(
        {
            "app": "Mndreh'sChat",
            "lan_ip": lan_ip,
            "hostname": hostname,
            "port": ACTIVE_PORT,
            "lan_url": lan_url,
            "local_url": f"http://{hostname}.local:{ACTIVE_PORT}",
            "downloads_dir": str(DOWNLOADS_DIR),
            "qr_data_url": f"data:image/png;base64,{qr_b64}",
            "default_theme": cfg["theme"],
            "default_accent": cfg["accent"],
            "default_pc_name": cfg["pc_name"],
            "organize_folders": cfg["organize_folders"],
            "heif_supported": HEIF_SUPPORTED,
        }
    )


@app.get("/api/qr")
async def api_qr(url: str | None = None) -> Response:
    target = url or f"http://{get_lan_ip()}:{ACTIVE_PORT}"
    data = await asyncio.to_thread(make_qr_png_bytes, target)
    return Response(content=data, media_type="image/png")


@app.get("/api/settings")
async def api_get_settings(request: Request) -> JSONResponse:
    if not is_localhost(request):
        raise HTTPException(status_code=403, detail="Local access only")
    cfg = load_config()
    cfg["autostart"] = is_autostart_enabled()
    cfg["downloads_dir"] = str(DOWNLOADS_DIR)
    return JSONResponse(cfg)


@app.post("/api/settings")
async def api_update_settings(request: Request, payload: dict[str, Any]) -> JSONResponse:
    if not is_localhost(request):
        raise HTTPException(status_code=403, detail="Local access only")
    updated = save_config(payload)
    if isinstance(payload.get("autostart"), bool):
        set_autostart(payload["autostart"])
    updated["autostart"] = is_autostart_enabled()
    updated["downloads_dir"] = str(DOWNLOADS_DIR)
    return JSONResponse(updated)


@app.post("/api/settings/browse-folder")
async def api_browse_folder(request: Request) -> JSONResponse:
    if not is_localhost(request):
        raise HTTPException(status_code=403, detail="Local access only")
    picked = await asyncio.to_thread(_browse_folder_dialog, str(SAVE_DIR))
    return JSONResponse({"path": picked})


@app.post("/api/settings/shortcut")
async def api_create_shortcut(request: Request) -> JSONResponse:
    if not is_localhost(request):
        raise HTTPException(status_code=403, detail="Local access only")
    lnk = await asyncio.to_thread(create_desktop_shortcut)
    return JSONResponse({"ok": True, "path": str(lnk)})


@app.post("/api/settings/firewall")
async def api_fix_firewall(request: Request) -> JSONResponse:
    if not is_localhost(request):
        raise HTTPException(status_code=403, detail="Local access only")
    args = (
        f'advfirewall firewall add rule name="Mndreh\'sChat" '
        f"dir=in action=allow protocol=TCP localport={ACTIVE_PORT}"
    )
    ctypes.windll.shell32.ShellExecuteW(None, "runas", "netsh", args, None, 0)
    return JSONResponse({"ok": True, "port": ACTIVE_PORT})


def _dir_stats(folder: Path) -> tuple[int, int]:
    total = 0
    count = 0
    if not folder.exists():
        return 0, 0
    for p in folder.rglob("*"):
        if p.is_file() and not p.name.endswith(".part"):
            try:
                total += p.stat().st_size
                count += 1
            except OSError:
                pass
    return total, count


def _clean_cache_dirs() -> int:
    freed = 0
    for folder in (THUMBS_DIR, PREVIEWS_DIR):
        if not folder.exists():
            continue
        for p in folder.rglob("*"):
            if p.is_file():
                try:
                    freed += p.stat().st_size
                    p.unlink(missing_ok=True)
                except OSError:
                    pass
    return freed


@app.get("/api/storage")
async def api_storage(request: Request) -> JSONResponse:
    if not is_localhost(request):
        raise HTTPException(status_code=403, detail="Local access only")
    dl_bytes, dl_count = await asyncio.to_thread(_dir_stats, DOWNLOADS_DIR)
    th_bytes, _ = await asyncio.to_thread(_dir_stats, THUMBS_DIR)
    pr_bytes, _ = await asyncio.to_thread(_dir_stats, PREVIEWS_DIR)
    return JSONResponse(
        {
            "downloads_bytes": dl_bytes,
            "downloads_count": dl_count,
            "cache_bytes": th_bytes + pr_bytes,
        }
    )


@app.post("/api/cache/clean")
async def api_cache_clean(request: Request) -> JSONResponse:
    if not is_localhost(request):
        raise HTTPException(status_code=403, detail="Local access only")
    freed = await asyncio.to_thread(_clean_cache_dirs)
    return JSONResponse({"ok": True, "freed_bytes": freed})


@app.get("/api/messages")
async def api_messages(limit: int = 400, after_id: int | None = None) -> JSONResponse:
    msgs = await asyncio.to_thread(get_messages, limit, after_id)
    return JSONResponse({"messages": msgs})


@app.post("/api/message")
async def api_send_message(payload: dict[str, Any]) -> JSONResponse:
    content = (payload.get("content") or "").strip()
    if not content:
        raise HTTPException(status_code=400, detail="Empty message")
    sender = (payload.get("sender") or "Device").strip() or "Device"
    msg = await asyncio.to_thread(insert_message, sender, "text", content)
    await manager.broadcast({"type": "new_message", "message": msg})
    return JSONResponse({"message": msg})


@app.post("/api/upload/raw")
async def api_upload_raw(request: Request) -> JSONResponse:
    ensure_dirs()
    raw_name = request.headers.get("x-file-name") or "file"
    original_name = unquote(raw_name).strip() or "file"
    sender = unquote(request.headers.get("x-sender") or "Device").strip() or "Device"
    caption = unquote(request.headers.get("x-caption") or "").strip()
    batch_id = unquote(request.headers.get("x-batch-id") or "").strip() or None
    mime_hint = request.headers.get("x-mime-type") or mimetypes.guess_type(original_name)[0] or "application/octet-stream"

    msg_type = detect_msg_type(original_name, mime_hint)
    target_path, rel_name = unique_inbox_path(original_name, msg_type)
    total_bytes = 0

    try:
        async with aiofiles.open(target_path, "wb") as out:
            async for piece in request.stream():
                if piece:
                    await out.write(piece)
                    total_bytes += len(piece)
    except Exception as exc:
        target_path.unlink(missing_ok=True)
        raise HTTPException(status_code=500, detail=f"Upload failed: {exc}") from exc

    msg = await asyncio.to_thread(
        insert_message,
        sender,
        msg_type,
        caption or None,
        rel_name,
        original_name,
        total_bytes,
        mime_hint,
        batch_id,
    )
    await manager.broadcast({"type": "new_message", "message": msg})
    return JSONResponse({"message": msg})


@app.post("/api/upload")
async def api_upload(
    file: UploadFile = File(...),
    sender: str = Form("Device"),
    caption: str = Form(""),
    batch_id: str = Form(""),
) -> JSONResponse:
    ensure_dirs()
    original_name = file.filename or "file"
    mime_hint = file.content_type or mimetypes.guess_type(original_name)[0] or "application/octet-stream"
    msg_type = detect_msg_type(original_name, mime_hint)
    target_path, rel_name = unique_inbox_path(original_name, msg_type)
    total_bytes = 0

    try:
        async with aiofiles.open(target_path, "wb") as out:
            while chunk := await file.read(CHUNK_BUFFER):
                await out.write(chunk)
                total_bytes += len(chunk)
    except Exception as exc:
        if target_path.exists():
            target_path.unlink(missing_ok=True)
        raise HTTPException(status_code=500, detail=f"Upload failed: {exc}") from exc
    finally:
        await file.close()

    msg = await asyncio.to_thread(
        insert_message,
        sender.strip() or "Device",
        msg_type,
        caption.strip() or None,
        rel_name,
        original_name,
        total_bytes,
        mime_hint,
        batch_id.strip() or None,
    )
    await manager.broadcast({"type": "new_message", "message": msg})
    return JSONResponse({"message": msg})


@app.post("/api/upload/init")
async def api_upload_init(payload: dict[str, Any]) -> JSONResponse:
    ensure_dirs()
    filename = str(payload.get("filename") or "file").strip() or "file"
    size = int(payload.get("size") or 0)
    chunk_size = int(payload.get("chunk_size") or CHUNK_BUFFER)
    mime_type = str(payload.get("mime_type") or "") or mimetypes.guess_type(filename)[0] or "application/octet-stream"
    sender = (str(payload.get("sender") or "Device")).strip() or "Device"
    caption = (str(payload.get("caption") or "")).strip()
    batch_id = (str(payload.get("batch_id") or "")).strip() or None

    msg_type = detect_msg_type(filename, mime_type)
    final_path, rel_name = unique_inbox_path(filename, msg_type)
    upload_id = uuid.uuid4().hex
    part_path = final_path.with_suffix(f"{final_path.suffix}.{upload_id[:8]}.part")

    meta = {
        "filename": filename,
        "rel_name": rel_name,
        "final_path": str(final_path),
        "part_path": str(part_path),
        "size": size,
        "chunk_size": chunk_size,
        "mime_type": mime_type,
        "msg_type": msg_type,
        "sender": sender,
        "caption": caption,
        "batch_id": batch_id,
    }
    (TMP_UPLOADS_DIR / f"{upload_id}.json").write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")
    return JSONResponse({"upload_id": upload_id, "chunk_size": chunk_size})


@app.put("/api/upload/chunk/{upload_id}/{chunk_index}")
async def api_upload_chunk(upload_id: str, chunk_index: int, request: Request) -> JSONResponse:
    if not HEX_RE.match(upload_id) or chunk_index < 0:
        raise HTTPException(status_code=400, detail="Invalid upload parameters")
    meta_path = TMP_UPLOADS_DIR / f"{upload_id}.json"
    if not meta_path.is_file():
        raise HTTPException(status_code=404, detail="Upload session not found")

    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    part_path = Path(meta["part_path"])
    chunk_size = int(meta["chunk_size"])
    offset = chunk_index * chunk_size
    data = await request.body()

    try:
        await asyncio.to_thread(_write_chunk_at_offset, part_path, offset, data, upload_id)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Chunk write failed: {exc}") from exc
    return JSONResponse({"ok": True, "index": chunk_index, "received": len(data)})


@app.post("/api/upload/complete/{upload_id}")
async def api_upload_complete(upload_id: str) -> JSONResponse:
    if not HEX_RE.match(upload_id):
        raise HTTPException(status_code=400, detail="Invalid upload ID")
    meta_path = TMP_UPLOADS_DIR / f"{upload_id}.json"
    if not meta_path.is_file():
        raise HTTPException(status_code=404, detail="Upload session not found")

    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    part_path = Path(meta["part_path"])
    final_path = Path(meta["final_path"])
    if not part_path.is_file():
        meta_path.unlink(missing_ok=True)
        _drop_upload_lock(upload_id)
        raise HTTPException(status_code=400, detail="No uploaded data found")

    try:
        await asyncio.to_thread(os.replace, part_path, final_path)
        total_bytes = final_path.stat().st_size
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Finalize failed: {exc}") from exc
    finally:
        meta_path.unlink(missing_ok=True)
        _drop_upload_lock(upload_id)

    msg = await asyncio.to_thread(
        insert_message,
        meta.get("sender") or "Device",
        meta.get("msg_type") or "file",
        (meta.get("caption") or "").strip() or None,
        meta.get("rel_name"),
        meta.get("filename") or "file",
        total_bytes,
        meta.get("mime_type") or "application/octet-stream",
        meta.get("batch_id"),
    )
    await manager.broadcast({"type": "new_message", "message": msg})
    return JSONResponse({"message": msg})


@app.delete("/api/upload/{upload_id}")
async def api_upload_cancel(upload_id: str) -> JSONResponse:
    if not HEX_RE.match(upload_id):
        raise HTTPException(status_code=400, detail="Invalid upload ID")
    meta_path = TMP_UPLOADS_DIR / f"{upload_id}.json"
    if meta_path.is_file():
        try:
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
            part_path = Path(meta.get("part_path", ""))
            final_path = Path(meta.get("final_path", ""))
            if part_path.is_file():
                part_path.unlink(missing_ok=True)
            if final_path.is_file() and final_path.stat().st_size == 0:
                final_path.unlink(missing_ok=True)
        except Exception:
            pass
        meta_path.unlink(missing_ok=True)
    _drop_upload_lock(upload_id)
    return JSONResponse({"ok": True})


@app.get("/api/download-all")
async def api_download_all(msg_type: str | None = None) -> FileResponse:
    ensure_dirs()
    if not DB_PATH.exists():
        init_db()
    with get_db() as conn:
        if msg_type in ("image", "video", "file"):
            rows = conn.execute(
                "SELECT file_name, original_name FROM messages WHERE file_name IS NOT NULL AND msg_type = ?",
                (msg_type,),
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT file_name, original_name FROM messages WHERE file_name IS NOT NULL"
            ).fetchall()

    zip_path = TMP_ZIPS_DIR / f"mndrehs_{uuid.uuid4().hex[:10]}.zip"
    added = await asyncio.to_thread(_build_zip, rows, zip_path)
    if added == 0:
        zip_path.unlink(missing_ok=True)
        raise HTTPException(status_code=404, detail="No files available to download")

    return FileResponse(
        path=zip_path,
        media_type="application/zip",
        filename="MndrehsChat_Files.zip",
        background=BackgroundTask(_unlink_file, zip_path),
    )


@app.post("/api/download-selected")
async def api_download_selected(payload: dict[str, Any]) -> FileResponse:
    raw_ids = payload.get("ids") or []
    ids = [int(i) for i in raw_ids if str(i).isdigit()]
    if not ids:
        raise HTTPException(status_code=400, detail="No items selected")

    if not DB_PATH.exists():
        init_db()
    placeholders = ",".join("?" for _ in ids)
    with get_db() as conn:
        rows = conn.execute(
            f"SELECT file_name, original_name FROM messages WHERE id IN ({placeholders}) AND file_name IS NOT NULL",
            ids,
        ).fetchall()

    valid_files: list[tuple[Path, str]] = []
    for row in rows:
        rel = row["file_name"]
        fp = resolve_stored_file(rel)
        if fp:
            valid_files.append((fp, row["original_name"] or fp.name))

    if not valid_files:
        raise HTTPException(status_code=404, detail="Selected files not found")

    if len(valid_files) == 1:
        fp, orig = valid_files[0]
        mime = mimetypes.guess_type(fp.name)[0] or "application/octet-stream"
        return FileResponse(path=fp, media_type=mime, filename=orig)

    zip_path = TMP_ZIPS_DIR / f"mndrehs_sel_{uuid.uuid4().hex[:10]}.zip"
    added = await asyncio.to_thread(_build_zip, rows, zip_path)
    if added == 0:
        zip_path.unlink(missing_ok=True)
        raise HTTPException(status_code=404, detail="Selected files not found")

    return FileResponse(
        path=zip_path,
        media_type="application/zip",
        filename="MndrehsChat_Selected.zip",
        background=BackgroundTask(_unlink_file, zip_path),
    )


@app.post("/api/open-downloads")
async def api_open_downloads(request: Request) -> JSONResponse:
    if not is_localhost(request):
        raise HTTPException(status_code=403, detail="Local access only")
    ensure_dirs()
    if hasattr(os, "startfile"):
        os.startfile(str(DOWNLOADS_DIR))
    return JSONResponse({"ok": True, "path": str(DOWNLOADS_DIR)})


@app.post("/api/messages/save-batch")
async def api_save_batch(request: Request, payload: dict[str, Any]) -> JSONResponse:
    if not is_localhost(request):
        raise HTTPException(status_code=403, detail="Local access only")
    raw_ids = payload.get("ids") or []
    ids = [int(i) for i in raw_ids if str(i).isdigit()]
    if not ids:
        raise HTTPException(status_code=400, detail="No items selected")

    saved_msgs: list[dict[str, Any]] = []
    for msg_id in ids:
        updated, _dst_rel = await asyncio.to_thread(_save_message_file_to_downloads, msg_id)
        if updated:
            saved_msgs.append(updated)
            await manager.broadcast({"type": "message_updated", "message": updated})

    return JSONResponse({"ok": True, "saved_count": len(saved_msgs), "messages": saved_msgs})


@app.post("/api/messages/{msg_id}/save")
async def api_save_message(msg_id: int, request: Request) -> JSONResponse:
    if not is_localhost(request):
        raise HTTPException(status_code=403, detail="Local access only")
    updated, dst_rel = await asyncio.to_thread(_save_message_file_to_downloads, msg_id)
    if not updated or not dst_rel:
        raise HTTPException(status_code=404, detail="File not found")
    await manager.broadcast({"type": "message_updated", "message": updated})
    return JSONResponse({"ok": True, "saved_path": dst_rel, "message": updated})


@app.delete("/api/messages")
async def api_clear_messages(delete_files: bool = False) -> JSONResponse:
    if not DB_PATH.exists():
        init_db()
    with get_db() as conn:
        rows = conn.execute("SELECT file_name, saved_path FROM messages WHERE file_name IS NOT NULL").fetchall()
        conn.execute("DELETE FROM messages")
        conn.commit()

    for row in rows:
        rel = row["file_name"]
        if rel:
            fp_inbox = (INBOX_DIR / rel).resolve()
            if is_safe_child(INBOX_DIR, fp_inbox) and fp_inbox.is_file():
                fp_inbox.unlink(missing_ok=True)
        if delete_files:
            for candidate_rel in (row["file_name"], row["saved_path"]):
                if candidate_rel:
                    fp_dl = (DOWNLOADS_DIR / candidate_rel).resolve()
                    if is_safe_child(DOWNLOADS_DIR, fp_dl) and fp_dl.is_file():
                        fp_dl.unlink(missing_ok=True)

    await manager.broadcast({"type": "clear_chat"})
    return JSONResponse({"ok": True})


@app.delete("/api/batch/{batch_id}")
async def api_delete_batch(batch_id: str, delete_files: bool = False) -> JSONResponse:
    if not DB_PATH.exists():
        init_db()
    with get_db() as conn:
        rows = conn.execute(
            "SELECT id, file_name, saved_path FROM messages WHERE batch_id = ?", (batch_id,)
        ).fetchall()
        if not rows:
            raise HTTPException(status_code=404, detail="Album not found")
        ids = [r["id"] for r in rows]
        conn.execute("DELETE FROM messages WHERE batch_id = ?", (batch_id,))
        conn.commit()

    for row in rows:
        rel = row["file_name"]
        if rel:
            fp_inbox = (INBOX_DIR / rel).resolve()
            if is_safe_child(INBOX_DIR, fp_inbox) and fp_inbox.is_file():
                fp_inbox.unlink(missing_ok=True)
        if delete_files:
            for candidate_rel in (row["file_name"], row["saved_path"]):
                if candidate_rel:
                    fp_dl = (DOWNLOADS_DIR / candidate_rel).resolve()
                    if is_safe_child(DOWNLOADS_DIR, fp_dl) and fp_dl.is_file():
                        fp_dl.unlink(missing_ok=True)

    await manager.broadcast({"type": "delete_batch", "batch_id": batch_id, "ids": ids})
    return JSONResponse({"ok": True, "batch_id": batch_id, "ids": ids})


@app.delete("/api/messages/{msg_id}")
async def api_delete_message(msg_id: int, delete_file: bool = False) -> JSONResponse:
    if not DB_PATH.exists():
        init_db()
    with get_db() as conn:
        row = conn.execute("SELECT * FROM messages WHERE id = ?", (msg_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Message not found")
        file_name = row["file_name"]
        saved_path = row["saved_path"]
        conn.execute("DELETE FROM messages WHERE id = ?", (msg_id,))
        conn.commit()

    if file_name:
        fp_inbox = (INBOX_DIR / file_name).resolve()
        if is_safe_child(INBOX_DIR, fp_inbox) and fp_inbox.is_file():
            fp_inbox.unlink(missing_ok=True)
    if delete_file:
        for candidate_rel in (file_name, saved_path):
            if candidate_rel:
                file_path = (DOWNLOADS_DIR / candidate_rel).resolve()
                if is_safe_child(DOWNLOADS_DIR, file_path) and file_path.is_file():
                    file_path.unlink(missing_ok=True)

    await manager.broadcast({"type": "delete_message", "id": msg_id})
    return JSONResponse({"ok": True, "id": msg_id})


@app.get("/api/thumb/{filepath:path}")
async def serve_thumb(filepath: str):
    file_path = resolve_stored_file(filepath)
    if not file_path:
        raise HTTPException(status_code=404, detail="File not found")

    ext = file_path.suffix.lower()
    if ext == ".svg":
        return FileResponse(path=file_path, media_type="image/svg+xml")
    if ext in HEIC_EXTS and not HEIF_SUPPORTED:
        return FileResponse(path=file_path, filename=file_path.name)

    ensure_dirs()
    key = hashlib.md5(f"thumb:{file_path}:{file_path.stat().st_mtime_ns}".encode("utf-8")).hexdigest()
    cache_path = THUMBS_DIR / f"{key}.jpg"
    if not cache_path.is_file():
        try:
            await asyncio.to_thread(_generate_cached_jpeg, file_path, cache_path, 480, 78)
        except Exception:
            mime_type = mimetypes.guess_type(file_path.name)[0] or "application/octet-stream"
            return FileResponse(path=file_path, media_type=mime_type, filename=file_path.name)
    return FileResponse(
        path=cache_path,
        media_type="image/jpeg",
        headers={"Cache-Control": "public, max-age=86400"},
    )


@app.get("/api/preview/{filepath:path}")
async def serve_preview(filepath: str):
    file_path = resolve_stored_file(filepath)
    if not file_path:
        raise HTTPException(status_code=404, detail="File not found")

    ext = file_path.suffix.lower()
    if ext in HEIC_EXTS and HEIF_SUPPORTED:
        ensure_dirs()
        key = hashlib.md5(f"prev:{file_path}:{file_path.stat().st_mtime_ns}".encode("utf-8")).hexdigest()
        cache_path = PREVIEWS_DIR / f"{key}.jpg"
        if not cache_path.is_file():
            try:
                await asyncio.to_thread(_generate_cached_jpeg, file_path, cache_path, 1800, 86)
            except Exception:
                mime_type = mimetypes.guess_type(file_path.name)[0] or "application/octet-stream"
                return FileResponse(path=file_path, media_type=mime_type, filename=file_path.name)
        return FileResponse(
            path=cache_path,
            media_type="image/jpeg",
            headers={"Cache-Control": "public, max-age=86400"},
        )

    mime_type = mimetypes.guess_type(file_path.name)[0] or "application/octet-stream"
    return FileResponse(path=file_path, media_type=mime_type, filename=file_path.name)


@app.get("/downloads/{filepath:path}")
async def serve_download(filepath: str) -> FileResponse:
    file_path = resolve_stored_file(filepath)
    if not file_path:
        raise HTTPException(status_code=404, detail="File not found")
    mime_type = mimetypes.guess_type(file_path.name)[0] or "application/octet-stream"
    return FileResponse(path=file_path, media_type=mime_type, filename=file_path.name)


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket) -> None:
    await manager.connect(websocket)
    await manager.broadcast(manager.presence_payload())
    try:
        while True:
            raw = await websocket.receive_text()
            try:
                data = json.loads(raw)
            except json.JSONDecodeError:
                continue

            msg_kind = data.get("type")
            if msg_kind == "ping":
                await websocket.send_text(json.dumps({"type": "pong"}))
                continue

            if msg_kind == "hello":
                manager.set_device(websocket, str(data.get("device") or "Device"))
                await manager.broadcast(manager.presence_payload())
                continue

            if msg_kind == "activity":
                payload = {
                    "type": "activity",
                    "device": str(data.get("device") or "Device")[:40],
                    "status": str(data.get("status") or "idle"),
                    "detail": str(data.get("detail") or "")[:120],
                }
                await manager.broadcast(payload, exclude=websocket)
                continue

            if msg_kind == "text":
                content = (data.get("content") or "").strip()
                if not content:
                    continue
                sender = (data.get("sender") or "Device").strip() or "Device"
                msg = await asyncio.to_thread(insert_message, sender, "text", content)
                await manager.broadcast({"type": "new_message", "message": msg})
    except WebSocketDisconnect:
        manager.disconnect(websocket)
        await manager.broadcast(manager.presence_payload())
    except Exception:
        manager.disconnect(websocket)
        await manager.broadcast(manager.presence_payload())


ON_FOCUS_WINDOW = None


@app.post("/api/focus-window")
async def api_focus_window(request: Request) -> JSONResponse:
    client_host = (request.client.host if request.client else "") or ""
    if client_host not in ("127.0.0.1", "::1", "localhost"):
        raise HTTPException(status_code=403, detail="Local access only")
    cb = ON_FOCUS_WINDOW
    if callable(cb):
        threading.Thread(target=cb, daemon=True).start()
    return JSONResponse({"ok": True})


@app.get("/")
async def serve_index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
app.mount("/", StaticFiles(directory=STATIC_DIR), name="root_static")


if __name__ == "__main__":
    import uvicorn

    lan_ip = get_lan_ip()
    print("=" * 52)
    print("  Mndreh'sChat Server is running!")
    print(f"  Windows:  http://localhost:{ACTIVE_PORT}")
    print(f"  Phone:    http://{lan_ip}:{ACTIVE_PORT}")
    print(f"  Downloads folder: {DOWNLOADS_DIR}")
    print("=" * 52)
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=ACTIVE_PORT,
        log_level="info",
        ws_ping_interval=None,
        ws_ping_timeout=None,
        timeout_keep_alive=65,
    )
