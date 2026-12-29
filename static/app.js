(() => {
  const rootEl = document.documentElement;
  const themeMeta = document.querySelector('meta[name="theme-color"]');

  const chatArea = document.getElementById("chatArea");
  const messagesList = document.getElementById("messagesList");
  const emptyState = document.getElementById("emptyState");
  const msgInput = document.getElementById("msgInput");
  const sendBtn = document.getElementById("sendBtn");
  const attachBtn = document.getElementById("attachBtn");
  const attachFileBtn = document.getElementById("attachFileBtn");
  const fileInput = document.getElementById("fileInput");
  const anyFileInput = document.getElementById("anyFileInput");

  const connDot = document.getElementById("connDot");
  const connText = document.getElementById("connText");
  const openFolderBtn = document.getElementById("openFolderBtn");
  const galleryToggleBtn = document.getElementById("galleryToggleBtn");
  const searchToggleBtn = document.getElementById("searchToggleBtn");
  const soundToggleBtn = document.getElementById("soundToggleBtn");
  const soundIcon = document.getElementById("soundIcon");
  const settingsBtn = document.getElementById("settingsBtn");
  const deviceBtn = document.getElementById("deviceBtn");
  const deviceLabel = document.getElementById("deviceLabel");

  const filterBar = document.getElementById("filterBar");
  const searchInput = document.getElementById("searchInput");
  const clearChatBtn = document.getElementById("clearChatBtn");
  const filterPills = Array.from(document.querySelectorAll("[data-filter]"));

  const galleryView = document.getElementById("galleryView");
  const galleryTabs = Array.from(document.querySelectorAll("[data-gtab]"));
  const galleryGrid = document.getElementById("galleryGrid");
  const galleryEmpty = document.getElementById("galleryEmpty");
  const downloadAllBtn = document.getElementById("downloadAllBtn");

  const activityBar = document.getElementById("activityBar");
  const uploadBar = document.getElementById("uploadBar");
  const uploadLabel = document.getElementById("uploadLabel");
  const uploadStats = document.getElementById("uploadStats");
  const uploadFill = document.getElementById("uploadFill");
  const cancelUploadBtn = document.getElementById("cancelUploadBtn");
  const dropOverlay = document.getElementById("dropOverlay");

  const previewTray = document.getElementById("previewTray");
  const previewTitle = document.getElementById("previewTitle");
  const previewGrid = document.getElementById("previewGrid");
  const clearPendingBtn = document.getElementById("clearPendingBtn");

  const albumModal = document.getElementById("albumModal");
  const albumModalTitle = document.getElementById("albumModalTitle");
  const albumModalSub = document.getElementById("albumModalSub");
  const albumSheetGrid = document.getElementById("albumSheetGrid");
  const albumSelectAllBtn = document.getElementById("albumSelectAllBtn");
  const albumClearSelBtn = document.getElementById("albumClearSelBtn");
  const closeAlbumBtn = document.getElementById("closeAlbumBtn");
  const albumDeleteBtn = document.getElementById("albumDeleteBtn");
  const albumDownloadAllBtn = document.getElementById("albumDownloadAllBtn");
  const albumDownloadSelBtn = document.getElementById("albumDownloadSelBtn");

  const connectBtn = document.getElementById("connectBtn");
  const qrModal = document.getElementById("qrModal");
  const closeQrBtn = document.getElementById("closeQrBtn");
  const qrImg = document.getElementById("qrImg");
  const offlineBanner = document.getElementById("offlineBanner");
  const offlineBannerText = document.getElementById("offlineBannerText");
  const retryConnBtn = document.getElementById("retryConnBtn");
  const lanUrlText = document.getElementById("lanUrlText");
  const localUrlText = document.getElementById("localUrlText");
  const toggleIpBtn = document.getElementById("toggleIpBtn");
  const copyUrlBtn = document.getElementById("copyUrlBtn");
  const copyLocalBtn = document.getElementById("copyLocalBtn");

  const themeBtn = document.getElementById("themeBtn");
  const themeModal = document.getElementById("themeModal");
  const closeThemeBtn = document.getElementById("closeThemeBtn");
  const modeLightBtn = document.getElementById("modeLightBtn");
  const modeDarkBtn = document.getElementById("modeDarkBtn");
  const swatches = Array.from(document.querySelectorAll(".swatch"));
  const customColorInput = document.getElementById("customColorInput");

  const settingsModal = document.getElementById("settingsModal");
  const closeSettingsBtn = document.getElementById("closeSettingsBtn");
  const setSaveDir = document.getElementById("setSaveDir");
  const setBrowseBtn = document.getElementById("setBrowseBtn");
  const setPcName = document.getElementById("setPcName");
  const setTheme = document.getElementById("setTheme");
  const setOrganize = document.getElementById("setOrganize");
  const setAutostart = document.getElementById("setAutostart");
  const setShortcutBtn = document.getElementById("setShortcutBtn");
  const setFirewallBtn = document.getElementById("setFirewallBtn");
  const setShowTourBtn = document.getElementById("setShowTourBtn");
  const setStorageInfo = document.getElementById("setStorageInfo");
  const cleanCacheBtn = document.getElementById("cleanCacheBtn");
  const setSaveBtn = document.getElementById("setSaveBtn");

  const confirmModal = document.getElementById("confirmModal");
  const closeConfirmBtn = document.getElementById("closeConfirmBtn");
  const confirmTitle = document.getElementById("confirmTitle");
  const confirmDesc = document.getElementById("confirmDesc");
  const confirmKeepBtn = document.getElementById("confirmKeepBtn");
  const confirmDeleteDiskBtn = document.getElementById("confirmDeleteDiskBtn");
  const confirmCancelBtn = document.getElementById("confirmCancelBtn");

  const lightbox = document.getElementById("lightbox");
  const lightboxImg = document.getElementById("lightboxImg");
  const lightboxCaption = document.getElementById("lightboxCaption");
  const lightboxPrev = document.getElementById("lightboxPrev");
  const lightboxNext = document.getElementById("lightboxNext");
  const lightboxSave = document.getElementById("lightboxSave");
  const closeLightbox = document.getElementById("closeLightbox");
  const tourCard = document.getElementById("tourCard");
  const tourStepLabel = document.getElementById("tourStepLabel");
  const tourTitle = document.getElementById("tourTitle");
  const tourBody = document.getElementById("tourBody");
  const tourDots = document.getElementById("tourDots");
  const tourSkipBtn = document.getElementById("tourSkipBtn");
  const tourNextBtn = document.getElementById("tourNextBtn");
  const toastEl = document.getElementById("toast");

  const isMobileUA = /iPhone|iPad|iPod|Android/i.test(navigator.userAgent || "");
  function updateDeviceLayout() {
    const mobile = isMobileUA || window.innerWidth < 720;
    document.body.classList.toggle("is-mobile", mobile);
    document.body.classList.toggle("is-desktop", !mobile);
  }
  updateDeviceLayout();
  window.addEventListener("resize", updateDeviceLayout);

  if ("serviceWorker" in navigator) {
    navigator.serviceWorker.register("/static/sw.js").catch(() => {});
  }

  let toastTimer = null;
  function showToast(text) {
    toastEl.textContent = text;
    toastEl.classList.remove("hidden");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toastEl.classList.add("hidden"), 2300);
  }

  function makeBatchId() {
    if (window.crypto && crypto.randomUUID) return crypto.randomUUID().replace(/-/g, "").slice(0, 16);
    return `${Date.now().toString(36)}${Math.random().toString(36).slice(2, 10)}`;
  }

  async function copyText(text) {
    if (!text) return false;
    try {
      if (navigator.clipboard && window.isSecureContext) {
        await navigator.clipboard.writeText(text);
        return true;
      }
    } catch {}
    try {
      const ta = document.createElement("textarea");
      ta.value = text;
      ta.setAttribute("readonly", "");
      ta.style.position = "fixed";
      ta.style.left = "-9999px";
      document.body.appendChild(ta);
      ta.select();
      ta.setSelectionRange(0, text.length);
      const ok = document.execCommand("copy");
      document.body.removeChild(ta);
      return ok;
    } catch {
      return false;
    }
  }

  // Custom notification sound: Windows ONLY (silent on phones)
  const notifyAudio = !isMobileUA ? new Audio("/static/notify.mp3") : null;
  if (notifyAudio) notifyAudio.preload = "auto";
  let soundEnabled = !isMobileUA && localStorage.getItem("mndrehs_sound") !== "0";
  soundIcon.textContent = soundEnabled ? "🔊" : "🔇";
  soundToggleBtn.addEventListener("click", () => {
    soundEnabled = !soundEnabled;
    localStorage.setItem("mndrehs_sound", soundEnabled ? "1" : "0");
    soundIcon.textContent = soundEnabled ? "🔊" : "🔇";
    showToast(soundEnabled ? "Sound on" : "Sound muted");
    if (soundEnabled && notifyAudio) {
      notifyAudio.currentTime = 0;
      notifyAudio.play().catch(() => {});
    }
    if (soundEnabled && !isMobileUA && "Notification" in window && Notification.permission === "default") {
      Notification.requestPermission().catch(() => {});
    }
  });

  function playChime() {
    if (isMobileUA || !soundEnabled || !notifyAudio) return;
    try {
      notifyAudio.currentTime = 0;
      notifyAudio.play().catch(() => {});
    } catch {}
  }

  function maybeNotify(msg) {
    if (!msg || msg.sender === deviceName) return;
    playChime();
    if (document.hidden && !isMobileUA && "Notification" in window && Notification.permission === "granted") {
      try {
        new Notification(`Mndreh'sChat — ${msg.sender}`, {
          body: msg.content || `Sent ${msg.original_name || msg.msg_type}`,
          icon: "/static/icon-192.png",
        });
      } catch {}
    }
  }

  // Theme
  let currentTheme = localStorage.getItem("mndrehs_theme") || "light";
  let currentAccent = localStorage.getItem("mndrehs_accent") || "#ff8a00";

  function applyTheme(mode, accent, persist = true) {
    currentTheme = mode === "dark" ? "dark" : "light";
    currentAccent = accent || "#ff8a00";
    rootEl.setAttribute("data-theme", currentTheme);
    rootEl.style.setProperty("--accent", currentAccent);
    if (themeMeta) themeMeta.setAttribute("content", currentTheme === "dark" ? "#121212" : "#fff4e6");
    modeLightBtn.classList.toggle("active", currentTheme === "light");
    modeDarkBtn.classList.toggle("active", currentTheme === "dark");
    swatches.forEach((s) => s.classList.toggle("active", s.dataset.color.toLowerCase() === currentAccent.toLowerCase()));
    customColorInput.value = currentAccent;
    if (persist) {
      localStorage.setItem("mndrehs_theme", currentTheme);
      localStorage.setItem("mndrehs_accent", currentAccent);
    }
  }
  applyTheme(currentTheme, currentAccent, false);

  modeLightBtn.addEventListener("click", () => applyTheme("light", currentAccent));
  modeDarkBtn.addEventListener("click", () => applyTheme("dark", currentAccent));
  swatches.forEach((btn) => btn.addEventListener("click", () => applyTheme(currentTheme, btn.dataset.color)));
  customColorInput.addEventListener("input", () => applyTheme(currentTheme, customColorInput.value));

  themeBtn.addEventListener("click", () => themeModal.classList.remove("hidden"));
  closeThemeBtn.addEventListener("click", () => themeModal.classList.add("hidden"));
  themeModal.addEventListener("click", (e) => { if (e.target === themeModal) themeModal.classList.add("hidden"); });

  // Open local downloads folder
  openFolderBtn.addEventListener("click", async () => {
    try {
      const res = await fetch("/api/open-downloads", { method: "POST" });
      showToast(res.ok ? "Opened Downloads folder" : "Available only on Windows PC");
    } catch {
      showToast("Could not open folder");
    }
  });

  async function refreshStorageInfo() {
    setStorageInfo.textContent = "Checking storage...";
    try {
      const r = await fetch("/api/storage", { cache: "no-store" });
      if (!r.ok) return;
      const s = await r.json();
      setStorageInfo.textContent = `Downloads: ${formatBytes(s.downloads_bytes)} (${s.downloads_count} files) • Cache: ${formatBytes(s.cache_bytes)}`;
    } catch {
      setStorageInfo.textContent = "Storage unavailable";
    }
  }

  // In-app Settings Modal
  settingsBtn.addEventListener("click", async () => {
    settingsModal.classList.remove("hidden");
    try {
      const res = await fetch("/api/settings", { cache: "no-store" });
      if (!res.ok) {
        showToast("Settings are available on the Windows PC");
        settingsModal.classList.add("hidden");
        return;
      }
      const cfg = await res.json();
      setSaveDir.value = cfg.save_dir || "";
      setPcName.value = cfg.pc_name || "Windows";
      setTheme.value = cfg.theme || "light";
      setOrganize.checked = true;
      setAutostart.checked = !!cfg.autostart;
      refreshStorageInfo();
    } catch {
      showToast("Failed to load settings");
    }
  });

  cleanCacheBtn.addEventListener("click", async () => {
    try {
      const r = await fetch("/api/cache/clean", { method: "POST" });
      if (r.ok) {
        const d = await r.json();
        showToast(`Cleared ${formatBytes(d.freed_bytes)} cache ✓`);
        refreshStorageInfo();
      }
    } catch {
      showToast("Could not clean cache");
    }
  });

  setShowTourBtn.addEventListener("click", () => {
    settingsModal.classList.add("hidden");
    startTour();
  });

  closeSettingsBtn.addEventListener("click", () => settingsModal.classList.add("hidden"));
  settingsModal.addEventListener("click", (e) => { if (e.target === settingsModal) settingsModal.classList.add("hidden"); });

  setBrowseBtn.addEventListener("click", async () => {
    setBrowseBtn.disabled = true;
    try {
      const res = await fetch("/api/settings/browse-folder", { method: "POST" });
      if (res.ok) {
        const data = await res.json();
        if (data.path) setSaveDir.value = data.path;
      }
    } catch {}
    setBrowseBtn.disabled = false;
  });

  setShortcutBtn.addEventListener("click", async () => {
    const res = await fetch("/api/settings/shortcut", { method: "POST" });
    showToast(res.ok ? "Desktop shortcut created ✓" : "Could not create shortcut");
  });

  setFirewallBtn.addEventListener("click", async () => {
    const res = await fetch("/api/settings/firewall", { method: "POST" });
    showToast(res.ok ? "Approve the Windows Firewall prompt" : "Failed to open Firewall prompt");
  });

  setSaveBtn.addEventListener("click", async () => {
    const payload = {
      save_dir: setSaveDir.value.trim(),
      pc_name: setPcName.value.trim() || "Windows",
      theme: setTheme.value,
      accent: currentAccent,
      organize_folders: true,
      autostart: setAutostart.checked,
    };
    try {
      const res = await fetch("/api/settings", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      if (!res.ok) throw new Error();
      const updated = await res.json();
      applyTheme(updated.theme, updated.accent || currentAccent, true);
      if (!isMobileUA && updated.pc_name) {
        deviceName = updated.pc_name;
        localStorage.setItem("mndrehs_device", deviceName);
        deviceLabel.textContent = deviceName;
        sendWsJson({ type: "hello", device: deviceName });
      }
      settingsModal.classList.add("hidden");
      showToast("Settings saved ✓");
      messagesById.clear();
      batchesById.clear();
      messagesList.innerHTML = "";
      lastMsgId = 0;
      lastRenderedDateKey = "";
      syncMessages(true);
    } catch {
      showToast("Failed to save settings");
    }
  });

  // Device name
  function detectDefaultDevice(pcName) {
    const ua = navigator.userAgent || "";
    if (/iPhone|iPad|iPod/i.test(ua)) return "iPhone";
    if (/Android/i.test(ua)) return "Android";
    if (/Windows/i.test(ua)) return pcName || "Windows";
    return "Device";
  }

  let deviceName = localStorage.getItem("mndrehs_device") || detectDefaultDevice();
  deviceLabel.textContent = deviceName;

  function sendWsJson(obj) {
    if (ws && ws.readyState === WebSocket.OPEN) {
      try { ws.send(JSON.stringify(obj)); } catch {}
    }
  }

  deviceBtn.addEventListener("click", () => {
    const next = prompt("Enter a name for this device (e.g. iPhone or Windows):", deviceName);
    if (next && next.trim()) {
      deviceName = next.trim();
      localStorage.setItem("mndrehs_device", deviceName);
      deviceLabel.textContent = deviceName;
      sendWsJson({ type: "hello", device: deviceName });
      showToast(`Device set to ${deviceName}`);
    }
  });

  // Server info
  let latestInfo = null;
  async function loadServerInfo() {
    try {
      const res = await fetch(`/api/info?t=${Date.now()}`, { cache: "no-store" });
      if (!res.ok) return;
      const info = await res.json();
      latestInfo = info;
      if (!localStorage.getItem("mndrehs_theme") && info.default_theme) {
        applyTheme(info.default_theme, info.default_accent || "#ff8a00", false);
      }
      if (!localStorage.getItem("mndrehs_device") && !isMobileUA && info.default_pc_name) {
        deviceName = info.default_pc_name;
        deviceLabel.textContent = deviceName;
        sendWsJson({ type: "hello", device: deviceName });
      }
      if (!qrModal.classList.contains("hidden")) updatePrivacyModalDisplay();
    } catch {}
  }

  // Formatting
  function formatTime(iso) {
    try { return new Date(iso).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }); }
    catch { return ""; }
  }

  function formatBytes(bytes) {
    if (!bytes) return "0 B";
    const k = 1024;
    const sizes = ["B", "KB", "MB", "GB"];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return `${(bytes / Math.pow(k, i)).toFixed(i === 0 ? 0 : 1)} ${sizes[i]}`;
  }

  function formatEta(seconds) {
    if (!Number.isFinite(seconds) || seconds <= 0) return "";
    if (seconds < 60) return `${Math.ceil(seconds)}s left`;
    return `${Math.floor(seconds / 60)}m ${Math.ceil(seconds % 60)}s left`;
  }

  function linkify(text) {
    const escaped = text.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
    return escaped.replace(/(https?:\/\/[^\s]+)/g, '<a href="$1" target="_blank" rel="noopener noreferrer">$1</a>');
  }

  function scrollToBottom() { chatArea.scrollTop = chatArea.scrollHeight; }

  // Lightbox with Prev/Next navigation, keyboard arrows, touch swipe & Save button
  let lightboxItems = [];
  let lightboxIndex = 0;

  function showLightboxAt(idx) {
    if (!lightboxItems.length) return;
    lightboxIndex = (idx + lightboxItems.length) % lightboxItems.length;
    const item = lightboxItems[lightboxIndex];
    lightboxImg.src = item.src;
    if (item.caption) {
      lightboxCaption.textContent = lightboxItems.length > 1
        ? `${lightboxIndex + 1}/${lightboxItems.length} • ${item.caption}`
        : item.caption;
      lightboxCaption.classList.remove("hidden");
    } else {
      lightboxCaption.classList.add("hidden");
    }
    if (item.saveUrl) {
      lightboxSave.href = item.saveUrl;
      lightboxSave.download = item.fileName || "photo";
      lightboxSave.classList.remove("hidden");
    } else {
      lightboxSave.classList.add("hidden");
    }
    const multi = lightboxItems.length > 1;
    lightboxPrev.classList.toggle("hidden", !multi);
    lightboxNext.classList.toggle("hidden", !multi);
    lightbox.classList.remove("hidden");
  }

  function openLightbox(src, caption = "", saveUrl = "", fileName = "", items = null, startIndex = 0) {
    if (Array.isArray(items) && items.length) {
      lightboxItems = items;
      showLightboxAt(startIndex);
    } else {
      lightboxItems = [{ src, caption, saveUrl, fileName }];
      showLightboxAt(0);
    }
  }

  lightboxPrev.addEventListener("click", (e) => { e.stopPropagation(); showLightboxAt(lightboxIndex - 1); });
  lightboxNext.addEventListener("click", (e) => { e.stopPropagation(); showLightboxAt(lightboxIndex + 1); });

  let touchStartX = null;
  lightbox.addEventListener("touchstart", (e) => {
    if (e.touches && e.touches.length === 1) touchStartX = e.touches[0].clientX;
  }, { passive: true });
  lightbox.addEventListener("touchend", (e) => {
    if (touchStartX === null || !e.changedTouches || !e.changedTouches.length) return;
    const dx = e.changedTouches[0].clientX - touchStartX;
    touchStartX = null;
    if (Math.abs(dx) > 45 && lightboxItems.length > 1) {
      showLightboxAt(dx < 0 ? lightboxIndex + 1 : lightboxIndex - 1);
    }
  }, { passive: true });

  // Date dividers (Today / Yesterday / Mon, Dec 29)
  let lastRenderedDateKey = "";
  function dateKeyOf(iso) {
    const d = new Date(iso);
    if (Number.isNaN(d.getTime())) return "";
    return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
  }
  function formatDateLabel(iso) {
    const d = new Date(iso);
    if (Number.isNaN(d.getTime())) return "";
    const today = new Date();
    const yest = new Date();
    yest.setDate(today.getDate() - 1);
    const key = dateKeyOf(iso);
    if (key === dateKeyOf(today.toISOString())) return "Today";
    if (key === dateKeyOf(yest.toISOString())) return "Yesterday";
    return d.toLocaleDateString([], { weekday: "short", month: "short", day: "numeric" });
  }
  function maybeInsertDateDivider(iso) {
    const key = dateKeyOf(iso);
    if (!key || key === lastRenderedDateKey) return;
    lastRenderedDateKey = key;
    const div = document.createElement("div");
    div.className = "date-divider";
    div.textContent = formatDateLabel(iso);
    messagesList.appendChild(div);
  }

  // Confirm Modal
  let confirmCallback = null;
  function openConfirm({ title, desc, keepLabel, deleteLabel, onChoice }) {
    confirmTitle.textContent = title;
    confirmDesc.textContent = desc;
    confirmKeepBtn.textContent = keepLabel;
    confirmDeleteDiskBtn.textContent = deleteLabel;
    confirmCallback = onChoice;
    confirmModal.classList.remove("hidden");
  }

  function closeConfirm() {
    confirmModal.classList.add("hidden");
    confirmCallback = null;
  }

  confirmKeepBtn.addEventListener("click", () => { const cb = confirmCallback; closeConfirm(); if (cb) cb("keep"); });
  confirmDeleteDiskBtn.addEventListener("click", () => { const cb = confirmCallback; closeConfirm(); if (cb) cb("delete_disk"); });
  confirmCancelBtn.addEventListener("click", closeConfirm);
  closeConfirmBtn.addEventListener("click", closeConfirm);
  confirmModal.addEventListener("click", (e) => { if (e.target === confirmModal) closeConfirm(); });

  const CACHE_KEY = "mndrehs_cached_msgs";
  const OUTBOX_KEY = "mndrehs_outbox";

  function saveCachedMessages() {
    try {
      const list = Array.from(messagesById.values()).slice(-150);
      localStorage.setItem(CACHE_KEY, JSON.stringify(list));
    } catch {}
  }

  function loadCachedMessages() {
    try {
      const raw = JSON.parse(localStorage.getItem(CACHE_KEY) || "[]");
      if (!Array.isArray(raw)) return;
      for (const msg of raw) {
        if (msg && typeof msg.id !== "undefined") renderMessage(msg, false, true);
      }
    } catch {}
  }

  function getOutbox() {
    try {
      const raw = JSON.parse(localStorage.getItem(OUTBOX_KEY) || "[]");
      return Array.isArray(raw) ? raw : [];
    } catch { return []; }
  }

  function setOutbox(items) {
    try { localStorage.setItem(OUTBOX_KEY, JSON.stringify(items)); } catch {}
  }

  async function flushOutbox() {
    const queue = getOutbox();
    if (!queue.length) return;
    const remaining = [];
    for (const item of queue) {
      try {
        const res = await fetch("/api/message", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ sender: item.sender || deviceName, content: item.content }),
        });
        if (res.ok) {
          const data = await res.json();
          if (data.message && renderMessage(data.message, false)) scrollToBottom();
        } else {
          remaining.push(item);
        }
      } catch {
        remaining.push(item);
      }
    }
    setOutbox(remaining);
    if (remaining.length === 0 && queue.length > 0) {
      showToast(`Sent ${queue.length} queued ${queue.length === 1 ? "message" : "messages"} ✓`);
    }
  }

  function applySavedBtnState(btn, msg) {
    btn.classList.toggle("saved", !!msg.saved_to_downloads);
    btn.textContent = msg.saved_to_downloads ? "Saved ✓" : "Save to Downloads";
    btn.disabled = !!msg.saved_to_downloads;
  }

  async function saveMsgToDownloads(msg, btn) {
    if (btn) { btn.disabled = true; btn.textContent = "Saving..."; }
    try {
      const res = await fetch(`/api/messages/${msg.id}/save`, { method: "POST" });
      if (!res.ok) throw new Error();
      const data = await res.json();
      if (data.message) updateMessageRecord(data.message);
      showToast("Saved to downloads ✓");
    } catch {
      if (btn) applySavedBtnState(btn, msg);
      showToast("Could not save file");
    }
  }

  async function saveBatchToDownloads(ids, btn) {
    if (!ids.length) return;
    const prevText = btn ? btn.textContent : "";
    if (btn) { btn.disabled = true; btn.textContent = "Saving..."; }
    try {
      const res = await fetch("/api/messages/save-batch", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ ids }),
      });
      if (!res.ok) throw new Error();
      const data = await res.json();
      for (const m of (data.messages || [])) updateMessageRecord(m);
      showToast(`Saved ${data.saved_count || 0} ${(data.saved_count || 0) === 1 ? "file" : "files"} to downloads ✓`);
    } catch {
      showToast("Could not save selected files");
    } finally {
      if (btn) { btn.disabled = false; btn.textContent = prevText; }
    }
  }

  function createSaveActionEl(msg) {
    if (!isMobileUA) {
      const btn = document.createElement("button");
      btn.className = "mini-btn save-pc-btn";
      btn.type = "button";
      btn.dataset.saveId = String(msg.id);
      applySavedBtnState(btn, msg);
      btn.addEventListener("click", (e) => {
        e.stopPropagation();
        if (!msg.saved_to_downloads) saveMsgToDownloads(msg, btn);
      });
      return btn;
    }
    const dl = document.createElement("a");
    dl.className = "mini-btn";
    dl.href = msg.file_url;
    dl.download = msg.original_name || msg.file_name || "file";
    dl.textContent = "Save";
    return dl;
  }

  function updateMessageRecord(updated) {
    if (!updated || typeof updated.id === "undefined") return;
    messagesById.set(updated.id, updated);
    if (updated.batch_id && batchesById.has(updated.batch_id)) {
      const list = batchesById.get(updated.batch_id).map((m) => (m.id === updated.id ? updated : m));
      batchesById.set(updated.batch_id, list);
    }
    document.querySelectorAll(`.save-pc-btn[data-save-id="${updated.id}"]`).forEach((btn) => {
      applySavedBtnState(btn, updated);
    });
    saveCachedMessages();
  }

  // Message & Album Store
  const messagesById = new Map();
  const batchesById = new Map(); // batch_id -> Array<msg>
  let activeFilter = "all";
  let searchQuery = "";
  let lastMsgId = 0;

  function matchesFilter(msg) {
    if (activeFilter === "image" && msg.msg_type !== "image") return false;
    if (activeFilter === "video" && msg.msg_type !== "video") return false;
    if (activeFilter === "file" && msg.msg_type !== "file") return false;
    if (activeFilter === "links") {
      if (!msg.content || !/https?:\/\//i.test(msg.content)) return false;
    }
    if (searchQuery) {
      const q = searchQuery.toLowerCase();
      const hay = `${msg.content || ""} ${msg.original_name || ""} ${msg.sender || ""}`.toLowerCase();
      if (!hay.includes(q)) return false;
    }
    return true;
  }

  function applyFilters() {
    for (const [id, msg] of messagesById.entries()) {
      if (msg.batch_id) continue;
      const el = document.getElementById(`msg-${id}`);
      if (el) el.classList.toggle("hidden", !matchesFilter(msg));
    }
    for (const [bid, items] of batchesById.entries()) {
      const el = document.getElementById(`batch-${bid}`);
      if (el) el.classList.toggle("hidden", !items.some(matchesFilter));
    }
    emptyState.classList.toggle("hidden", messagesById.size > 0);
  }

  searchToggleBtn.addEventListener("click", () => {
    const hidden = filterBar.classList.toggle("hidden");
    searchToggleBtn.classList.toggle("active-toggle", !hidden);
    if (!hidden) searchInput.focus();
  });

  searchInput.addEventListener("input", () => { searchQuery = searchInput.value.trim(); applyFilters(); });
  filterPills.forEach((pill) => {
    pill.addEventListener("click", () => {
      activeFilter = pill.dataset.filter;
      filterPills.forEach((p) => p.classList.toggle("active", p === pill));
      applyFilters();
    });
  });

  clearChatBtn.addEventListener("click", () => {
    openConfirm({
      title: "Clear Chat",
      desc: "Clear chat only and keep your downloaded files safe, or delete downloaded files from your PC too?",
      keepLabel: "Clear Chat Only (Keep Files)",
      deleteLabel: "Clear Chat & Delete Files",
      onChoice: async (choice) => {
        const delFiles = choice === "delete_disk";
        await fetch(`/api/messages?delete_files=${delFiles}`, { method: "DELETE" });
        showToast(delFiles ? "Chat & files cleared" : "Chat cleared (files kept)");
      },
    });
  });

  // Download helper for POST /api/download-selected
  async function downloadSelectedIds(ids, fallbackName = "MndrehsChat_Selected.zip") {
    if (!ids.length) return;
    showToast(`Preparing ${ids.length} ${ids.length === 1 ? "file" : "files"}...`);
    try {
      const res = await fetch("/api/download-selected", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ ids }),
      });
      if (!res.ok) throw new Error();
      const blob = await res.blob();
      const disp = res.headers.get("content-disposition") || "";
      const match = disp.match(/filename="?([^";]+)"?/i);
      const dlName = match ? match[1] : fallbackName;
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = dlName;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      setTimeout(() => URL.revokeObjectURL(url), 5000);
    } catch {
      showToast("Download failed");
    }
  }

  // In-Window Floating Album Inspector Sheet
  let activeAlbumBatchId = null;
  const albumSelection = new Set();

  function updateAlbumSelectionUI() {
    const n = albumSelection.size;
    albumDownloadSelBtn.disabled = n === 0;
    albumDownloadSelBtn.textContent = isMobileUA ? `Download Selected (${n})` : `Save Selected (${n})`;
    albumDownloadAllBtn.textContent = isMobileUA ? "Download All (ZIP)" : "Save All to Downloads";
    albumSheetGrid.querySelectorAll(".sheet-item").forEach((card) => {
      const id = Number(card.dataset.id);
      const sel = albumSelection.has(id);
      card.classList.toggle("selected", sel);
      const chk = card.querySelector(".select-check");
      if (chk) chk.textContent = sel ? "✓" : "";
    });
  }

  function openAlbumSheet(batchId) {
    const items = batchesById.get(batchId) || [];
    if (!items.length) return;
    activeAlbumBatchId = batchId;
    albumSelection.clear();
    albumModalTitle.textContent = `Album • ${items.length} items`;
    const first = items[0];
    albumModalSub.textContent = `${first.sender} • ${formatTime(first.created_at)}`;
    albumSheetGrid.innerHTML = "";

    for (const msg of items) {
      const card = document.createElement("div");
      card.className = "sheet-item";
      card.dataset.id = String(msg.id);

      const thumb = document.createElement("div");
      thumb.className = "sheet-thumb";
      if (msg.msg_type === "image") {
        const img = document.createElement("img");
        img.src = msg.thumb_url || msg.preview_url || msg.file_url;
        img.alt = msg.original_name || "Photo";
        img.loading = "lazy";
        thumb.appendChild(img);
        thumb.addEventListener("click", () => {
          const albumImgs = items
            .filter((m) => m.msg_type === "image")
            .map((m) => ({
              src: m.preview_url || m.file_url,
              caption: `${m.original_name || "Photo"} (${formatBytes(m.file_size)})`,
              saveUrl: m.file_url,
              fileName: m.original_name || "photo",
            }));
          const startIdx = albumImgs.findIndex((x) => x.saveUrl === msg.file_url);
          openLightbox("", "", "", "", albumImgs, Math.max(0, startIdx));
        });
      } else if (msg.msg_type === "video") {
        const vid = document.createElement("video");
        vid.src = msg.file_url;
        vid.controls = true;
        vid.playsInline = true;
        vid.preload = "metadata";
        thumb.appendChild(vid);
      } else {
        const ic = document.createElement("div");
        ic.style.fontSize = "32px";
        ic.textContent = "📄";
        thumb.appendChild(ic);
      }

      const chk = document.createElement("button");
      chk.className = "select-check";
      chk.type = "button";
      chk.title = "Select";
      chk.addEventListener("click", (e) => {
        e.stopPropagation();
        if (albumSelection.has(msg.id)) albumSelection.delete(msg.id);
        else albumSelection.add(msg.id);
        updateAlbumSelectionUI();
      });

      const meta = document.createElement("div");
      meta.className = "sheet-item-meta";
      const info = document.createElement("div");
      info.className = "sheet-item-info";
      const nm = document.createElement("div");
      nm.className = "sheet-item-name";
      nm.textContent = msg.original_name || msg.file_name || "File";
      const sz = document.createElement("div");
      sz.className = "sheet-item-size";
      sz.textContent = formatBytes(msg.file_size);
      info.appendChild(nm);
      info.appendChild(sz);

      const dl = createSaveActionEl(msg);

      meta.appendChild(info);
      meta.appendChild(dl);
      card.appendChild(thumb);
      card.appendChild(chk);
      card.appendChild(meta);
      albumSheetGrid.appendChild(card);
    }

    updateAlbumSelectionUI();
    albumModal.classList.remove("hidden");
  }

  closeAlbumBtn.addEventListener("click", () => { albumModal.classList.add("hidden"); activeAlbumBatchId = null; });
  albumModal.addEventListener("click", (e) => { if (e.target === albumModal) { albumModal.classList.add("hidden"); activeAlbumBatchId = null; } });

  albumSelectAllBtn.addEventListener("click", () => {
    const items = batchesById.get(activeAlbumBatchId) || [];
    items.forEach((m) => albumSelection.add(m.id));
    updateAlbumSelectionUI();
  });

  albumClearSelBtn.addEventListener("click", () => {
    albumSelection.clear();
    updateAlbumSelectionUI();
  });

  albumDownloadSelBtn.addEventListener("click", () => {
    const ids = Array.from(albumSelection);
    if (isMobileUA) downloadSelectedIds(ids);
    else saveBatchToDownloads(ids, albumDownloadSelBtn);
  });

  albumDownloadAllBtn.addEventListener("click", () => {
    const items = batchesById.get(activeAlbumBatchId) || [];
    const ids = items.map((m) => m.id);
    if (isMobileUA) downloadSelectedIds(ids, "MndrehsChat_Album.zip");
    else saveBatchToDownloads(ids, albumDownloadAllBtn);
  });

  albumDeleteBtn.addEventListener("click", () => {
    if (!activeAlbumBatchId) return;
    const bid = activeAlbumBatchId;
    const items = batchesById.get(bid) || [];
    openConfirm({
      title: `Delete Album (${items.length} items)`,
      desc: "Remove this album from chat only (keeping files on PC), or delete the files from your PC too?",
      keepLabel: "Remove from Chat Only",
      deleteLabel: "Delete All Files from PC Too",
      onChoice: async (choice) => {
        const delFiles = choice === "delete_disk";
        await fetch(`/api/batch/${encodeURIComponent(bid)}?delete_files=${delFiles}`, { method: "DELETE" });
        albumModal.classList.add("hidden");
        activeAlbumBatchId = null;
      },
    });
  });

  // Render a grouped album card (WhatsApp-style collage + "+N" badge)
  function renderOrUpdateBatchCard(batchId) {
    const items = batchesById.get(batchId) || [];
    if (!items.length) return;
    if (items.length === 1 && !items[0].batch_id) return;

    const first = items[0];
    const isMe = first.sender === deviceName;
    let row = document.getElementById(`batch-${batchId}`);
    if (!row) {
      maybeInsertDateDivider(first.created_at);
      row = document.createElement("div");
      row.className = `msg-row ${isMe ? "me" : "other"}`;
      row.id = `batch-${batchId}`;
      messagesList.appendChild(row);
    }

    row.innerHTML = "";
    const card = document.createElement("div");
    card.className = "msg-card";

    const head = document.createElement("div");
    head.className = "msg-head";
    const senderEl = document.createElement("span");
    senderEl.className = "msg-sender";
    senderEl.textContent = first.sender;
    const timeEl = document.createElement("span");
    timeEl.textContent = `${items.length} items • ${formatTime(first.created_at)}`;
    head.appendChild(senderEl);
    head.appendChild(timeEl);
    card.appendChild(head);

    const visible = items.slice(0, 4);
    const extra = items.length - 4;
    const grid = document.createElement("div");
    grid.className = `album-grid count-${Math.min(Math.max(visible.length, 2), 4)}`;

    visible.forEach((msg, idx) => {
      const tile = document.createElement("div");
      tile.className = "album-tile";
      if (msg.msg_type === "image") {
        const img = document.createElement("img");
        img.src = msg.thumb_url || msg.preview_url || msg.file_url;
        img.alt = msg.original_name || "Photo";
        img.loading = "lazy";
        tile.appendChild(img);
      } else if (msg.msg_type === "video") {
        const vid = document.createElement("video");
        vid.src = msg.file_url;
        vid.muted = true;
        vid.playsInline = true;
        vid.preload = "metadata";
        tile.appendChild(vid);
        const vp = document.createElement("span");
        vp.className = "album-video-pill";
        vp.textContent = "Video";
        tile.appendChild(vp);
      } else {
        const ft = document.createElement("div");
        ft.className = "album-file-tile";
        ft.innerHTML = `<div style="font-size:28px">📄</div>`;
        const sp = document.createElement("span");
        sp.textContent = msg.original_name || "File";
        ft.appendChild(sp);
        tile.appendChild(ft);
      }

      if (idx === 3 && extra > 0) {
        const badge = document.createElement("div");
        badge.className = "album-more-badge";
        badge.textContent = `+${extra}`;
        tile.appendChild(badge);
      }

      tile.addEventListener("click", () => openAlbumSheet(batchId));
      grid.appendChild(tile);
    });

    card.appendChild(grid);

    const captionMsg = items.find((m) => m.content);
    if (captionMsg && captionMsg.content) {
      const textEl = document.createElement("div");
      textEl.className = "msg-text";
      textEl.innerHTML = linkify(captionMsg.content);
      card.appendChild(textEl);
    }

    const actions = document.createElement("div");
    actions.className = "msg-actions";

    const viewAllBtn = document.createElement("button");
    viewAllBtn.className = "mini-btn accent-link";
    viewAllBtn.type = "button";
    viewAllBtn.textContent = `View all (${items.length}) & Select`;
    viewAllBtn.addEventListener("click", () => openAlbumSheet(batchId));

    const dlAllBtn = document.createElement("button");
    dlAllBtn.className = "mini-btn";
    dlAllBtn.type = "button";
    const allSaved = items.every((m) => !m.file_url || m.saved_to_downloads);
    if (isMobileUA) {
      dlAllBtn.textContent = "Download All";
      dlAllBtn.addEventListener("click", () => downloadSelectedIds(items.map((m) => m.id), "MndrehsChat_Album.zip"));
    } else {
      dlAllBtn.textContent = allSaved ? "All Saved ✓" : "Save All";
      if (allSaved) dlAllBtn.classList.add("saved");
      dlAllBtn.addEventListener("click", () => saveBatchToDownloads(items.map((m) => m.id), dlAllBtn));
    }

    const delBtn = document.createElement("button");
    delBtn.className = "mini-btn del";
    delBtn.type = "button";
    delBtn.textContent = "Delete";
    delBtn.addEventListener("click", () => {
      openConfirm({
        title: `Delete Album (${items.length} items)`,
        desc: "Remove this album from chat only, or also delete the files from your PC?",
        keepLabel: "Remove from Chat Only",
        deleteLabel: "Delete All Files from PC Too",
        onChoice: async (choice) => {
          const delFiles = choice === "delete_disk";
          await fetch(`/api/batch/${encodeURIComponent(bidOr(batchId))}?delete_files=${delFiles}`, { method: "DELETE" });
        },
      });
    });

    actions.appendChild(viewAllBtn);
    actions.appendChild(dlAllBtn);
    actions.appendChild(delBtn);
    card.appendChild(actions);
    row.appendChild(card);
    row.classList.toggle("hidden", !items.some(matchesFilter));
  }

  function bidOr(id) { return id; }

  // Media Gallery
  let galleryOpen = false;
  let galleryTab = "image";

  function renderGallery() {
    galleryGrid.innerHTML = "";
    const items = Array.from(messagesById.values())
      .filter((m) => m.msg_type === galleryTab && m.file_url)
      .reverse();

    downloadAllBtn.href = `/api/download-all?msg_type=${galleryTab}`;
    downloadAllBtn.textContent = `Download All ${galleryTab === "image" ? "Photos" : galleryTab === "video" ? "Videos" : "Files"} (ZIP)`;

    if (!items.length) {
      galleryEmpty.classList.remove("hidden");
      return;
    }
    galleryEmpty.classList.add("hidden");

    for (const msg of items) {
      const tile = document.createElement("div");
      tile.className = "gallery-tile";

      if (msg.msg_type === "image") {
        const img = document.createElement("img");
        img.className = "gallery-media";
        img.src = msg.thumb_url || msg.preview_url || msg.file_url;
        img.alt = msg.original_name || "Photo";
        img.loading = "lazy";
        img.addEventListener("click", () => openLightbox(msg.preview_url || msg.file_url, msg.original_name || ""));
        tile.appendChild(img);
      } else if (msg.msg_type === "video") {
        const vid = document.createElement("video");
        vid.className = "gallery-media";
        vid.src = msg.file_url;
        vid.controls = true;
        vid.playsInline = true;
        vid.preload = "metadata";
        tile.appendChild(vid);
      } else {
        const icon = document.createElement("div");
        icon.className = "gallery-file-icon";
        icon.textContent = "📄";
        tile.appendChild(icon);
      }

      const meta = document.createElement("div");
      meta.className = "gallery-tile-meta";
      const nm = document.createElement("span");
      nm.className = "gallery-tile-name";
      nm.textContent = msg.original_name || msg.file_name || "File";
      const dl = createSaveActionEl(msg);
      meta.appendChild(nm);
      meta.appendChild(dl);
      tile.appendChild(meta);
      galleryGrid.appendChild(tile);
    }
  }

  galleryToggleBtn.addEventListener("click", () => {
    galleryOpen = !galleryOpen;
    galleryToggleBtn.classList.toggle("active-toggle", galleryOpen);
    chatArea.classList.toggle("hidden", galleryOpen);
    galleryView.classList.toggle("hidden", !galleryOpen);
    if (galleryOpen) renderGallery();
  });

  galleryTabs.forEach((btn) => {
    btn.addEventListener("click", () => {
      galleryTab = btn.dataset.gtab;
      galleryTabs.forEach((b) => b.classList.toggle("active", b === btn));
      renderGallery();
    });
  });

  // Render message (routes batched items into grouped albums)
  function renderMessage(msg, notify = false, skipCacheSave = false) {
    if (!msg || typeof msg.id === "undefined") return false;
    if (msg.id > lastMsgId) lastMsgId = msg.id;
    if (messagesById.has(msg.id)) return false;

    messagesById.set(msg.id, msg);
    if (!skipCacheSave) saveCachedMessages();
    emptyState.classList.add("hidden");

    if (msg.batch_id) {
      if (!batchesById.has(msg.batch_id)) batchesById.set(msg.batch_id, []);
      batchesById.get(msg.batch_id).push(msg);
      renderOrUpdateBatchCard(msg.batch_id);
      if (galleryOpen && msg.file_url) renderGallery();
      if (notify && batchesById.get(msg.batch_id).length === 1) maybeNotify(msg);
      return true;
    }

    const isMe = msg.sender === deviceName;
    const row = document.createElement("div");
    row.className = `msg-row ${isMe ? "me" : "other"}`;
    row.id = `msg-${msg.id}`;

    const card = document.createElement("div");
    card.className = "msg-card";

    const head = document.createElement("div");
    head.className = "msg-head";
    const senderEl = document.createElement("span");
    senderEl.className = "msg-sender";
    senderEl.textContent = msg.sender;
    const timeEl = document.createElement("span");
    timeEl.textContent = formatTime(msg.created_at);
    head.appendChild(senderEl);
    head.appendChild(timeEl);
    card.appendChild(head);

    if (msg.msg_type === "image" && msg.file_url) {
      const img = document.createElement("img");
      img.className = "media-img";
      img.src = msg.thumb_url || msg.preview_url || msg.file_url;
      img.alt = msg.original_name || "Image";
      img.loading = "lazy";
      img.addEventListener("click", () => openLightbox(msg.preview_url || msg.file_url, msg.original_name || "", msg.file_url, msg.original_name || "photo"));
      card.appendChild(img);
    } else if (msg.msg_type === "video" && msg.file_url) {
      const video = document.createElement("video");
      video.className = "media-video";
      video.src = msg.file_url;
      video.controls = true;
      video.playsInline = true;
      video.preload = "metadata";
      card.appendChild(video);
    } else if (msg.msg_type === "file" && msg.file_url) {
      const fcard = document.createElement("div");
      fcard.className = "file-card";
      const icon = document.createElement("div");
      icon.className = "file-icon";
      icon.textContent = "📄";
      const meta = document.createElement("div");
      meta.className = "file-meta";
      const nameDiv = document.createElement("div");
      nameDiv.className = "file-name";
      nameDiv.textContent = msg.original_name || msg.file_name;
      const sizeDiv = document.createElement("div");
      sizeDiv.className = "file-size";
      sizeDiv.textContent = formatBytes(msg.file_size);
      meta.appendChild(nameDiv);
      meta.appendChild(sizeDiv);
      fcard.appendChild(icon);
      fcard.appendChild(meta);
      card.appendChild(fcard);
    }

    if (msg.content) {
      const textEl = document.createElement("div");
      textEl.className = "msg-text";
      textEl.innerHTML = linkify(msg.content);
      card.appendChild(textEl);
    }

    const actions = document.createElement("div");
    actions.className = "msg-actions";

    if (msg.content) {
      const copyBtn = document.createElement("button");
      copyBtn.className = "mini-btn";
      copyBtn.type = "button";
      copyBtn.textContent = "Copy";
      copyBtn.addEventListener("click", async () => {
        const ok = await copyText(msg.content);
        if (ok) {
          copyBtn.textContent = "Copied ✓";
          showToast("Copied to clipboard");
          setTimeout(() => (copyBtn.textContent = "Copy"), 1200);
        }
      });
      actions.appendChild(copyBtn);
    }

    if (msg.file_url) {
      actions.appendChild(createSaveActionEl(msg));
    }

    const delBtn = document.createElement("button");
    delBtn.className = "mini-btn del";
    delBtn.type = "button";
    delBtn.textContent = "Delete";
    delBtn.addEventListener("click", () => {
      if (msg.file_url) {
        openConfirm({
          title: "Delete File",
          desc: `Remove "${msg.original_name || "this file"}" from chat only, or also delete it from your PC's downloads folder?`,
          keepLabel: "Remove from Chat Only",
          deleteLabel: "Delete File from PC Too",
          onChoice: async (choice) => {
            await fetch(`/api/messages/${msg.id}?delete_file=${choice === "delete_disk"}`, { method: "DELETE" });
          },
        });
      } else {
        fetch(`/api/messages/${msg.id}`, { method: "DELETE" }).catch(() => showToast("Could not delete"));
      }
    });
    actions.appendChild(delBtn);

    card.appendChild(actions);
    row.appendChild(card);
    if (!matchesFilter(msg)) row.classList.add("hidden");
    maybeInsertDateDivider(msg.created_at);
    messagesList.appendChild(row);

    if (galleryOpen && msg.file_url) renderGallery();
    if (notify) maybeNotify(msg);
    return true;
  }

  let syncing = false;
  async function syncMessages(full = false) {
    if (syncing) return;
    syncing = true;
    try {
      const url = !full && lastMsgId > 0 ? `/api/messages?after_id=${lastMsgId}` : "/api/messages";
      const res = await fetch(url, { cache: "no-store" });
      if (!res.ok) return;
      const data = await res.json();
      let added = false;
      for (const msg of (data.messages || [])) {
        if (renderMessage(msg, !full && lastMsgId > 0)) added = true;
      }
      if (messagesById.size === 0) emptyState.classList.remove("hidden");
      if (added || full) scrollToBottom();
    } catch {} finally {
      syncing = false;
    }
  }

  // Presence & Rock-Solid WebSocket (never self-disconnects during uploads)
  let onlineDevices = [];
  let activityTimer = null;
  let disconnectGraceTimer = null;

  function renderPresence(forceOffline = false) {
    if (forceOffline) {
      connDot.className = "conn-dot offline";
      connText.textContent = "PC Offline — Reconnecting...";
      if (offlineBanner) {
        const queued = getOutbox().length;
        offlineBannerText.textContent = queued > 0
          ? `PC is offline. ${queued} message${queued === 1 ? "" : "s"} queued to send when back online.`
          : "PC is offline or sleeping. Cached chat is shown below.";
        offlineBanner.classList.remove("hidden");
      }
      return;
    }
    if (!ws || ws.readyState !== WebSocket.OPEN) {
      return;
    }
    clearTimeout(disconnectGraceTimer);
    disconnectGraceTimer = null;
    if (offlineBanner) offlineBanner.classList.add("hidden");
    connDot.className = "conn-dot online";
    const unique = Array.from(new Set(onlineDevices.filter(Boolean)));
    connText.textContent = unique.length > 0
      ? `${unique.join(", ")} (${onlineDevices.length} online)`
      : "Connected (Home Wi-Fi)";
  }

  function showActivity(device, status, detail) {
    clearTimeout(activityTimer);
    if (!status || status === "idle") { activityBar.classList.add("hidden"); return; }
    activityBar.textContent = status === "typing"
      ? `${device} is typing...`
      : `${device} is sending ${detail || "files..."}`;
    activityBar.classList.remove("hidden");
    activityTimer = setTimeout(() => activityBar.classList.add("hidden"), 4500);
  }

  let ws = null;
  let pingTimer = null;
  let pongTimeout = null;
  let reconnectTimer = null;
  let fallbackPollTimer = null;
  let reconnectDelay = 800;
  let hadConnectedOnce = false;
  let sending = false;

  function startFallbackPolling() {
    if (fallbackPollTimer) return;
    fallbackPollTimer = setInterval(() => {
      if (!ws || ws.readyState !== WebSocket.OPEN) syncMessages(false);
    }, 4000);
  }

  function stopFallbackPolling() {
    if (fallbackPollTimer) { clearInterval(fallbackPollTimer); fallbackPollTimer = null; }
  }

  function clearWsTimers() {
    clearInterval(pingTimer); pingTimer = null;
    clearTimeout(pongTimeout); pongTimeout = null;
  }

  function scheduleReconnect() {
    if (reconnectTimer) return;
    if (!disconnectGraceTimer) {
      disconnectGraceTimer = setTimeout(() => {
        disconnectGraceTimer = null;
        if (!ws || ws.readyState !== WebSocket.OPEN) renderPresence(true);
      }, 3000);
    }
    startFallbackPolling();
    const delay = reconnectDelay;
    reconnectDelay = Math.min(reconnectDelay * 1.6, 3000);
    reconnectTimer = setTimeout(() => { reconnectTimer = null; connectWS(); }, delay);
  }

  function connectWS() {
    if (ws && (ws.readyState === WebSocket.OPEN || ws.readyState === WebSocket.CONNECTING)) return;
    clearWsTimers();
    const proto = location.protocol === "https:" ? "wss:" : "ws:";
    try { ws = new WebSocket(`${proto}//${location.host}/ws`); }
    catch { scheduleReconnect(); return; }

    ws.onopen = () => {
      reconnectDelay = 800;
      stopFallbackPolling();
      sendWsJson({ type: "hello", device: deviceName });
      renderPresence();
      if (hadConnectedOnce) showToast("Reconnected");
      hadConnectedOnce = true;
      flushOutbox();
      syncMessages(lastMsgId === 0);

      pingTimer = setInterval(() => {
        if (!ws || ws.readyState !== WebSocket.OPEN || sending) return;
        sendWsJson({ type: "ping" });
        clearTimeout(pongTimeout);
        pongTimeout = setTimeout(() => {
          if (sending) return;
          if (ws) { try { ws.close(); } catch {} }
        }, 20000);
      }, 25000);
    };

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        if (data.type === "pong") { clearTimeout(pongTimeout); return; }
        if (data.type === "presence") { onlineDevices = data.devices || []; renderPresence(); return; }
        if (data.type === "activity") { showActivity(data.device, data.status, data.detail); return; }
        if (data.type === "new_message" && data.message) {
          if (renderMessage(data.message, true)) scrollToBottom();
          if (data.message.sender !== deviceName) activityBar.classList.add("hidden");
        } else if (data.type === "message_updated" && data.message) {
          updateMessageRecord(data.message);
        } else if (data.type === "delete_message") {
          const old = messagesById.get(data.id);
          messagesById.delete(data.id);
          saveCachedMessages();
          const el = document.getElementById(`msg-${data.id}`);
          if (el) el.remove();
          if (old && old.batch_id && batchesById.has(old.batch_id)) {
            const rem = batchesById.get(old.batch_id).filter((m) => m.id !== data.id);
            if (rem.length) { batchesById.set(old.batch_id, rem); renderOrUpdateBatchCard(old.batch_id); }
            else { batchesById.delete(old.batch_id); document.getElementById(`batch-${old.batch_id}`)?.remove(); }
          }
          if (messagesById.size === 0) emptyState.classList.remove("hidden");
          if (galleryOpen) renderGallery();
        } else if (data.type === "delete_batch") {
          (data.ids || []).forEach((id) => messagesById.delete(id));
          saveCachedMessages();
          batchesById.delete(data.batch_id);
          document.getElementById(`batch-${data.batch_id}`)?.remove();
          if (messagesById.size === 0) emptyState.classList.remove("hidden");
          if (galleryOpen) renderGallery();
        } else if (data.type === "clear_chat") {
          messagesById.clear();
          saveCachedMessages();
          batchesById.clear();
          messagesList.innerHTML = "";
          lastMsgId = 0;
          lastRenderedDateKey = "";
          emptyState.classList.remove("hidden");
          if (galleryOpen) renderGallery();
        }
      } catch {}
    };

    ws.onclose = () => { clearWsTimers(); ws = null; scheduleReconnect(); };
    ws.onerror = () => { clearWsTimers(); if (ws) { try { ws.close(); } catch {} } };
  }

  function wakeReconnect() {
    syncMessages(false);
    if (!ws || ws.readyState !== WebSocket.OPEN) {
      reconnectDelay = 800;
      clearTimeout(reconnectTimer);
      reconnectTimer = null;
      connectWS();
    }
  }

  window.addEventListener("online", wakeReconnect);
  window.addEventListener("focus", wakeReconnect);
  document.addEventListener("visibilitychange", () => { if (!document.hidden) wakeReconnect(); });
  if (retryConnBtn) retryConnBtn.addEventListener("click", wakeReconnect);

  let lastTypingSent = 0;
  function notifyTyping() {
    const now = Date.now();
    if (now - lastTypingSent < 2500) return;
    lastTypingSent = now;
    sendWsJson({ type: "activity", device: deviceName, status: "typing", detail: "" });
  }

  // Pre-send Preview Tray
  let pendingFiles = [];
  let pendingCounter = 1;

  function stageFiles(fileList) {
    const incoming = Array.from(fileList || []);
    if (!incoming.length) return;
    for (const file of incoming) {
      const mime = file.type || "";
      const name = file.name || "attachment";
      const isImage = mime.startsWith("image/") || /\.(jpe?g|png|gif|webp|heic|heif|bmp|svg)$/i.test(name);
      const isVideo = mime.startsWith("video/") || /\.(mp4|mov|m4v|webm|avi|mkv|3gp)$/i.test(name);
      const isHeic = /\.(heic|heif)$/i.test(name);
      const previewUrl = ((isImage && !isHeic) || isVideo) ? URL.createObjectURL(file) : null;
      pendingFiles.push({ id: pendingCounter++, file, previewUrl, isImage, isVideo, isHeic });
    }
    renderPendingTray();
    msgInput.focus();
  }

  function removePending(id) {
    const idx = pendingFiles.findIndex((p) => p.id === id);
    if (idx === -1) return;
    if (pendingFiles[idx].previewUrl) URL.revokeObjectURL(pendingFiles[idx].previewUrl);
    pendingFiles.splice(idx, 1);
    renderPendingTray();
  }

  function clearPending() {
    for (const item of pendingFiles) {
      if (item.previewUrl) URL.revokeObjectURL(item.previewUrl);
    }
    pendingFiles = [];
    renderPendingTray();
  }

  function renderPendingTray() {
    previewGrid.innerHTML = "";
    if (!pendingFiles.length) { previewTray.classList.add("hidden"); return; }
    previewTray.classList.remove("hidden");
    const count = pendingFiles.length;
    previewTitle.textContent = count > 1
      ? `Sending as 1 album (${count} items) — tap photo to inspect`
      : `Ready to send (1 item) — tap photo to inspect`;

    for (const item of pendingFiles) {
      const card = document.createElement("div");
      card.className = "preview-item";
      const thumbWrap = document.createElement("div");
      thumbWrap.className = "preview-thumb-wrap";
      if (item.isImage && item.previewUrl) {
        const img = document.createElement("img");
        img.src = item.previewUrl;
        img.alt = item.file.name || "Photo preview";
        thumbWrap.appendChild(img);
        thumbWrap.addEventListener("click", () => openLightbox(item.previewUrl, `${item.file.name || "Photo"} (${formatBytes(item.file.size)})`));
      } else if (item.isVideo && item.previewUrl) {
        const vid = document.createElement("video");
        vid.src = item.previewUrl;
        vid.muted = true;
        vid.playsInline = true;
        vid.preload = "metadata";
        thumbWrap.appendChild(vid);
      } else if (item.isHeic) {
        const badge = document.createElement("div");
        badge.className = "preview-badge";
        badge.textContent = "HEIC";
        badge.style.fontSize = "13px";
        badge.style.fontWeight = "700";
        thumbWrap.appendChild(badge);
      } else {
        const badge = document.createElement("div");
        badge.className = "preview-badge";
        badge.textContent = "📄";
        thumbWrap.appendChild(badge);
      }

      const rmBtn = document.createElement("button");
      rmBtn.className = "preview-remove";
      rmBtn.type = "button";
      rmBtn.textContent = "✕";
      rmBtn.addEventListener("click", (e) => { e.stopPropagation(); removePending(item.id); });

      const meta = document.createElement("div");
      meta.className = "preview-meta";
      const nm = document.createElement("div");
      nm.className = "preview-name";
      nm.textContent = item.file.name || "File";
      const sz = document.createElement("div");
      sz.className = "preview-size";
      sz.textContent = formatBytes(item.file.size);
      meta.appendChild(nm);
      meta.appendChild(sz);

      card.appendChild(thumbWrap);
      card.appendChild(rmBtn);
      card.appendChild(meta);
      previewGrid.appendChild(card);
    }
  }

  clearPendingBtn.addEventListener("click", clearPending);

  // Ultra-Fast Zero-Copy Turbo Uploader with Cancel Support
  const CHUNK_THRESHOLD = 16 * 1024 * 1024;
  const CHUNK_SIZE = 4 * 1024 * 1024;
  const PARALLEL_FILES = 4;
  const PARALLEL_CHUNKS = 2;

  let uploadAborted = false;
  let uploadAbortController = null;
  const activeXhrs = new Set();
  const activeChunkIds = new Set();

  cancelUploadBtn.addEventListener("click", async () => {
    uploadAborted = true;
    if (uploadAbortController) {
      try { uploadAbortController.abort(); } catch {}
    }
    for (const xhr of Array.from(activeXhrs)) {
      try { xhr.abort(); } catch {}
    }
    activeXhrs.clear();
    const ids = Array.from(activeChunkIds);
    activeChunkIds.clear();
    for (const uid of ids) {
      fetch(`/api/upload/${uid}`, { method: "DELETE" }).catch(() => {});
    }
    uploadBar.classList.add("hidden");
    sendWsJson({ type: "activity", device: deviceName, status: "idle", detail: "" });
    showToast("Upload cancelled");
  });

  function uploadRawFile(file, caption, batchId, onProgress) {
    return new Promise((resolve, reject) => {
      if (uploadAborted) return reject(new Error("Cancelled"));
      const xhr = new XMLHttpRequest();
      activeXhrs.add(xhr);
      xhr.open("POST", "/api/upload/raw");
      xhr.setRequestHeader("X-File-Name", encodeURIComponent(file.name || "file"));
      xhr.setRequestHeader("X-Sender", encodeURIComponent(deviceName));
      xhr.setRequestHeader("X-Mime-Type", file.type || "application/octet-stream");
      if (caption) xhr.setRequestHeader("X-Caption", encodeURIComponent(caption));
      if (batchId) xhr.setRequestHeader("X-Batch-Id", encodeURIComponent(batchId));
      xhr.upload.onprogress = (e) => { if (e.lengthComputable) onProgress(e.loaded); };
      xhr.onload = () => {
        activeXhrs.delete(xhr);
        if (xhr.status >= 200 && xhr.status < 300) {
          onProgress(file.size);
          try {
            const resp = JSON.parse(xhr.responseText);
            if (resp.message && renderMessage(resp.message, false)) scrollToBottom();
          } catch {}
          resolve();
        } else {
          reject(new Error(xhr.responseText || "Upload error"));
        }
      };
      xhr.onabort = () => { activeXhrs.delete(xhr); reject(new Error("Cancelled")); };
      xhr.onerror = () => { activeXhrs.delete(xhr); reject(new Error("Network error")); };
      xhr.send(file);
    });
  }

  async function uploadChunkedFile(file, caption, batchId, onProgress) {
    if (uploadAborted) throw new Error("Cancelled");
    const initRes = await fetch("/api/upload/init", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      signal: uploadAbortController?.signal,
      body: JSON.stringify({
        filename: file.name,
        size: file.size,
        mime_type: file.type || "",
        sender: deviceName,
        caption: caption || "",
        batch_id: batchId || "",
        chunk_size: CHUNK_SIZE,
      }),
    });
    if (!initRes.ok) throw new Error("Failed to init upload");
    const { upload_id } = await initRes.json();
    activeChunkIds.add(upload_id);

    const totalChunks = Math.ceil(file.size / CHUNK_SIZE);
    const chunkProgress = new Array(totalChunks).fill(0);
    let nextChunk = 0;

    async function chunkWorker() {
      while (nextChunk < totalChunks && !uploadAborted) {
        const idx = nextChunk++;
        const start = idx * CHUNK_SIZE;
        const end = Math.min(start + CHUNK_SIZE, file.size);
        const blob = file.slice(start, end);

        let ok = false;
        for (let attempt = 0; attempt < 5; attempt++) {
          if (uploadAborted) throw new Error("Cancelled");
          try {
            const r = await fetch(`/api/upload/chunk/${upload_id}/${idx}`, {
              method: "PUT",
              body: blob,
              signal: uploadAbortController?.signal,
            });
            if (r.ok) { ok = true; break; }
          } catch {}
          if (uploadAborted) throw new Error("Cancelled");
          await new Promise((res) => setTimeout(res, 500 * (attempt + 1)));
        }
        if (!ok) throw new Error(`Chunk ${idx + 1} failed`);
        chunkProgress[idx] = end - start;
        onProgress(chunkProgress.reduce((a, b) => a + b, 0));
      }
    }

    try {
      await Promise.all(Array.from({ length: Math.min(PARALLEL_CHUNKS, totalChunks) }, () => chunkWorker()));
      if (uploadAborted) throw new Error("Cancelled");
      const doneRes = await fetch(`/api/upload/complete/${upload_id}`, {
        method: "POST",
        signal: uploadAbortController?.signal,
      });
      if (!doneRes.ok) throw new Error("Failed to complete upload");
      const doneData = await doneRes.json();
      if (doneData.message && renderMessage(doneData.message, false)) scrollToBottom();
    } finally {
      activeChunkIds.delete(upload_id);
    }
  }

  async function sendBatch(batch, caption) {
    sending = true;
    uploadAborted = false;
    uploadAbortController = new AbortController();
    let wakeLock = null;
    try { if ("wakeLock" in navigator) wakeLock = await navigator.wakeLock.request("screen").catch(() => null); } catch {}

    const batchId = batch.length >= 2 ? makeBatchId() : "";
    const totalBytes = batch.reduce((sum, item) => sum + (item.file.size || 0), 0) || 1;
    const perFileBytes = new Array(batch.length).fill(0);
    const startTs = performance.now();
    let lastActivityBroadcast = 0;

    uploadBar.classList.remove("hidden");
    uploadLabel.textContent = `Sending ${batch.length} ${batch.length === 1 ? "file" : "files"}...`;
    uploadStats.textContent = "0%";
    uploadFill.style.width = "0%";

    function updateAggregateProgress() {
      const done = perFileBytes.reduce((a, b) => a + b, 0);
      const pct = Math.min(100, Math.round((done / totalBytes) * 100));
      const elapsedSec = Math.max(0.15, (performance.now() - startTs) / 1000);
      const speedBps = done / elapsedSec;
      const speedMbps = (speedBps / (1024 * 1024)).toFixed(1);
      const eta = speedBps > 0 ? formatEta((totalBytes - done) / speedBps) : "";
      uploadFill.style.width = `${pct}%`;
      uploadStats.textContent = `${pct}% • ${speedMbps} MB/s${eta ? " • " + eta : ""}`;

      const now = Date.now();
      if (now - lastActivityBroadcast > 1000) {
        lastActivityBroadcast = now;
        sendWsJson({
          type: "activity",
          device: deviceName,
          status: "uploading",
          detail: batch.length === 1 ? `${batch[0].file.name} (${pct}%)` : `${batch.length} items (${pct}%)`,
        });
      }
    }

    let nextIndex = 0;
    let successCount = 0;
    async function worker() {
      while (nextIndex < batch.length) {
        const i = nextIndex++;
        const file = batch[i].file;
        const cap = i === 0 ? caption : "";
        const onProg = (loaded) => {
          perFileBytes[i] = Math.min(loaded, file.size);
          updateAggregateProgress();
        };
        try {
          if (file.size > CHUNK_THRESHOLD) {
            await uploadChunkedFile(file, cap, batchId, onProg);
          } else {
            await uploadRawFile(file, cap, batchId, onProg);
          }
          successCount++;
        } catch {
          showToast(`Failed to send ${file.name}`);
        }
      }
    }

    try {
      await Promise.all(Array.from({ length: Math.min(PARALLEL_FILES, batch.length) }, () => worker()));
      sendWsJson({ type: "activity", device: deviceName, status: "idle", detail: "" });
      if (successCount > 0) showToast(`Sent ${successCount} ${successCount === 1 ? "item" : "items"} ✓`);
    } finally {
      uploadBar.classList.add("hidden");
      if (wakeLock) { try { await wakeLock.release(); } catch {} }
      sending = false;
    }
  }

  async function sendCurrent() {
    if (sending) return;
    const text = msgInput.value.trim();

    if (pendingFiles.length > 0) {
      const batch = [...pendingFiles];
      msgInput.value = "";
      msgInput.style.height = "auto";
      clearPending();
      await sendBatch(batch, text);
      return;
    }

    if (!text) return;
    msgInput.value = "";
    msgInput.style.height = "auto";
    msgInput.focus();
    try {
      const res = await fetch("/api/message", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ sender: deviceName, content: text }),
      });
      if (!res.ok) throw new Error();
      const data = await res.json();
      if (data.message && renderMessage(data.message, false)) scrollToBottom();
    } catch {
      const queue = getOutbox();
      queue.push({ sender: deviceName, content: text, ts: Date.now() });
      setOutbox(queue);
      renderPresence(true);
      showToast("PC offline — queued to send automatically");
    }
  }

  sendBtn.addEventListener("click", sendCurrent);
  msgInput.addEventListener("input", () => {
    msgInput.style.height = "auto";
    msgInput.style.height = Math.min(msgInput.scrollHeight, 150) + "px";
    if (msgInput.value.trim()) notifyTyping();
  });
  msgInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey && !isMobileUA) {
      e.preventDefault();
      sendCurrent();
    }
  });

  attachBtn.addEventListener("click", () => fileInput.click());
  fileInput.addEventListener("change", () => { if (fileInput.files.length) { stageFiles(fileInput.files); fileInput.value = ""; } });
  attachFileBtn.addEventListener("click", () => anyFileInput.click());
  anyFileInput.addEventListener("change", () => { if (anyFileInput.files.length) { stageFiles(anyFileInput.files); anyFileInput.value = ""; } });

  document.addEventListener("paste", (e) => {
    const items = e.clipboardData?.items;
    if (!items) return;
    const files = [];
    for (const item of items) {
      if (item.kind === "file") {
        const f = item.getAsFile();
        if (f) files.push(f);
      }
    }
    if (files.length) {
      e.preventDefault();
      stageFiles(files);
      showToast("Added to preview — press Send to confirm");
    }
  });

  let dragDepth = 0;
  window.addEventListener("dragenter", (e) => { e.preventDefault(); dragDepth++; dropOverlay.classList.remove("hidden"); });
  window.addEventListener("dragleave", (e) => { e.preventDefault(); dragDepth--; if (dragDepth <= 0) { dragDepth = 0; dropOverlay.classList.add("hidden"); } });
  window.addEventListener("dragover", (e) => e.preventDefault());
  window.addEventListener("drop", (e) => {
    e.preventDefault();
    dragDepth = 0;
    dropOverlay.classList.add("hidden");
    if (e.dataTransfer?.files?.length) stageFiles(e.dataTransfer.files);
  });

  // Connect Phone QR modal (QR visible immediately; IP stays optional)
  let ipVisible = false;

  function updatePrivacyModalDisplay() {
    if (latestInfo && qrImg) {
      qrImg.src = latestInfo.qr_data_url || `/api/qr?url=${encodeURIComponent(latestInfo.lan_url)}&t=${Date.now()}`;
      qrImg.classList.remove("hidden");
    }
    if (ipVisible && latestInfo) {
      lanUrlText.textContent = latestInfo.lan_url;
      localUrlText.textContent = latestInfo.local_url;
      toggleIpBtn.textContent = "Hide IP";
    } else {
      lanUrlText.textContent = "•••.•••.•••.•••:••••";
      localUrlText.textContent = "••••••.local:••••";
      toggleIpBtn.textContent = "Show IP";
    }
  }

  function resetPrivacyModal() { ipVisible = false; updatePrivacyModalDisplay(); }
  connectBtn.addEventListener("click", async () => { qrModal.classList.remove("hidden"); await loadServerInfo(); updatePrivacyModalDisplay(); });
  toggleIpBtn.addEventListener("click", async () => { if (!latestInfo) await loadServerInfo(); ipVisible = !ipVisible; updatePrivacyModalDisplay(); });
  closeQrBtn.addEventListener("click", () => { qrModal.classList.add("hidden"); resetPrivacyModal(); });
  qrModal.addEventListener("click", (e) => { if (e.target === qrModal) { qrModal.classList.add("hidden"); resetPrivacyModal(); } });

  copyUrlBtn.addEventListener("click", async () => {
    if (!latestInfo) await loadServerInfo();
    if (await copyText(latestInfo?.lan_url || "")) {
      copyUrlBtn.textContent = "Copied ✓";
      showToast("Link copied");
      setTimeout(() => (copyUrlBtn.textContent = "Copy Link"), 1200);
    }
  });
  copyLocalBtn.addEventListener("click", async () => {
    if (!latestInfo) await loadServerInfo();
    if (await copyText(latestInfo?.local_url || "")) {
      copyLocalBtn.textContent = "Copied ✓";
      showToast("Local link copied");
      setTimeout(() => (copyLocalBtn.textContent = "Copy"), 1200);
    }
  });

  closeLightbox.addEventListener("click", () => lightbox.classList.add("hidden"));
  lightbox.addEventListener("click", (e) => { if (e.target === lightbox) lightbox.classList.add("hidden"); });
  document.addEventListener("keydown", (e) => {
    if (!lightbox.classList.contains("hidden") && lightboxItems.length > 1) {
      if (e.key === "ArrowLeft") showLightboxAt(lightboxIndex - 1);
      if (e.key === "ArrowRight") showLightboxAt(lightboxIndex + 1);
    }
    if (e.key === "Escape") {
      lightbox.classList.add("hidden");
      themeModal.classList.add("hidden");
      settingsModal.classList.add("hidden");
      albumModal.classList.add("hidden");
      activeAlbumBatchId = null;
      closeConfirm();
      if (!qrModal.classList.contains("hidden")) { qrModal.classList.add("hidden"); resetPrivacyModal(); }
    }
  });

  // First-time Interactive Hints Tour
  const TOUR_STEPS = [
    {
      title: "Connect Your Phone",
      body: "On Windows, click Connect Phone -> Show QR Code and scan it with your iPhone or Android on the same Home Wi-Fi.",
    },
    {
      title: "Preview & Grouped Albums",
      body: "Selected or pasted photos always appear in a preview tray first. Sending multiple photos groups them into one clean album message.",
    },
    {
      title: "Customize Anytime",
      body: "Use the Theme button to switch between Light Orange Gradient and Full Dark Mode, and Settings to change your save folder anytime.",
    },
  ];
  let tourIndex = 0;

  function renderTour() {
    const s = TOUR_STEPS[tourIndex];
    tourStepLabel.textContent = `Tip ${tourIndex + 1} of ${TOUR_STEPS.length}`;
    tourTitle.textContent = s.title;
    tourBody.textContent = s.body;
    tourNextBtn.textContent = tourIndex === TOUR_STEPS.length - 1 ? "Got it!" : "Next";
    tourDots.innerHTML = "";
    TOUR_STEPS.forEach((_, idx) => {
      const dot = document.createElement("span");
      dot.className = `tour-dot${idx === tourIndex ? " active" : ""}`;
      tourDots.appendChild(dot);
    });
  }

  function startTour() {
    tourIndex = 0;
    renderTour();
    tourCard.classList.remove("hidden");
  }

  function endTour() {
    tourCard.classList.add("hidden");
    localStorage.setItem("mndrehs_tour_done", "1");
  }

  tourSkipBtn.addEventListener("click", endTour);
  tourNextBtn.addEventListener("click", () => {
    if (tourIndex + 1 >= TOUR_STEPS.length) endTour();
    else { tourIndex++; renderTour(); }
  });

  loadCachedMessages();
  if (!isMobileUA) {
    qrModal.classList.remove("hidden");
  }
  loadServerInfo().then(() => {
    if (!qrModal.classList.contains("hidden")) updatePrivacyModalDisplay();
  });
  syncMessages(true);
  connectWS();
})();
