<p align="center">
  <img src="screenshots/logo.png" width="110" alt="Mndreh'sChat" />
</p>

<h1 align="center">Mndreh'sChat</h1>

<p align="center">
  Local chat app to send photos, videos, and files between your phone and Windows PC over home Wi-Fi.
</p>

<p align="center">
  <strong><a href="https://github.com/ibrahimziqlam/MndrehsChat/releases/latest/download/MndrehsChat_Setup.exe">Download MndrehsChat_Setup.exe (Windows)</a></strong>
</p>

<p align="center">
  Free, open source, offline, no login, no Python needed. Windows 10/11 + iPhone & Android.
</p>

## Why I made this

Sending photos, videos, and files from my phone to my Windows PC was always annoying. Either you need a cable, an account, or the app compresses your photos to garbage.

So I made **Mndreh'sChat**. It runs on your own home Wi-Fi, keeps full quality, and stays completely private on your network.

## What's new in v2.0

- **Preview before saving:** incoming photos, videos, and files land in a temporary preview inbox first. Nothing gets dumped into your `downloads` folder until you click **Save to Downloads** (or **Save Selected** on albums).
- **Sorted folders:** saved files go cleanly into `downloads/Photos`, `downloads/Videos`, and `downloads/Files`.
- **Background tray mode:** starts quietly in your Windows system tray (`--background`) so your phone can connect anytime without you having to manually open the window first.
- **Offline phone cache:** the Home Screen web app caches the UI and recent messages, shows a clear offline banner when your PC is asleep, and queues text messages until the PC comes back online.
- **Full source code:** all Python and web files are now right here in the repo under the MIT License.

## How to use it

1. **Download and install**
   Grab **[MndrehsChat_Setup.exe](https://github.com/ibrahimziqlam/MndrehsChat/releases/latest/download/MndrehsChat_Setup.exe)** and open it.
   If Windows shows a blue "Windows protected your PC" popup, click **More info > Run anyway**. That just happens with free apps that don't have a paid certificate.

2. **Choose your folders**
   Click **Next**, pick where to install the app and where you want your `downloads` folder (`Photos`, `Videos`, and `Files` get made automatically), keep **Start Mndreh'sChat in background with Windows** checked if you want your phone to always connect, then hit **Install > Finish**.

3. **Scan the QR code**
   Open **Mndreh'sChat** from your Desktop. Make sure your phone is on the **same Wi-Fi** as your PC, point your phone camera at the QR code that pops up, and open the link.

4. **Add to Home Screen and start sending**
   - iPhone (Safari): tap **Share > Add to Home Screen**
   - Android (Chrome): tap **⋮ > Add to Home screen**

   Close the QR popup on your PC with **✕** and you're good to go.

## Screenshots

### Main Chat
![Main Chat](screenshots/chat.png)

### QR Connect
![Connect Your Phone QR](screenshots/connect-qr.png)

### Windows Setup
![Windows Setup](screenshots/setup.png)

## Notes

- Stays on your home Wi-Fi only. No cloud, no accounts, nothing leaves your network.
- Closing the window hides it to the orange tray icon so your phone stays connected. Right-click the tray icon to quit completely.
- Uninstall anytime from Start Menu (**Uninstall Mndreh'sChat**). It won't delete your saved photos, videos, or files.
- Supports `Ctrl+V` paste, drag and drop, grouped photo albums, light and dark mode, HEIC previews, and full quality downloads.

## Build from source

Requires Python 3.12+ on Windows:

```powershell
git clone https://github.com/ibrahimziqlam/MndrehsChat.git
cd MndrehsChat
.\build.ps1
```

This builds the native Windows executables inside `dist\`.

## Project structure

- `server.py` - FastAPI local server, WebSockets, SQLite storage, staging inbox, thumbnails, ZIP downloads
- `app_launcher.py` - Native Windows WebView2 window (`pywebview`) + system tray (`pystray`)
- `installer_gui.py` - Classic Windows setup wizard with UAC support
- `uninstaller.py` - Safe uninstaller that keeps your saved files
- `static/` - Web UI for desktop and phone (HTML, CSS, JS, PWA manifest, service worker, icons, fonts, sound)

## License

MIT
