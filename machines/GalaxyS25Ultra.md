# Galaxy S25 Ultra (`SM-S938U`)

Personal Android phone setup, UI preferences, app defaults, backup rules, and remote-control notes from Fedora (`BD-1`). Recorded after the 2026-12-21 cleanup and reorganization so future phone setups or refreshes stay consistent without rediscovering every knob.

## General Preferences & Style

- **System language:** Always **English** (same across all phones and PCs).
- **Visual aesthetic:**
  - Pure OLED black wallpaper with the **GeekendZone** logo in the upper-right — keep the logo area completely unobstructed on every Home Screen page.
  - **No app labels** on the Home Screen (`Show app labels on Home screen` = OFF).
  - **Native One UI styling only** — use `Wallpaper and style → Color palette` (or Samsung's official `Good Lock → Theme Park`) rather than third-party launchers or animated 3D live wallpapers, to preserve battery and smoothness.
  - **App icon badges:** `Dot` (instead of `Number`) so noisy counters (YouTube, Google, ntfy) stay visually calm on OLED black.
- **Home screen guardrails** (`Home screen settings`):
  - Grid: `5×6` Home screen, `5 columns` Apps screen (vertical alphabetical), `4×4` Folder grid.
  - `Add new apps to Home screen` = **OFF** — newly installed apps land only in the App Drawer and never clutter the 3 Home Screens.
  - `Lock Home screen layout` = **ON** — prevents accidental icon moves once arranged.

## Home Screen Layout (3 Pages + Fixed Dock)

### Fixed Dock (all pages)
`Phone` · `Email` · `WhatsApp` · `Messages` · `Telegram`

### Page 1 (Left) — Social, Commerce & Cloud/Files
| Row | Apps |
| :--- | :--- |
| Chats | `Google Chat` · `Messenger` · `Teams` |
| Social | `Instagram` · `LinkedIn` · `Facebook` · `X` |
| Commerce | `Amazon Shopping` · `eBay` · `Costco` · `Walmart` |
| Files & Photos | `Google Drive` · `OneDrive` · `Google Photos` · `Immich` · `My Files` |

### Page 2 (Center / Default Home) — Daily Drivers (`5×4` full rows)
| Row | Apps |
| :--- | :--- |
| Smart Home & Calendar | *Direct contact 1* · `Calendar` · `Home Assistant` · `Google Home` · `SmartThings` |
| Utilities & Quick Folder | *Direct contact 2* · `RealCalc` · `Keep` · `Maps` · *Quick folder (Cars / Family)* |
| AI & Dev | `Claude Duet` · `Claude` · `Gemini` · `Herdr` · `Translate` |
| Thumb Reach | `YouTube Music` · `Chrome` · `YouTube` · `Camera` · `Settings` |

### Page 3 (Right) — Health, Pickleball, Finance, Security & HomeLab
| Row | Apps |
| :--- | :--- |
| Health & Sport | `Health` folder · `Pickleball` folder |
| Finance | `Bank of America` · `Capital One` · `Fidelity` · `Google Wallet` |
| Security | `Microsoft Authenticator` · `Bitwarden` |
| HomeLab & Network | `WireGuard` · `Proxmox` · `GitHub` · `UniFi` · `ntfy` |

## App Drawer Organization (16 Folders, 0 Loose Apps)

Keep `Google Apps` and `Samsung Apps` as familiar vendor folders (muscle memory) and group everything else strictly by function in alphabetical order:

`AI` · `Cars & Travel` · `Commerce` · `Entertainment` · `Finance` · `Games` · `Google Apps` · `Health` · `HomeLab` · `Pickleball` · `Samsung Apps` · `Security` · `Smart Home` · `Social` · `Tools` · `Work`

### Chosen Default Apps (No Duplicates)
- **Photos / Gallery:** `Immich` (primary homelab backup) + `Google Photos` (fast local viewer & Drive sharing). `Samsung Gallery` disabled (`pm disable-user`), `Google Gallery` uninstalled.
  - *Note:* If Samsung Camera's in-app thumbnail preview is ever needed, re-enable with `adb shell pm enable com.sec.android.gallery3d` and hide from App Drawer instead.
- **Files:** `Samsung My Files` (`Files by Google` uninstalled).
- **Browser:** `Chrome` (`Samsung Internet` disabled).
- **Notes:** `Google Keep` (primary notes) + `Samsung Notes` kept for **S Pen** / screen-off memos.
- **Passwords & 2FA:** `Bitwarden` (`Samsung Pass` disabled), plus `Microsoft Authenticator`, `Google Authenticator`, `Duo Mobile`, `HID Mobile Access`, and `ActiveArmor` grouped under `Security`.
- **Find Device:** Keep both `Samsung Find` and `Google Find My Device`.
- **Rarely-used "just in case" apps:** Prefer Android's native **Archive** (`adb shell pm archive <pkg>`) for Play Store / Galaxy Store apps — keeps the icon and app data while freeing ~90% of storage. Apps restored via Samsung Smart Switch (`installerPackageName=com.samsung.android.scloud`) cannot be archived until updated by Play Store, so rely on Samsung **Deep Sleep** for those.

## Photo Backup & Storage Hygiene

- **Primary backup:** **Immich** on GeekLab LXC 118 (`http://192.168.68.88:2283` local/VPN, `https://photos.geekendzone.net` via Cloudflare Tunnel).
- **Immich Networking (why this matters):** Cloudflare's free plan enforces a **100 MB** upload limit (`HTTP 413`), causing large videos to retry in an infinite loop when routed through `photos.geekendzone.net`.
  - Enable **Settings → Networking → Automatic URL switching**:
    - **Local network (`SanSam`):** `http://192.168.68.88:2283`
    - **External network (top to bottom):**
      1. `http://192.168.68.88:2283` *(automatically used whenever WireGuard VPN is ON — no 100 MB cap)*
      2. `https://photos.geekendzone.net` *(fallback without VPN)*
  - Set Immich battery to **Unrestricted** (`dumpsys deviceidle whitelist +app.alextran.immich`) so background uploads complete reliably on home Wi-Fi.
- **Google Photos:** Keep **Backup OFF**; use only as a fast local viewer and sharing/Drive picker.
- **Camera retention policy:** Once Immich shows `Remainder = 0`, clear prior calendar years locally from `DCIM/Camera` while keeping the **current year** local for instant sharing and Google Drive uploads.
- **Periodic cleanup checklist:**
  - `adb shell pm trim-caches 999999999999` (safe system-wide cache trim)
  - Empty `.trash-storage`, `Android/.Trash`, and stale `.thumbnails`
  - Clear `WhatsApp/Media/*/Sent/` compressed outgoing copies
  - Prune old `DCIM/Screen recordings`, `Movies/Whatsapp`, and stale offline Netflix downloads (`Android/data/com.netflix.mediaclient/files/Download/.of`)

## Remote Control from Fedora (`BD-1`)

- Packages on `BD-1`:
  ```bash
  sudo dnf install -y android-tools
  sudo dnf copr enable -y zeno/scrcpy && sudo dnf install -y scrcpy
  ```
- Launch live mirror window (runs alongside `adb` automation):
  ```bash
  scrcpy --stay-awake --always-on-top --window-height=850 --window-title "Galaxy S25 Ultra"
  ```
- **Samsung One UI USB debugging gotcha:** If `adb devices` is empty while `lsusb` shows `04e8:6860` (MTP only), disable **Settings → Security and privacy → Auto Blocker** (or its *Block commands by USB cable* toggle) before enabling **Developer options → USB debugging**.
