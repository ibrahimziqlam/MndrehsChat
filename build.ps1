$ErrorActionPreference = 'Stop'

if (-not (Test-Path .venv\Scripts\python.exe)) {
    python -m venv .venv
}

.\.venv\Scripts\pip.exe install -r requirements.txt pyinstaller

if (-not (Test-Path build)) {
    New-Item -ItemType Directory build | Out-Null
}

.\.venv\Scripts\pyinstaller.exe --noconfirm --onedir --windowed --exclude-module tkinter `
    --name MndrehsChat --icon static\app.ico --add-data "static;static" `
    --collect-all webview --collect-all clr_loader --collect-all pythonnet `
    --collect-submodules uvicorn --hidden-import qrcode.image.pil `
    --hidden-import pystray._win32 --hidden-import pillow_heif --hidden-import bottle `
    app_launcher.py

.\.venv\Scripts\python.exe -c "import pathlib, zipfile; src=pathlib.Path('dist/MndrehsChat'); dst=pathlib.Path('build/MndrehsChat_app.zip'); zf=zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED, compresslevel=6); [zf.write(p, p.relative_to(src)) for p in src.rglob('*') if p.is_file()]; zf.close()"

.\.venv\Scripts\pyinstaller.exe --noconfirm --onefile --windowed --exclude-module tkinter `
    --name Uninstall_MndrehsChat --icon static\app.ico `
    --collect-all webview --collect-all clr_loader --collect-all pythonnet `
    --add-data "static\uninstall.html;static" --add-data "static\orange-logo.png;static" `
    --add-data "static\app.ico;." uninstaller.py

.\.venv\Scripts\pyinstaller.exe --noconfirm --onefile --windowed --exclude-module tkinter `
    --name MndrehsChat_Setup --icon static\app.ico `
    --collect-all webview --collect-all clr_loader --collect-all pythonnet `
    --add-data "static\setup.html;static" --add-data "static\orange-logo.png;static" `
    --add-data "build\MndrehsChat_app.zip;." --add-data "dist\Uninstall_MndrehsChat.exe;." `
    --add-data "static\app.ico;." installer_gui.py

Write-Host "Build complete: dist\MndrehsChat_Setup.exe"
