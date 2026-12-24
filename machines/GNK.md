# GNK — the lab thin client (HP Chromebox G2, Debian 13)

**GNK** ("Gonk", the boxy power droid) is an HP Chromebox G2 (board KENCH) bought on eBay
for $35 in December 2026. It drives the electronics-lab monitor in place of the RPi:
desktop icons that wake, unlock and mirror **C2-B5** full screen over RDP, and an emergency
**T470** icon. How it was installed and provisioned, and the RDP scripts:
`geeklab-infra/chromebox/README.md`. Hardware, limits and upgrade options:
`geeklab-infra/docs/chromebox-g2-hardware.md`.

ChromeOS was replaced with **MrChromebox's UEFI Full ROM**, so most Chromebox quirks
(EC, firmware write protection) live in that hardware doc, not here.

## At a glance

| | |
| :--- | :--- |
| Hostname | `GNK` (installed as `chromebox`, renamed 2026-12-22) |
| Address | `192.168.68.75`, DHCP reservation on the Ethernet MAC `04:0e:3c:a0:be:96`; `ssh gnk` from GeekForge |
| Firmware | coreboot / **MrChromebox-2612.0** (UEFI Full ROM) |
| OS | Debian 13 (trixie), kernel 6.12, installed 2026-12-22 by the unattended USB |
| Desktop | LXQt on X11, SDDM autologin, theme `dark`, icon theme Papirus |
| User | `geekendzone`, NOPASSWD sudo, SSH key-only |
| CPU / RAM / disk | Celeron 3867U, 4 GB DDR4 (one slot empty), 32 GB M.2 2242 SATA |
| Network | Ethernet only (`eno0`); WiFi `wlp2s0` is present but unused |

## Desktop and apps (2026-12-22)

Trimmed like the T470 (`ThinkPadT470.md`, "App cleanup"): the box only shows RDP sessions
and a browser, so everything else from the LXQt task went.

- **Removed (58 packages, then autoremove):** LibreOffice, Thunderbird, Firefox ESR,
  HexChat, meteo-qt, qmmp, SMPlayer, mpv, XSane, printing (CUPS, cups-browsed,
  system-config-printer), ModemManager, Yelp, FeatherNotes, gucharmap, qps.
- **Kept on purpose during autoremove:** `xdg-desktop-portal` and `-gtk` (file dialogs in
  Chrome), the DejaVu fonts, `bubblewrap`. Before purging, every dependency of `lxqt`,
  `task-lxqt-desktop` and `task-desktop` was marked manual, because purging `qps` drags
  those metapackages out and autoremove would then take the whole desktop.
- **Added:** Google Chrome (Google's apt repo, `/etc/apt/sources.list.d/google-chrome.sources`),
  **herdr-app** (Herdr desktop, the main terminal), Alacritty 0.15 (Debian), FiraCode Nerd Font
  (`~/.local/share/fonts/FiraCode`).
- **One plain terminal only (Jose, 2026-12-22):** herdr-app is what he uses; Alacritty + herdr
  stays only as the system terminal (`x-terminal-emulator`, "open terminal here"). qterminal
  and xterm were purged; `lxqt-core` went with qterminal, so its dependencies were marked
  manual first.
- **Defaults:** browser `google-chrome.desktop` (`xdg-settings`), `x-terminal-emulator` →
  Alacritty, LXQt session `TERM=alacritty` and `BROWSER=google-chrome`, PCManFM-Qt's
  terminal Alacritty.
- **Panel launchers:** Chrome, Herdr (herdr-app), File Manager, C2-B5, T470.
- **Wallpaper:** `~/.local/share/backgrounds/geekendzone-1920x1080.png`, mode `zoom`. A 16:9
  crop of the T470's 3440x1440 GeekendZone wallpaper, logo shrunk onto black so the wordmark
  clears the 32 px bottom panel of the 1920x1080 lab monitor.
- The T470 icon used `gnome-fs-client`, which Papirus lacks (it showed a "?"); now
  `computer-laptop`, also fixed in the install payload.

## Suspend and Wake-on-LAN (2026-12-24)

GNK sits on the desk in Samuel's room and its fan is audible at night, so it suspends (S3).

- **`idle-suspend.service`** (`geeklab-infra/chromebox/payload/idle-suspend`) suspends after 30
  minutes without keyboard or mouse input. An open SSH session, a load above 0.5 or a `block` sleep
  inhibitor keeps it awake. After any wake the 30 minutes start again.
- **Wake it:** `wake-gnk && ssh gnk` (dotfiles, any host), or a key on the wired keyboard. The
  wireless mouse is left unable to wake it, so a bump at night does nothing. The magic packet is a
  LAN broadcast; off `192.168.68.0/24` the function sends it through GeekForge.
- **Asleep is not off:** a failed ping or SSH to `.75` means wake it first.
- **Keep it awake for unattended work:** `sudo systemctl stop idle-suspend` (back at the next boot
  or with `start`).
- Tested: SSH open blocked the suspend, idle suspended it, `wake-gnk` brought it back in seconds.
  The keyboard wake is enabled in the kernel but nobody has pressed a key yet.
- The sound card does not work, with or without suspend: `snd_soc_avs` finds no firmware at boot.

## Terminal: zsh + dotfiles + herdr

- `~/repos/dotfiles` cloned over HTTPS and `install.sh` run (Oh My Posh, yazi, the zsh
  plugins, herdr-yazi and herdr-sidebar). Login shell `/usr/bin/zsh`.
- **herdr 0.9.5**, the GeekForge binary, in `~/.local/bin`, **plus a symlink in
  `/usr/local/bin/herdr`.** LXQt is started by SDDM's `Xsession` through `zsh --login`,
  which never reads `~/.zshrc`, and the systemd user manager's `environment.d` PATH does not
  reach LXQt either. Without the symlink, Alacritty (`terminal.shell = herdr`) dies at once
  when launched from the panel. Same fix as GeekForge's `/usr/local/bin/herdr`.
- Tools from `~/.local/bin` (oh-my-posh, yazi) resolve inside herdr's zsh panes, not in a
  bare `ssh gnk 'cmd'`.

## herdr-app (Herdr desktop)

- **0.1.21, with herdr-core (`hc`) 0.1.23, copied from C2-B5** on 2026-12-22 (same as BD-1 and
  the T470): `~/.local/share/herdr-app/`, `~/.local/bin/herdr-core` (+ `hc`, `herdr-app`
  links), the menu entry `~/.local/share/applications/herdr-app.desktop` and its icon in
  `~/.local/share/icons/hicolor/scalable/apps/`. `herdr-app-config` applied
  (`dotfiles/docs/herdr-app.md`). Starting it turned on linger, so herdr-core outlives the login.
- **GPU:** herdr-app renders with Vulkan. `mesa-vulkan-drivers` was added; `vulkaninfo` shows
  the HD Graphics 610 (KBL GT1) on Mesa's ANV driver, Vulkan 1.4.
- `herdr-core`, `hc` and `herdr-app` are also linked into `/usr/local/bin`, for the same PATH
  reason as `herdr` above.

## GeekForge from Herdr, like BD-1 (2026-12-23)

- **GeekForge is saved as machine `geekforge` in both lists**, the app's (`hc machine ls`) and the
  TUI's (`herdr machine list`). They show different sessions: the app only shows herdr-core
  terminals. The sessions of `herdr.service` (the ones `term.geekendzone.net` shows) are reached
  with `herdr` in Alacritty, or by running `herdr` in a GeekForge terminal inside the app.
- **Key:** `~/.ssh/id_ed25519` (`geekendzone@GNK`), no passphrase. GeekForge's `authorized_keys`
  accepts it with `from="192.168.68.75"` only. GNK logs in to the desktop without a password, so
  whoever sits at it reaches GeekForge: Jose's choice. To revoke it, delete that line.

## FreeCAD and agents (2026-12-23)

- **FreeCAD 1.0.0** from Debian (`apt install freecad`, 212 packages, about 2 GB). A small box part
  with fillets built in 0.15 s; the open window uses about 320 MB. For small parts only: design and slicing
  stay on C2-B5. Files saved by a newer FreeCAD may not open cleanly in 1.0.0.
- **`claude` 2.1.358 and `agy` 1.6.4**, official installers, in `~/.local/bin`. `claude-yolo` and
  `agy-yolo` are the dotfiles aliases. Both need Jose's sign-in on first start. No skills or MCP
  servers installed.
- herdr integration `claude` (v11) installed. `antigravity-cli` needs `~/.gemini/config`, so run
  `herdr integration install antigravity-cli` after the first `agy` start.
- **Trap:** agy's installer appends a PATH line to `~/.zshrc`, which is the dotfiles repo's file.
  Reverted with `git checkout -- zsh/.zshrc`; the repo already sets that PATH.
