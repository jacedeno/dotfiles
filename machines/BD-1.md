# BD-1 — Jose's laptop, Fedora 45 + Windows 11

A Lenovo IdeaPad Slim 5 Ultra 14ILL11 bought on 2026-11-28 to replace the old BD-1 (a Dell
G16, sold 2026-11-20). It arrived on 2026-12-10 and was built the same day as a **mimic of
C2-B5**: same packages, Flatpaks, GNOME layout, dock, extensions, dotfiles and repos, minus
what only makes sense on C2-B5's desk. The plan and Jose's decisions behind it are in
`geeklab-infra/docs/bd1-ideapad-setup-plan.md`; remote access is in
`geeklab-infra/docs/bd1-remote-access.md`.

## Hardware

| | |
| :--- | :--- |
| Model | IdeaPad Slim 5 Ultra 14ILL11, machine type **83VX**, serial `PW0SQBTW` |
| CPU / RAM | Intel Core Ultra 7 256V (Lunar Lake), **16 GB soldered** (not upgradable) |
| GPU | Intel Arc (Core Ultra 200V). VA-API through `intel-media-driver` (iHD), checked with `vainfo` |
| Wi-Fi | **MediaTek MT7925** (Wi-Fi 7, 2x2), interface `wlp2s0`, hardware MAC `9c:7c:1e:a2:a7:c1` |
| Battery | `L25N4PF4`, 65 Wh design; 1 cycle and full capacity on arrival |
| BIOS | `UMCN26WW` (2026-09-10). Lenovo Vantage found nothing newer on 2026-12-10 |
| Ports | 3x USB-C only, no Ethernet, no card reader |
| Kernel | 7.2.11-300.fc45 at install |

### Disks

| Slot | Drive | Link | OS |
| :--- | :--- | :--- | :--- |
| 2242, PCIe 4.0 x4 | **SK hynix PVC10 512 GB** (`HFS512GEM4X182N`), ex-factory drive of Samuel's Legion; Jose cleared its wipe on 2026-12-10 ("Sam no necesita nada de allí") | x4 | **Fedora 45 (main)** |
| 2280, PCIe 4.0 x2, on a 2242→2280 extender | **UMIS RPJTJ256MMQ1MDY 256 GB**, the factory drive | x2 | Windows 11 Home 25H2 |

Each OS has its own EFI partition on its own disk. Fedora's disk boots first; Windows is F12.

**The `nvmeX` names move between boots.** At install the SK hynix was `nvme0`; after a reboot
the UMIS was. Always name a disk by model or UUID (`lsblk -o NAME,MODEL`), never by `nvmeX`.

Wear on 2026-12-10: SK hynix 1 % used, 374 power-on hours; UMIS 0 %, 14 hours. No media errors.

## Disk encryption: LUKS unlocked by the TPM

Fedora's root (`/` and `/home`, btrfs) is LUKS2 on the SK hynix's third partition, UUID
`2ccb9638-c086-4aae-ade7-910e55dc932f`. Decision 6a in the setup plan.

| Keyslot | What | Where |
| :--- | :--- | :--- |
| 1 | Long passphrase | `homelab-secrets/bd1-fedora-luks.env` |
| 2 | `systemd-cryptenroll` recovery key | same file |
| 3 | TPM2, bound to **PCR 7** (Secure Boot state) | the laptop |

- The installer was given a short temporary passphrase; the long one and the recovery key were
  added over SSH, the TPM enrolled, and the temporary slot removed. Testing a passphrase needs
  `--disable-external-tokens --key-slot N`, otherwise `cryptsetup` unlocks through the TPM token
  and every passphrase looks valid.
- `/etc/crypttab` carries `tpm2-device=auto`; `/etc/dracut.conf.d/tpm2.conf` adds `tpm2-tss` to
  the initramfs. A reboot unlocks in about 0.4 s with nobody at the keyboard.
- **A BIOS update or a Secure Boot change alters PCR 7**, and the next boot asks for the
  passphrase. Type it once, then re-enroll:
  `sudo systemd-cryptenroll --wipe-slot=tpm2 --tpm2-device=auto --tpm2-pcrs=7 /dev/disk/by-uuid/2ccb9638-c086-4aae-ade7-910e55dc932f`.
- Windows' `C:` is BitLocker (TPM + numerical password). Its recovery key is in
  `homelab-secrets/bd1-windows-bitlocker.env`.

## BIOS

- **Secure Boot stays on.** This build ships Secured-core style: the db trusted only
  Microsoft's Windows CA, so the Fedora USB was refused until **Security → "Allow Microsoft 3rd
  Party UEFI CA" → Enabled**. BitLocker was suspended for 3 reboots before that change so
  Windows would not ask for its recovery key.
- **Absolute Persistence** is left as shipped (Enabled, Not Activated). Its "Permanently
  Disabled" option cannot be undone.
- Fn lock: Fn+Esc. The F-row defaults to the media functions.

## Network

- Wi-Fi only, NetworkManager profile `SanSam` at home. **`cloned-mac-address=permanent`** on
  that profile: Fedora's default MAC randomization had it on `16:eb:ae:…`, which no DHCP
  reservation can follow.
- DHCP reservation **`192.168.68.64` "Geek - BD-1"** on the hardware MAC. Windows uses the same
  MAC, so it lands on `.64` too.
- **WireGuard** profile `GeekLab`: peer "BD-1" `10.0.0.15` on CT 104 (not isolated), split
  tunnel `10.0.0.0/24, 192.168.68.0/24, 192.168.30.0/24`, MTU 1380, keepalive 25. The private key
  was generated on BD-1 (`/etc/wireguard/GeekLab.key`, root 0600) and lives in the profile.
  - `connection.autoconnect no`. Instead **`/etc/NetworkManager/dispatcher.d/50-geeklab-home`**
    (tracked in `machines/bd1/`) takes it down whenever another interface holds a
    `192.168.68.x` address (decision 4b: home LAN = no tunnel, anywhere else = tunnel; on the
    house LAN the tunnel's `192.168.68.0/24` route would hairpin house traffic). Away, since
    2026-12-12 it behaves like the Windows side: it brings the tunnel up only when a connection
    comes up (`up`, not DHCP renewals or connectivity changes), and only once NetworkManager
    reports full connectivity, waiting up to 4 min (detached through `systemd-run`) so a
    captive portal can be passed first. Turned off by hand away from home, it stays off until
    the next network change. Logs: `journalctl -t geeklab-home`. The previous version is in
    `/etc/NetworkManager/50-geeklab-home.bak-20261212`.
    **Fix 2026-12-14:** the detached wait never ran, so away from home the tunnel stayed down
    (SELinux denies systemd executing a `NetworkManager_dispatcher_script_t` file:
    `203/EXEC`). It now runs as `/bin/bash "$0" --wait-and-up`. Verified at the office: WiFi
    reconnected with the tunnel down, `GeekLab up` 30 s later. Backup `/root/50-geeklab-home.bak`.
    (The copy in `machines/bd1/` only caught up with this fix on 2026-12-18.)
    **Fix 2026-12-18:** it also waits for `timedatectl` `NTPSynchronized=yes` before bringing the
    tunnel up; if NTP never syncs within the 4 min (a network that blocks it) it brings it up
    anyway and logs it. Fedora had booted 6 h ahead and handshook in the 5 s before chrony
    stepped the clock, which locked the shared peer key out on CT 104 (see "Clock" below and
    `geeklab-infra/docs/bd1-remote-access.md`). Backup `/root/50-geeklab-home.bak-20261218`.
    **Clock:** Fedora keeps the RTC in **UTC** (`timedatectl set-local-rtc 0`, 2026-12-18), the
    same as Windows (`RealTimeIsUniversal=1`). Before that Fedora read the RTC as local time.
  - **`geeklab-reresolve.timer`** (every 2 min) re-sets the endpoint from
    `vpn.geekendzone.net` when the handshake is older than 135 s, so the tunnel follows a change
    of the house WAN.
  - Handshake verified from the house on 2026-12-10. Away-from-home switch verified on
    Windows 2026-12-18 (phone hotspot, then GeekSpot); still untested on Fedora.
  - The same private key serves Windows (`homelab-secrets/bd1-wireguard.conf`): one OS runs at
    a time, so the peer is never used twice at once.
- firewalld: default `FedoraWorkstation` zone (`ssh`, `samba-client`, `dhcpv6-client`, plus
  Fedora's high-port range). `GeekLab` is in the same zone. C2-B5's `rdp` service was removed.

## Remote access

- `sshd` enabled. `~/.ssh/authorized_keys` holds GeekForge's and C2-B5's keys.
- BD-1 has **its own key**, `geekendzone@BD-1` (decision 1a), authorized on GitHub, Forgejo
  and GeekForge.
- **`sudo` needs no password** (`/etc/sudoers.d/geekendzone-nopasswd`), as on C2-B5.
- **Remote desktop launchers (2026-12-11):** **C2-B5** and **T470** in the dock open either
  desktop full screen (FreeRDP; Ctrl+Alt+D disconnects), unlocking and relocking it through
  restricted keys `~/.ssh/{c2b5,t470}_unlock`. Detail: `geeklab-infra/docs/c2b5-remote-desktop.md`,
  section "BD-1 launchers".
- Windows: OpenSSH Server (its default shell is **cmd**, not PowerShell), `josea` with
  GeekForge's key in `administrators_authorized_keys`, network profile Private. **Jose keeps it on** so the laptop can be driven over SSH in either
  OS. From GeekForge: `ssh bd1` (Fedora) and `ssh bd1-win` (Windows), with separate host-key
  aliases because both answer on `.64`.
- **2026-12-17, Windows SSH outside the house (in progress):** inbound rule **"SSH from GeekLab"**
  (TCP 22, every profile, remote `192.168.68.0/24, 192.168.30.0/24, 10.0.0.0/24, 192.168.8.1`), added
  by Jose because a new network is Public and the OpenSSH rule only covers Private. The `GeekLab`
  tunnel had never handshaken from Windows (the server saw nothing even from the office), so its
  config was replaced with `homelab-secrets/bd1-wireguard.conf` (copy kept in
  `C:\ProgramData\GeekLab\`, SYSTEM and Administrators only). A test task `GeekLabTunnelTest`
  (SYSTEM) is still registered. **At home the tunnel must be off:** it claims `192.168.68.0/24`, so
  replies to GeekForge leave through it and SSH on `.64` times out after the TCP handshake.
  Pending: a SYSTEM task that switches the tunnel by network (off on `192.168.68.x`, on elsewhere),
  as the Fedora dispatcher does, then remove `GeekLabTunnelTest` and test away from home.
- **Windows sshd and retries:** a burst of failed connection attempts fills sshd's unauthenticated
  slots (`MaxStartups`); new connections then time out "during banner exchange" for about two
  minutes. Wait, then connect once, and reuse one connection (`ControlMaster`).

## herdr

- TUI `herdr` 0.9.5 and the desktop app **Herdr** (`herdr-app`, core `herdr-core`/`hc` 0.1.23)
  were copied from C2-B5 with their config, plugins and theme: `install.sh` links
  `herdr-update` and `herdr-app-config` but does not download either binary.
- **GeekForge is saved as machine `geekforge` in both.** The two lists are separate: the TUI's
  is `herdr machine`, the app's is `herdr-core machine` (`hc machine ls`). The app only shows
  the latter. Same `hc` version on both ends, so `machine add` needed no `--install`.

## Desktop: what differs from C2-B5

The replica (`jacedeno/fedora-workstation-replica`, capture `b626e56` of 2026-12-10) was
restored with `scripts/restore.sh`. Then:

**Removed, because C2-B5 does not have them** (231 packages in two passes). Fedora's default
apps (LibreOffice, Firefox, Boxes, Calendar, Clocks, Characters, Contacts, Maps, Weather,
Connections, Tour, Help, Camera, Ptyxis, Calculator, parental controls, Rygel), the RPM
Media Writer (C2-B5 uses the Flatpak), installer and live-image leftovers (Anaconda,
Cockpit), VM guest tools (open-vm-tools, qemu-guest-agent, spice-vdagent, VirtualBox
additions), `tmux`, `gnome-user-share` and its `httpd`, `rocm-smi`, Stratis. Before each
removal every package that would be dragged along **and that C2-B5 has** was marked
user-installed (`dnf mark user -y`), so QEMU/KVM/libvirt, `openssl`, Java and the rest stayed.

**Not replicated, C2-B5's desk only** (setup plan, "Do not replicate"): user units
`jam-desktop`, `litra-autotoggle`, `logi-control`, `whisper-server`; scripts `bt-speaker-*`
and `rpi-session-gate`; the `rdp` firewall service; `mesa-va-drivers-freeworld` (swapped back
to `mesa-va-drivers`, the Intel iGPU uses `intel-media-driver`). `dictate` is still in
`~/.local/bin` but has no whisper server behind it yet.

**Deliberately different from C2-B5** (do not "re-mimic"):

| Setting | BD-1 | Why |
| :--- | :--- | :--- |
| Touchpad secondary click | **Corner** (`click-method 'areas'`) | Jose's choice 2026-12-10: the bottom-right corner right-clicks, as in Windows. C2-B5 has `fingers` |
| Screenshot | `show-screenshot-ui` = `Print` **and** `<Shift><Super>s` | The **prt sc** key alone sends `Super+Shift+S` (a firmware macro for Windows' Snipping Tool); only Fn+prt sc sends `Print`. Binding both makes the key work alone |
| Idle suspend | **45 min on AC** (`sleep-inactive-ac-timeout 2700`); 15 min on battery | Decision 5b. Lid close = suspend on battery and on AC (logind default; ignored only when docked to an external monitor). s2idle drains ~0.3 %/h (measured 2026-12-14/15: 81 → 77 % over 14 h), so about 7 % a day lid-closed. Jose kept all of this as is on 2026-12-15 |

**Keyboard backlight:** Fn+Space cycles it (off, low, high) in firmware; Linux sees
`platform::kbd_backlight` (0–2) but receives no key event.

**GNOME extensions** Tiling Shell, Dash to Dock and Clipboard Indicator came from
extensions.gnome.org (`gnome-extensions install`, shell 51); they load after the next login.
Apps Menu, Places Menu and Background Logo ship with Fedora.

### Restore traps found on this build

- **Flatpaks over SSH fail** with `Flatpak system operation … not allowed for user` (polkit).
  Install them with `sudo flatpak install --system`. The `fedora` OCI remote (Thunderbird,
  Media Writer) also needs a D-Bus session for root: `sudo dbus-run-session -- flatpak install …`.
- **A capture over SSH with nobody logged in on C2-B5** writes an empty
  `extensions-enabled.txt` ("Failed to connect to GNOME Shell") and drops the firewalld lists.
  Those files were restored from the previous capture before committing.
- **C2-B5's `ssh-config` names `~/.ssh/id_ed25519_github`.** On BD-1 that file is a symlink to
  `id_ed25519`, so the shared config needs no fork.
- **The 2026-12-10 capture from C2-B5 reverted `ssh-config`'s GitHub-over-443 block**
  (`7358e55`, 2026-10-20), because C2-B5's own `~/.ssh/config` never had it. On GeekSpot's LTE
  `git` over SSH hung again at `expecting SSH2_MSG_KEX_ECDH_REPLY`: large TCP segments to
  `github.com:22` are dropped with no ICMP, and OpenSSH's default `mlkem768` key exchange sends
  one first (diagnosed 2026-12-18: port 22 hung 5/5, a small KEX or a 1400 MTU route passed).
  Restored on 2026-12-18 (`HostName ssh.github.com`, `Port 443`, `HostKeyAlias github.com`).
  **Re-check this block after every capture from C2-B5.**
- **`net.ipv4.tcp_mtu_probing = 1`** (`/etc/sysctl.d/90-tcp-mtu-probing.conf`, 2026-12-18):
  the kernel recovers from such PMTU black holes on any host, at a ~5 s cost on the first
  stalled segment. BD-1 only; C2-B5 is wired at home and does not need it.
- **`dnf` run as the user printed `>>> repomd.xml GPG signature verification error: Signing key
  not found`** (seen 2026-12-21, e.g. under `dnf needs-restarting`). Cosmetic: the Claude Desktop
  unofficial repo (`/etc/yum.repos.d/claude-desktop-unofficial.repo`) is the only one with
  `repo_gpgcheck=1`, and unprivileged dnf keeps its own cache and key store, where that key had
  never been imported; it cannot ask, so it declines. Root, which installs and updates, already
  trusted it. Fixed by `dnf -y makecache` as the user, after checking the fingerprint matched
  root's RPM key `87494CF73ACC0F23AA9557B86E29E413B912E0F1`. Expect the same on any restored
  host that adds this repo.
- `restore.sh` does not change the login shell: `sudo usermod -s /usr/bin/zsh geekendzone`.
  The groups `docker`, `dialout` and `video` were added to match C2-B5.

## Agents: Claude Code and Antigravity CLI

- `claude` 2.1.345 (native installer, `~/.local/bin`); sign-in pending.
- **`agy` 1.5.28** from the official installer (`curl -fsSL https://antigravity.google/cli/install.sh | bash`);
  `agy-yolo` is the dotfiles alias (`--dangerously-skip-permissions`). Google sign-in pending:
  `agy` asks for it on first start.
- **Skills, same as GeekForge:** `claude-code-skills/install.sh` installs only 18 marketplace
  skills; GeekForge has 33, so the other 15 were added from its `~/.agents/.skill-lock.json`
  sources (the rest of `obra/superpowers`, `doc-coauthoring` from `anthropics/skills`,
  `find-skills` from `vercel-labs/skills`, `archify` from `tt-a1i/archify`). `~/.claude/skills`
  has 46 (33 + 13 custom). `agy` reads `~/.agents/skills` itself; the 13 custom skills are
  symlinked into `~/.gemini/config/skills` (not `reverse-engineer-anything`, `heygen-skills`,
  `synced`), as on the T470.
- `agy` status line: `~/.gemini/antigravity-cli/settings.json` → `~/.claude/statusline/statusline.py`.
- **REA** (reverse engineering), installed from source like C2-B5: `~/repos/rea`, `rea-update`
  (nvm v0.40.3 → Node 24, build, JADX 0.8.0 verified, Ghidra 12.2 (REA now requires >= 12.2; 12.1.4 failed `doctor` and was removed), skill
  `reverse-engineer-anything` v63), MCP `rea` registered for Claude Code as `~/.local/bin/rea mcp`
  and connected. `java-25-openjdk-devel` added for `javac`. Packet captures would need
  `wireshark-cli`, which C2-B5 does not have either. `claude-code-skills/install.sh` skipped REA
  on the first run because nvm was missing (`~/.zshrc.local` already loads it once present).
  GeekForge moved to the same from-source REA on 2026-12-10 (it was the npm `rea-agents@6.7.0`).
- **`claude-mm`**: Claude Code on **MiniMax-M4** (`claude-code-skills/bin/claude-mm`, key in
  `~/.secrets/minimax.env`), Jose's alternative for long REA sessions. Verified 2026-12-10: it
  opened `/usr/bin/true` and listed 148 procedures through REA + Ghidra 12.2.
- herdr integrations `claude` (v11) and `antigravity-cli` (v4) installed, both `current`.

## Repos

`~/repos/repo-manifest.tsv` lists C2-B5's 35 clones (name, branch, remote with any userinfo
stripped). `~/.local/bin/clone-c2b5-repos` clones what is missing; 33 are present and all fetch.

- `logi-control` has no remote (C2-B5-only hardware tool) and is skipped.
- `dark-factory-lab` and `vultr-agent-rush` no longer exist on GitHub; they were cloned from
  Forgejo. C2-B5's clones still point at the dead GitHub remotes.
- `thetaforge` exists only as C2-B5's local clone; not copied.
- `band-factory` uses Forgejo's SSH remote (C2-B5's HTTPS remote carried a token).
- `gh` is logged in (keyring, `git_protocol ssh`, scope `admin:public_key` added).

## Windows 11 (cleaned 2026-12-12)

The factory Windows on the UMIS disk, kept as a working second OS. Reached with F12 at boot, or
from Fedora with `sudo efibootmgr -n 0001 && sudo systemctl reboot` (Windows Boot Manager is
`Boot0001`; Fedora stays first in the boot order).

- **Removed:** McAfee + WebAdvisor (McAfee's MCPR tool, two passes with a reboot; Defender is
  the antivirus now), Microsoft 365, Copilot, Lenovo Now / FlickLift / Smart Connect, PowerShell
  ISE, and the Store apps (Xbox, Bing News/Weather/Search, Solitaire, Clipchamp, Power Automate,
  Teams, new Outlook, To Do, Journal, Phone Link, Family, Feedback Hub, Get Help, Mixed
  Reality, Dropbox OEM), also deprovisioned. Web-link shortcuts posing as apps (Adobe Apps,
  Lenovo Subscription Marketplace, Lenovo AI Policy) deleted; promoted and silently installed
  apps off (`ContentDeliveryManager`, `DisableWindowsConsumerFeatures`, no Start
  recommendations). Start pins set through `ConfigureStartPins`.
- **Kept:** Chrome, OneDrive, Lenovo Vantage (firmware), Edge. **Edge stays installed, Jose's
  call:** in the US it cannot be uninstalled without a hack that Windows Update undoes and that
  can break WebView2. Its shortcuts and startup entry are gone and machine policy turns off
  its background mode, startup boost and default-browser prompt.
  **Chrome is the default** for http/https, `.html` and `.pdf` (set by Jose in Settings).
  Windows 11 25H2 records it under `UserChoiceLatest`; the old `UserChoice` key still says
  Edge, so read the new one when checking.
- BitLocker had been left suspended since the BIOS change; protection re-enabled with
  `Resume-BitLocker -MountPoint C:` on 2026-12-12 (`manage-bde -protectors -enable` alone left it Off).
- Disk cleanup freed 21 GB (temp, update cache, `DISM /StartComponentCleanup /ResetBase`,
  oldest restore point). DISM reported error 14098 once; not chased.
- **Wallpaper:** `GeekendZone wallpapaer spanned.jpg` from C2-B5, in
  `%USERPROFILE%\Pictures\Wallpapers`, style Fill.
- **WireGuard for Windows**, tunnel `GeekLab` (same peer as Fedora, config DPAPI-encrypted by
  the manager service). Scheduled task **"GeekLab VPN auto"** (SYSTEM, on every new network
  connection and at logon) runs `C:\ProgramData\GeekLab\vpn-auto.ps1` =
  `machines/bd1/geeklab-vpn-auto.ps1`: the same rules as the Fedora dispatcher. Log
  `C:\ProgramData\GeekLab\vpn-auto.log`. `ssh bd1-win` works away from home too (LAN first,
  then `10.0.0.15`; host-key alias `bd1-windows`). Switch tested on a phone hotspot and on
  GeekSpot, 2026-12-18.
- **WSL 3.0.5 + Debian 13** (`BD-1-wsl`): user `geekendzone`, passwordless sudo, systemd on,
  `.wslconfig` caps it at 8 GB with gradual memory reclaim. Inside: the dotfiles (full
  profile), Node LTS, uv, Claude Code, `agy`, `herdr` 0.9.5, the 4 core repos (`dotfiles`,
  `claude-code-skills`, `geeklab-infra`, `second-brain`), `claude-code-skills/install.sh` +
  `install-settings.sh`, the same 33 marketplace skills as GeekForge (46 in `~/.claude/skills`),
  the custom ones linked into `~/.gemini/config/skills`, herdr's `claude` and `antigravity-cli`
  integrations, `gh` (GitHub's apt repo), ripgrep, fd, bat (`fd`/`bat` linked in `~/.local/bin`
  over Debian's `fdfind`/`batcat`), btop, htop, eza, zoxide, vim, rsync, ncdu, dig, whois, nmap,
  and REA from source (nvm, OpenJDK 25, Ghidra 12.2, JADX 0.8.0, skill v63, MCP
  `rea` registered). Its own key **`geekendzone@BD-1-wsl`**,
  authorized on Forgejo and GeekForge. GitHub repos were cloned from their Forgejo mirrors
  (`git@192.168.68.89`, since `git.geekendzone.net` has no SSH from inside the house) and
  point `origin` at GitHub.
- **Herdr desktop** (`%LOCALAPPDATA%\Programs\herdr-app`): `%APPDATA%\herdr-core\config.toml`
  opens `zsh -l` in Debian; FiraCode Nerd Font Mono 14. **Antigravity desktop**
  (`Google.Antigravity`) with real copies of the 46 skills in `%USERPROFILE%\.gemini\config\skills`
  (Windows cannot follow WSL links; re-copy after adding skills).
- **Traps found doing it:**
  - **Modern Standby** on battery (3 min idle) cut every SSH session and every long job. Power
    timeouts were set to never during the setup and restored afterwards
    (`C:\ProgramData\GeekLab\power-before-setup.txt` keeps the originals: AC 5 min, DC 3 min).
  - Scheduled tasks default to **"only on AC power"**: on battery they sit in `Queued` forever.
    Every task here sets `AllowStartIfOnBatteries`.
  - Starting WSL briefly drops the Wi-Fi (its virtual switch) and once reset the network
    profile to Public, which blocks SSH. Long WSL steps were run as S4U scheduled tasks
    writing a log in `C:\Users\josea`, never inside the SSH session.
  - `winget` fails on the `msstore` source (certificate pinning error `0x8a15005e`): pass
    `--source winget`.

## Still open (2026-12-10)

- Jose's sign-ins: Chrome with sync (brings the Chrome app windows, WhatsApp included) and the
  Claude extension, Claude Code (`claude`, full claude.ai login), Claude Desktop, Thunderbird,
  Telegram, Zoom, VS Code, `rclone config` for OneDrive.
- BD-1's Chrome as a second Claude in Chrome browser (decision 3b).
- The hotspot test of the WireGuard dispatcher.
- Battery charge limit: `ideapad_laptop` exposes `conservation_mode` (0 now). Jose's call.
