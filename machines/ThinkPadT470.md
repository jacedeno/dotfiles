# ThinkPadT470 — personal work laptop, Fedora

A Lenovo ThinkPad T470 running plain Fedora, used as a personal (not
company-issued) work laptop. Unlike the `vscode-remote-work-pc.md` scenario in
`geeklab-infra`, this machine is fully open to installing software — no
corporate IT restrictions.

## Hardware / software

| | |
| :--- | :--- |
| Hostname | `ThinkPadT470` |
| OS | Fedora Linux 45 (Workstation Edition) — pre-release install, then cloned from BD-1 on 2026-10-22 |
| Kernel | 7.3.3-300.fc45.x86_64 |
| Disk | **WD PC SN730 256 GB NVMe** (`SDBQNTY-256G-1001`) since 2026-11-17, replacing the 512 GB Lenovo/Samsung `LENSE20512GMSP34MEAT2TA` (kept untouched as the fallback) |
| RAM | **20 GB since 2026-11-30: Hynix `HMA82GS6CJR8N-VK` 16 GB (channel A) + Samsung `M471A5244CB0-CTD` 4 GB (channel B)**, both at 2133 MT/s (the i7-6600U's ceiling). Unequal modules run in flex mode: 8 GB dual-channel, 12 GB single-channel. The Hynix's twin was faulty (memtest86+ errors) and was pulled on 2026-11-17; a second 16 GB DDR4 SO-DIMM brings it back to 32 GB, all dual-channel |
| GPU | Intel HD Graphics 520 (Skylake-U GT2) **plus an NVIDIA GeForce 940MX** (GM108M, Maxwell, `10de:134d`), Optimus |
| NVIDIA driver | None since the bench trim (Jose's call), so `nouveau` drives the 940MX; its `PRIVRING`/`TRAP` lines in the journal are expected. Earlier: RPM Fusion `580xx` (the 615+ branch dropped Maxwell) |
| Storage | One M.2 NVMe, 512 GB: Lenovo OEM `LENSE20512GMSP34MEAT2TA` (firmware 2.8.8341). No second disk; swap is an 8 GB zram device |
| Login user | `cedenoj` |
| zsh | 5.9 |
| Oh My Posh | 29.6.1 |
| herdr | 0.9.5 |
| Claude Code | 2.1.222 |
| Antigravity CLI (`agy`) | 1.5.26 (2026-12-08) |

### Storage (measured 2026-11-10)

- **Layout:** `nvme0n1p1` 600 MB EFI, `nvme0n1p2` 2 GB ext4 `/boot`,
  `nvme0n1p3` 474.4 GiB btrfs holding `/` and `/home`, with snapper on both.
- **Usage:** 51 GiB used, 412.9 GiB free. `du` counts about 54 GiB of live
  data (`/` 29 GiB, `/home` 25 GiB); it takes less on disk because the
  filesystem is mounted with `compress=zstd:1`. Earlier that day 98.5 GiB were
  used: the difference was data that only the manual snapshots #1 and #267
  still referenced.
- **Health (`nvme smart-log`):** 15 % worn, 100 % spare, 0 media errors, no
  critical warning, 30 °C. 32,723 power-on hours, 1,070 power cycles, 206 unsafe
  shutdowns, 96.77 TB written.
- **Link:** PCIe 3.0 x2 (8.0 GT/s). The drive supports x4 but negotiates two
  lanes in this machine.
- **Sizing:** a 256 GB drive would be enough for this load, as long as snapper
  retention stays bounded. There is no reason to replace the current drive.
- **Snapper retention (bounded 2026-11-10):** both configs, `root` and `home`,
  keep 6 hourly, 7 daily and 2 weekly timeline snapshots, no monthly or yearly
  (before: 24 hourly, 7 daily, 4 weekly, 6 monthly). So the timeline holds
  nothing older than about three weeks. `NUMBER_LIMIT` is 10 and
  `NUMBER_LIMIT_IMPORTANT` 5 (before: 50 and 10).
  - `SPACE_LIMIT` and `FREE_LIMIT` do nothing here: they need btrfs quotas,
    which are off on purpose (qgroups cost CPU on every snapshot delete).
  - Manual snapshots have no cleanup algorithm, so they never age out and
    keep pinning old data until deleted by hand. #1 "post-install baseline"
    and #267 "pre-F45-beta" were deleted from both configs on 2026-11-10,
    which freed 48 GiB. Root #283 "before bench cleanup" is the only one left.

  ```bash
  sudo snapper -c root get-config | grep -E 'TIMELINE_LIMIT|NUMBER_LIMIT'
  sudo snapper -c root set-config TIMELINE_LIMIT_HOURLY=6 TIMELINE_LIMIT_MONTHLY=0
  sudo snapper -c root cleanup timeline
  ```

## Dotfiles state

| Path | Points to |
| :--- | :--- |
| `~/.zshrc` | `zsh/.zshrc` |
| `~/.gitconfig` | `git/.gitconfig` |
| `~/.config/alacritty/alacritty.toml` | `alacritty/alacritty.toml` |
| `~/.local/bin/clip2forge` | `bin/clip2forge` |
| `~/.local/bin/mount-excemca` | `bin/mount-excemca` |

`~/.config/ohmyposh/atomic.omp.json` is a copy (vendored by `install.sh`), same
as every other machine.

## Terminal: WezTerm → Alacritty + herdr (2026-08-04)

This is the first machine running **Alacritty** instead of WezTerm as the
default terminal emulator, paired with **herdr** as the local session/pane
manager — the same swap already made for GeekForge's browser terminal (tmux →
herdr, see `geeklab-infra/docs/geekforge-herdr-terminal.md`), just applied
locally instead of remotely.

- **Why Alacritty has no split/tab keybindings ported from wezterm.lua**:
  Alacritty has no built-in multiplexing at all (no tabs, no panes) — that gap
  is exactly what herdr fills. `alacritty/alacritty.toml` sets
  `terminal.shell = { program = "herdr" }`, so every new Alacritty window
  attaches straight to herdr's persistent local session instead of a bare
  shell. Splits, tabs, and detach (`ctrl+b q`) are herdr's own bindings, not
  Alacritty's — mirrored from how ttyd launches the herdr client on GeekForge.
- **Verified 2026-08-04**: launched Alacritty standalone, confirmed no startup
  errors and `herdr status` flipped from `not running` to `running`
  (auto-started). Closing the Alacritty window left the herdr-managed zsh
  process alive — correct persistence behavior, not a leak.
- **herdr agent integrations** (`herdr integration install claude` and
  `herdr integration install antigravity-cli`) were already installed on this
  machine before the terminal swap — hooks at
  `~/.claude/hooks/herdr-agent-state.sh` and
  `~/.gemini/config/hooks/herdr-agent-state.sh`.
- **Font/colors were ported 1:1 from the old `wezterm.lua`**: FiraCode Nerd
  Font Mono 12pt, Tokyo Night palette with the background forced to pure black
  (`#000000`) like the old terminator/wezterm setup. `Ctrl+Shift+K` is bound
  to Alacritty's `ToggleViMode` as the closest equivalent to wezterm's copy
  mode (keyboard-only selection inside full-screen TUIs like claude/vim/k9s).
  `alacrittyconfig` is the quick-edit alias.
- **GPU backend pinning did not port.** The old `wezterm.lua` set
  `front_end = "WebGpu"` / `webgpu_power_preference = "HighPerformance"`, which
  has no Alacritty equivalent — Alacritty always renders via OpenGL and doesn't
  expose adapter selection in config. The laptop does have a discrete
  GeForce 940MX next to the Intel HD 520 (an earlier version of this note
  said integrated-only, which was wrong), but Alacritty renders on the Intel
  GPU like the rest of the desktop.

### Bug hit right after reboot: Alacritty wouldn't open from the GNOME app grid

**Symptom**: launching Alacritty from an already-open terminal worked fine;
launching it by clicking its icon in GNOME did nothing — the window never
appeared.

**Root cause** (confirmed via `journalctl --user -b 0 | grep -i alacritty`):

```
Alacritty.desktop[2638]: Error: Custom { kind: NotFound, error: "Failed to
spawn command 'herdr': No such file or directory (os error 2)" }
```

Apps launched by GNOME Shell run as `app-gnome-*.scope` units under the
**systemd `--user` manager**, not as children of a login shell — so they
never source `~/.zshrc` and never see its `PATH="$HOME/.local/bin:...:$PATH"`.
Confirmed directly: `systemctl --user show-environment | grep PATH` showed
`/usr/lib64/ccache:/usr/local/bin:/usr/bin:/var/lib/snapd/snap/bin` — no
`~/.local/bin`, where `herdr` lives. An interactive shell's `PATH` (via
`zsh -lc 'echo $PATH'`) had it fine, which is exactly why the terminal-launched
test earlier that day looked like it worked and gave a false sense that the
config was done.

**Fix**: `environment.d/10-local-bin.conf` (new in this repo, linked by
`install.sh` when `systemctl` is present) — a
[`~/.config/environment.d/`](https://www.freedesktop.org/software/systemd/man/latest/environment.d.html)
drop-in setting `PATH=${HOME}/.local/bin:${HOME}/bin:${PATH}` for the systemd
user manager, so every GUI-launched app (not just Alacritty — anything
dbus-activated or `.desktop`-launched) picks up `~/.local/bin`. Takes effect
on the **next login** (`systemd-environment-d-generator` runs at manager
startup, not on `daemon-reload`).

**Verified live without waiting for a relogin**: `systemctl --user
set-environment PATH=...` followed by `gio launch
/usr/share/applications/Alacritty.desktop` immediately spawned a working
Alacritty with `herdr` attached (confirmed via `herdr status` going
`running` and `pgrep -af herdr` showing the client + server). This GNOME's
app-scope launch model queries the systemd user manager's *current*
environment per launch rather than inheriting a stale copy from gnome-shell's
own startup — useful for testing an environment.d change without a full
logout, but the drop-in file is still what makes it durable across reboots.

## Cloned from BD-1 (2026-10-22)

Rebuilt to match BD-1 with the Keychain USB kit
(`geeklab-infra/provisioning/fedora-clone/`, doc `docs/fedora-clone-usb.md`):
BD-1's packages, flatpaks, GNOME settings and extensions, dotfiles and VS Code
extensions. The run surfaced the 940MX. BD-1's NVIDIA packages (615 branch)
do not support Maxwell, so the driver was swapped for `akmod-nvidia-580xx` +
`xorg-x11-drv-nvidia-580xx-cuda`. After the reboot, `nvidia-smi` reports the
940MX on 580.178.04. `restore.sh` now picks the 580xx branch by itself on
GM/GP/GV GPUs.

The pre-clone state (dconf dump, RPM and flatpak lists) is kept in
`~/pre-restore-backup/` on the laptop.

## The bench laptop at the office (2026-11-02)

The old BD-1 (a Dell G16) was sold on 2026-11-20 and replaced by a new BD-1 (`BD-1.md`); the T470 took over as the bench machine: it stays on at
the office, on GeekSpot's WiFi, next to the sniffer and the bench units.

### WireGuard: `wg0` peer "ThinkPadT470", `10.0.0.6`

- **The old key was gone.** The clone from BD-1 left `/etc/wireguard` empty and
  no WireGuard profile in NetworkManager, and WG-Dashboard never stored the
  private key of this imported peer. A new key pair was generated on the
  laptop, and the peer's public key was swapped on CT 104, keeping its name and
  address (`geeklab-infra/docs/wireguard-lxc-104.md`, "Changing an imported
  peer's public key").
- **A NetworkManager profile named `GeekLab`**, as on Jose's other PCs, with
  the interface of the same name, in GNOME's menu. System-wide
  (`connection.permissions` empty), `autoconnect yes` and
  `autoconnect-retries 0` (retry forever), so it is up at boot before anyone
  logs in. The private key lives only in
  `/etc/NetworkManager/system-connections/GeekLab.nmconnection` (root, 0600).
  - Address `10.0.0.6/32`, endpoint `vpn.geekendzone.net:51820`, keepalive
    25 s, MTU 1380 (the uplink is GeekSpot's LTE).
  - **Split tunnel:** peer allowed IPs `10.0.0.0/24, 192.168.68.0/24,
    192.168.30.0/24`, routed by `wireguard.peer-routes`. CT 104 does not NAT
    toward `wg0`, so the house subnets must be listed for GeekForge (`.68`) and
    C2-B5 (VLAN 30) to get answers. The laptop's internet stays on GeekSpot,
    so a dead tunnel never takes its DNS with it.
  - **Switching it off in GNOME's menu keeps it off until it is switched on
    again or the laptop reboots. That is Jose's choice** (2026-11-02): on by
    default, and a manual off is respected. Remotely, bring it back with
    `ssh -J root@10.80.0.5 cedenoj@<GeekSpot address> sudo nmcli connection up GeekLab`.
  - **Off at home, automatically** (`/etc/NetworkManager/dispatcher.d/50-geeklab-home`,
    2026-11-02). On the house LAN, GeekLab's `192.168.68.0/24` route (metric
    50) beats the Wi-Fi's (600) and would send house traffic out and back
    through the tunnel. So when any other interface holds a `192.168.68.x`
    address, the script takes GeekLab down and leaves `/run/geeklab-auto-off`;
    on any other network it brings GeekLab back only if that marker exists. A
    manual off leaves no marker, so it stays off. Logs under
    `journalctl -t geeklab-home`. Tested by faking the house subnet with
    `GEEKLAB_HOME_NET=192.168.8.`; the real switch at home is untested.
  - **Tried and undone the same day:** a `wg-quick@GeekLab` unit with the
    interface unmanaged by NetworkManager, which hid it from GNOME's menu.
    Jose wanted the button back. Before that, a `wg-quick@wg0` that NM had
    adopted lost `10.0.0.6` and its routes to a menu click while the
    handshake carried on (the peer looked alive on CT 104 and nothing
    answered), so never let NM and wg-quick share the interface. The switch
    scripts are `/usr/local/sbin/geeklab-switch.sh` and `geeklab-to-nm.sh`.
- **Endpoint re-resolve:** `wg-reresolve-dns@GeekLab.timer` runs every 2
  minutes `/usr/local/sbin/wg-reresolve-dns.sh
  /etc/wireguard-reresolve/GeekLab.conf`, a copy of wireguard-tools'
  `contrib/reresolve-dns` fed a file with only the peer's public key and
  endpoint (no private key). It sets the endpoint again from the hostname when
  the last handshake is older than 135 s, so the tunnel follows a change of the
  house WAN (WireGuard resolves the name only once on its own). While the
  laptop has no internet it fails every 2 minutes ("Name or service not
  known"); that is the symptom, not the cause.
- **WiFi power save is off** (`/etc/NetworkManager/conf.d/80-wifi-powersave-off.conf`,
  `wifi.powersave = 2`). On 2026-11-02 10:27 the laptop stayed associated to
  GeekSpot (−45 dBm) but sent nothing for minutes, NM reported
  `CONNECTED_SITE`, and only a reboot brought it back. No `iwlwifi` error was
  logged and GeekSpot's LTE was up the whole time. Power save on the Intel
  8260 is the usual suspect, and the bench runs on AC anyway. If it happens
  again, the cause is something else.
- **firewalld:** `GeekLab` is in the default `FedoraWorkstation` zone, which
  allows SSH.
- **From GeekForge:** `ssh t470` (`10.0.0.6`, user `cedenoj`, GeekForge's key
  in `authorized_keys`). The host key is the same as over GeekSpot.
- **Fallback through GeekSpot:** `ssh -J root@10.80.0.5 cedenoj@<address>`.
  The MAC is stable per SSID (Fedora's `wifi.cloned-mac-address=stable-ssid`),
  so `GeekSpot` and `GeekSpot5G` give it two different addresses
  (`192.168.8.199` and `.186` on 2026-11-02). GeekSpot's `/tmp/dhcp.leases`
  lists it as `ThinkPadT470`.

### Staying on

- **On AC it never suspends:** GNOME's `sleep-inactive-ac-type` is `nothing`
  for `cedenoj`, and also for the login screen
  (`/etc/dconf/db/gdm.d/95-bench-power`, then `dconf update`).
- **Lid closed on AC:** ignored
  (`/etc/systemd/logind.conf.d/50-bench-lid.conf`,
  `HandleLidSwitchExternalPower=ignore`).
- **Screen blank / lock on AC (2026-12-18):** raised from 30 min to **90 min** (`5400 s`) via
  `~/.config/systemd/user/ac-idle-delay.service.d/override.conf` (`AC_DELAY=5400`), so RDP
  stays open longer while the lid is closed (battery stays 5 min).
- **On battery it suspends after 4 h idle** (2026-12-21, was 15 min):
  `sleep-inactive-battery-timeout` is `14400` for `cedenoj`. Closing the lid on
  battery still suspends it at once, and while suspended it is unreachable and
  the SAP jobs do not run.

### Nightly update, clean and reboot (2026-12-14)

Every day at **02:00** (America/Chicago) the user timer `nightly-maintenance.timer` runs
`~/.local/bin/nightly-maintenance`: `update`, then `clean` (the zsh functions, via
`zsh -i -c`), then `sudo systemctl reboot`. Jose's rule: reboot **unless something is
running**, and Chrome windows may be closed.

- **Busy = skip the reboot** (update and clean still run): any foreground program in a
  terminal (`pts`) that is not an idle shell — an open Claude Code session, `ssh`, an editor,
  a script, in Alacritty, herdr panes or an SSH login — or a systemd inhibitor that blocks
  shutdown. The skipped night is not retried; the next run is the following 02:00.
- **Chrome is closed** with SIGTERM (session saved; SIGKILL after 30 s) right before the reboot.
- **On battery nothing runs.** The timer is not `Persistent`, so a 02:00 missed while
  suspended does not fire (and reboot) at wake-up.
- Autologin (`/etc/gdm/custom.conf`) brings the GNOME session back, but **not RDP**: autologin
  never unlocks the oo7 login keyring, so GNOME Remote Desktop cannot read its credentials
  (`grdctl status --show-credentials` shows `Username: (null)`) and refuses every client with
  `[RDP] Couldn't initialize session: Credentials are not set`; the client only sees
  `ERRCONNECT_CONNECT_TRANSPORT_FAILED`. The screen-unlock gate does not unlock the keyring.
  Found 2026-12-20/21, after the reboots that started on 12-14. `gh` keeps its login because
  its token is in `~/.config/gh/hosts.yml`.
- **So the T470 reboots only when needed (2026-12-21, Jose's choice):**
  `~/.config/nightly-maintenance.conf` holds `REBOOT=needed`, and the script reboots only when
  `dnf needs-restarting` does not answer "Reboot should not be necessary" (kernel, glibc,
  systemd and the like). Update and clean still run every night. After such a reboot, BD-1's
  launcher unlocks the keyring over SSH (see "Keyring unlock over SSH" below); from the lab Pi
  RDP stays down until someone logs in at the desk. SSH (`ssh t470` from GeekForge) still works.
  The rejected alternative was a password-less keyring: this disk is not encrypted and the
  laptop stays at the office. C2-B5 has no conf file, so it keeps rebooting every night.
- **Versioned in dotfiles** (`bin/nightly-maintenance`, `systemd/user/nightly-maintenance.{service,timer}`,
  shared with C2-B5 since the same day); `install.sh` symlinks them into `~/.local/bin` and
  `~/.config/systemd/user` and enables the timer, only on `ThinkPadT470` and `C2-B5`. The service
  holds a logind sleep block while it runs, so an idle suspend cannot cut an upgrade short.
- `nightly-maintenance --check` reports what is busy and whether it would reboot.
  Log: `journalctl --user -u nightly-maintenance`. Off: `systemctl --user disable --now
  nightly-maintenance.timer` — that also deletes the symlinked unit files, so turn it back on
  with `./install.sh`, not just `enable`.
- Same day: Chrome was stuck at 155 because Fedora ships its repo disabled
  (`/usr/share/dnf5/repos.d/google-chrome.repo`, `enabled=0`; the old `/etc/yum.repos.d` file
  survives only as `.rpmsave`). Enabled with `sudo dnf config-manager setopt
  google-chrome.enabled=1`, so `update` now upgrades it (155 → 159).

### Emergency remote desktop (2026-12-07)

Day to day the laptop is reached over SSH. For when a screen is needed, GNOME Remote Desktop
is on in **Desktop Sharing** mode (mirror of the logged-in session) on `10.0.0.6:3389`, reachable
only over `wg0`: self-signed cert `CN=t470` in `~/.local/share/gnome-remote-desktop/` (10 years),
user `cedenoj`, credentials in `homelab-secrets/t470-rdp.env`, firewalld service `rdp` in zone
`FedoraWorkstation`, `systemctl --user` unit `gnome-remote-desktop` enabled. The client is the
lab RPi's "T470" icon.

GNOME refuses to share a locked screen, so the Pi first unlocks it through
`~/.local/bin/rpi-session-gate`, the forced command of its key in `~/.ssh/authorized_keys`
(`restrict`, `from="192.168.68.74"`, only `status`, `unlock`, `lock`), and locks it again when
the session ends. While connected, the screen here shows the session.

**Keyring unlock over SSH (2026-12-21).** The gate also takes `unlock-keyring`, which reads
the login password on stdin and unlocks the oo7 login keyring that GDM autologin leaves locked
(see the nightly-maintenance section: RDP refuses everyone until it is unlocked). How it works,
found by trial: piping the password to `/usr/libexec/oo7-daemon-login` while `oo7-daemon` runs
just hangs; it has to hold the password while the daemon **starts**, so the gate stops
`oo7-daemon`, starts the helper in the background, starts the daemon (journal: `Unlocked
keyring 'login'`), then restarts `gnome-remote-desktop`, which otherwise keeps a handle on the
old daemon and fails with `Couldn't retrieve RDP credentials: The name is not activatable`.
The SAP Chrome kept running through it (its key was already loaded). Answers:
`keyring-unlocked`, `keyring-already-unlocked`, `keyring-failed`; `status` output unchanged.
The script is versioned in `dotfiles/bin/rpi-session-gate` (backup of the previous version:
`~/.local/bin/rpi-session-gate.bak-20261221`). Only BD-1's launcher sends the password (from
`homelab-secrets/t470-login.env`); the lab Pi does not have it. **Verified end to end on
2026-12-21:** keyring locked (RDP refused) → `unlock-keyring` from BD-1's restricted key →
`keyring-unlocked` in 5 s → RDP `/auth-only` SUCCESS, no helper left behind, SAP Chrome still
up. The same gate serves C2-B5, which runs gnome-keyring instead of oo7 (D-Bus path, see
`geeklab-infra/docs/c2b5-remote-desktop.md`).
Detail:
`geeklab-infra/docs/rpi-lab-thin-client.md`. Rotate the password with
`grdctl rdp set-credentials cedenoj '<new>'` (needs `XDG_RUNTIME_DIR` and the session bus over
SSH), then update `homelab-secrets/t470-rdp.env` and the Pi's `/etc/t470-rdp.env`.

### Battery (2026-11-12)

- **Two packs:** BAT0 internal (01AV419, 14.4 of 24.0 Wh, 60 %) and BAT1
  removable (01AV425, 39.0 of 47.5 Wh, 82 %), about 53 Wh together.
- **Charge limit 75–80 %** on both, because it lives on AC. Set through
  UPower (`EnableChargeThreshold` on each battery, the same switch as GNOME
  Settings → Power → *Preserve Battery Health*). UPower keeps it in
  `/var/lib/upower/charging-threshold-status` and re-applies it at boot. No TLP:
  it would fight `tuned`. Turn it off the night before a day away from AC.
- **2026-12-08: limit OFF** on both packs, so they reach 100 % before Jose takes the
  laptop to the annual meeting (`EnableChargeThreshold false` through UPower; thresholds
  now 0–100, saved as `0` in the status file, so it survives a reboot). **Turn it back on
  when the laptop is back on the office AC**: GNOME Settings → Power → *Preserve Battery
  Health*, or `EnableChargeThreshold true` on `battery_BAT0` and `battery_BAT1`.
- **2026-12-14: limit back ON** (75–80 %, status file `1`), the laptop back on the office
  AC. From GeekForge it needs `sudo` on the `busctl call`: polkit refuses it over SSH.
- **Unplugged → profile `balanced` and 50 % brightness; plugged → back to
  what it was** (normally `performance`, 100 %). User unit
  `power-source-mode.service` running `~/.local/bin/power-source-mode`, a
  sibling of `ac-idle-delay`: it watches UPower and acts only on a change of
  power source, so manual changes in between stick. The AC values are saved in
  `~/.local/state/power-source-mode.state` while unplugged. Brightness goes
  through Mutter's `SetBacklight` so GNOME's slider follows; on battery
  tuned-ppd maps `balanced` to `balanced-battery`. `power-source-mode battery`
  / `power-source-mode ac` apply either side once, for testing.

### Trimmed for the old CPU (2026-11-02)

An i7-6600U (2 cores, 4 threads, 2016) with 32 GB: memory is plenty, CPU is
not. Snapper snapshot **#283** ("before bench cleanup") was taken first.

- **Removed, 227 packages** (`dnf remove --no-autoremove`, then only the
  leftovers that clearly came with them):
  - Cloudflare WARP, Docker (`docker-ce` and plugins, `/var/lib/docker`, the
    `docker` group), libvirt with GNOME Boxes and virt-manager, QEMU;
  - the NVIDIA 580xx driver (Jose's call: the bench needs no dGPU). The kernel
    arguments that blacklisted nouveau and the hand-made
    `/etc/modprobe.d/blacklist-nouveau.conf` (kept as
    `/root/blacklist-nouveau.conf.removed-20261102`) went with it, and the
    initramfs was rebuilt. nouveau now runtime-suspends the 940MX when idle;
  - the VM guest agents (QEMU, VMware, VirtualBox, SPICE), the live-image
    services, iSCSI, Stratis, sssd, ModemManager (no modem), abrt and its
    libreport plugins, the Anaconda installer, `ibus-typing-booster`, sysstat.
  - **Not autoremoved:** dnf5 offered 288 more "unused" packages, among them
    `gdb`, `patch`, `wl-clipboard`, emoji fonts, `dnf-plugins-core` and
    `cryptsetup`. `libreport-filesystem` stays because `mdadm` (and through it
    `udisks2` and GNOME) needs it.
    **Correction (2026-11-10):** `dnf history` has a `dnf autoremove -y` from
    that same day (transaction 123, 153 packages) that did remove `gdb`,
    `patch`, `wl-clipboard`, `dnf-plugins-core` and `cryptsetup`. None of them
    is installed. The emoji fonts are.
- **Off in the background:** `gnome-software` (masked user service, no
  automatic downloads) and with it PackageKit and `dnf5daemon`;
  `dnf-makecache.timer`; `localsearch-3` (masked, index erased); `mdmonitor`,
  `raid-check.timer` and `lvm2-monitor` (no RAID, no LVM). Updates are manual:
  `sudo dnf upgrade`. (The mask did not hold; Software, PackageKit and
  `dnf5daemon` were uninstalled on 2026-11-10, see the second trim.)
- **Kept:** `evolution-data-server` (gnome-shell requires it), Podman (the
  geekvibe gateway tests run in it), snapper.
- **GNOME:** animations off; power profile `performance` (tuned
  `throughput-performance`).

| | Before | After |
| :--- | ---: | ---: |
| Boot (`systemd-analyze`) | 57.3 s | 39.2 s |
| Userspace | 21.6 s | 10.3 s |
| RAM used at idle | 2231 MB | 1539 MB |
| Enabled system services | 69 | 42 |
| Processes | 289 | 263 |

Measured "before" at 31 minutes of uptime and "after" at 4 minutes, so the
after figures are if anything high.

### Second trim: unused apps and background services (2026-11-10)

The same goal as on 2026-11-02: nothing installed or running that the bench
does not use. Disk space was not the reason (320 GB were free).

- **Removed (Jose's calls):**
  - Zed (`~/.local/zed.app`, its launcher and `~/.config/zed`) and WezTerm
    (the four `wezterm*` packages and the `wezfurlong/wezterm-nightly` COPR
    repo). `~/.config/wezterm/wezterm.lua` is still there.
  - Blender, `kicad-packages3d` (3.2 GB of 3D models; KiCad stays and works
    without them), the Antigravity IDE, Deskreen CE, VS Code, MQTTX, Cura,
    GNOME Maps and Contacts. The `antigravity` and `vscode` repo files,
    `~/.vscode` and `~/.config/Code` went too. The `agy` CLI in
    `~/.local/bin` is a separate binary and still runs.
  - Flatpaks: Podman Desktop, and the Fedora Media Writer and Extensions
    duplicates (the RPMs stay), then the three runtimes left unused.
  - `toolbox`, and Docker's last leftovers (`~/.docker`, an empty
    `/opt/containerd`).
  - **GNOME Software, PackageKit (with `PackageKit-command-not-found`) and
    `dnf5daemon-server`.** Software was running despite the 2026-11-02 mask,
    about 600 MB with the other two. This laptop never got the user D-Bus
    service file or the search-provider setting from
    `geeklab-infra/docs/low-ram-laptop-fedora.md`, which leaves D-Bus
    activation open. Its dock entry went with it. Flatpaks now update by hand
    as well (`flatpak update`), and a mistyped command no longer offers a
    package to install.
  - `rsyslog` (53 MB; journald already has everything) and `hyperv-daemons`.
- **Off, not removed:**
  - `cups` (`cups.socket`, `cups.path`, `cups.service`; no printer is
    configured). Back with `sudo systemctl enable --now cups.socket cups.path`.
  - `colord`, masked.
  - Location services (`org.gnome.system.location enabled false`, and the
    `geoclue-demo-agent` autostart hidden as in `debloat.sh`). geoclue no
    longer runs. Night Light keeps its automatic schedule from the
    coordinates it had cached.
  - **`ctc-watch.timer`, disabled.** `CTC_WATCH_UNTIL` ran out on 2026-11-05
    and it was waking every 15 minutes to do nothing. The units and
    `until.conf` are still in `~/.config/systemd/user/`. To use it again: set
    a new date in `ctc-watch.service.d/until.conf`, then
    `systemctl --user daemon-reload` and
    `systemctl --user enable --now ctc-watch.timer`. `perma-advert-log.timer`
    is untouched.
- **Kept:**
  - **Podman.** Removed in the morning and reinstalled the same day (6.1.3,
    without `toolbox` or Podman Desktop), because the geekvibe tests need it
    (`gateway/cassia-app/tests/run_tests.sh`,
    `tools/access2000-bench/tests/run_tests.sh`). It has no daemon, so it
    costs nothing while idle. A rootless `podman run` was checked; the tests
    themselves were not run again. There were no images before or after: the
    tests build `autolube-test:focal` when they run.
  - `mosquitto`: the broker is not enabled, and with MQTTX gone
    `mosquitto_pub` and `mosquitto_sub` are the only MQTT clients here.
  - `opencascade-draw`: KiCad requires it, so removing it takes KiCad.
  - OpenSCAD: it had come in as a dependency of Cura and is now marked as
    user-installed.
- **Autoremove ran this time, unlike on 2026-11-02.** Removing Cura with
  dnf's default cleanup took about 455 dependencies with it: TeX Live (267
  packages), Ruby, Graphviz, and system Python libraries such as
  `python3-numpy`, `-scipy`, `-matplotlib`, `-pyserial` and PyQt6. Checked
  afterwards: the five scripts in `auto-lubes` and `geekvibe` that import
  those modules run through PlatformIO's penv or `uv run`, which carry their
  own copies, and `perma-advert-log` (system Python, standard library only)
  ran clean at the next hour. The later removals used `--no-autoremove`.
- **Snapshots:** the 28 timeline snapshots older than 2026-11-10 were deleted
  in each of `root` and `home` (about 50 GB came back). Kept: #1
  "post-install baseline", #267 "pre-F45-beta", #283 "before bench cleanup"
  and that day's hourly ones. Root #465 to #473 predate this trim and age out
  with the timeline. Later that day #1 and #267 were deleted too and the
  timeline limits were lowered, see "Storage".
- **Dock now:** Chrome, Files, herdr-app, Alacritty, Kimi Code, Text Editor,
  WhatsApp Web, Thunderbird, Microsoft Teams, Zoom, Discord, ONLYOFFICE,
  Settings.
- **Repos:** `geeklab-infra` is now cloned in `~/repos` (it was not on this
  laptop before).

41 system services are enabled.

### Claude Code (2026-11-02)

Native installer (`~/.local/bin/claude`, 2.1.316) and `uv` 0.13.6.

- **Skills (46):** `claude-code-skills` copied from GeekForge to
  `~/repos/claude-code-skills` and `install.sh` run; GeekForge's skills that
  are not in that installer (superpowers, archify, heygen and others) copied
  over with `~/.agents/skills`. The "PromptScript does not support global
  skill installation" failures in its log concern another agent, not Claude
  Code.
- **Settings:** `install-settings.sh` (Concise, the status line), plus
  `attribution` empty for commits and PRs, as on GeekForge (the repo's
  `preferences.json` does not carry it).
- **MCP servers, as on GeekForge** (Jose's call: the office is safe for
  them): `grafana` (`grafana.excemca.com`) and `grafana-iot`
  (`192.168.68.150:3000`, over `GeekLab`) with their tokens in
  `~/.grafana-mcp-token` and `~/.grafana-iot-mcp-token`; `google-workspace`
  with `~/.config/geekendzone/google-workspace.env` and its OAuth state
  (`~/.google_workspace_mcp`, `~/.workspace-mcp`) copied from GeekForge; `rea`.
  The claude.ai connectors come with the claude.ai login.

### Terminal, dock and desktop, as on BD-1 (2026-11-02)

Copied from BD-1 over the house LAN (`192.168.68.64`). herdr and yazi came from
C2-B5 first, while BD-1 was unreachable.

- **The repo's aliases were already loaded** (51). `~/.zshrc.local` gained
  `claude-yolo`, the PlatformIO and opencode `PATH`s, nvm, and uv's
  `. ~/.local/bin/env`, which uv's installer had appended to the tracked
  `zsh/.zshrc` (reverted there). BD-1's Android lines (`ANDROID_HOME`, the
  `emulator` alias) are left out: no Android Studio here (Jose's call).
- **herdr 0.9.5, herdr-core (`hc`), herdr-app 0.1.11 and yazi 26.9.1** in
  `~/.local/bin` and `~/.local/share/herdr-app`, with herdr-app's `.desktop`
  entry and icon. Alacritty's `terminal.shell = herdr` had nothing to launch
  until then. `install.sh` was run again (herdr-yazi and herdr-sidebar
  plugins and keys, the Dash to Dock style), then `herdr-app-config`.
- **Dock (`favorite-apps`), BD-1's:** Chrome, Files, Alacritty, VS Code, Text
  Editor, WhatsApp Web, Thunderbird, Microsoft Teams, Zoom, Discord, VLC,
  ONLYOFFICE, Settings, Software, Calculator. Left out: Android Studio and
  Cloudflare WARP (both removed from this laptop). The two Chrome web-app
  launchers were copied from BD-1; the apps themselves come with Chrome's
  sync. Outlook's launcher was deleted on both laptops (Jose's call).
- **Desktop:** the GeekendZone wallpaper (`~/.local/share/backgrounds/`,
  `zoom`, also the lock screen); battery percentage hidden.
- **`~/.ssh`:** BD-1's keys (`id_ed25519`, `id_ed25519_github`,
  `id_ed25519_iot-150-root`, `id_ed25519_k3s-master`) and its `config`
  (`github.com` over port 443, `homepage`, `docker`, `geekforge`, `laptop`,
  `octopi`), plus `t470`. **Wipe them from the old BD-1 before it is sold (sold 2026-11-20).** The
  repos under `~/repos` are cloned over SSH with that GitHub key.
- **No Clipboard Indicator:** copied from C2-B5 first, but v71 crashes on
  GNOME Shell 51 (`Clutter.get_default_backend is not a function`) and BD-1
  does not have it, so it was removed. Telegram, herdr-app and KiCad stay
  installed but are not in the dock.

### Bench services (2026-11-02, moved from BD-1)

- **`ctc-watch.timer`** (geekvibe, every 15 min, read-only SSH to the bench
  ACCESS2000 `192.168.8.229:20022`) and **`perma-advert-log.timer`** (auto-lubes,
  hourly, the nRF Sniffer on `/dev/ttyACM0`), as user units in
  `~/.config/systemd/user/`, with `ctc-watch.service.d/until.conf`
  (`CTC_WATCH_UNTIL=2026-11-05T12:00:00Z`). Lingering is on for `cedenoj`.
  Both were disabled on BD-1, and their data (`geekvibe/data/ctc-watch/`,
  `auto-lubes/data/captures/perma-advert-log.csv`) copied over.
- **USB:** `cedenoj` is in `dialout`; `/etc/udev/rules.d/99-platformio-udev.rules`
  (PlatformIO's) and `70-nrf-sniffer.rules` (the sniffer's tty, mode 0666, so
  the user timers can open it without a fresh login).
- **Toolchain:** PlatformIO Core 6.2.0 (`~/.platformio/penv`, from
  `get-platformio.py`), the cycle-counter (`m5tough`, `ws5b`) and cycle-pulser
  (`xiao`) builds run once so the platforms are already downloaded; `nrfutil`
  8.2.1 with `ble-sniffer` 0.22.0; `uv` with `bleak` cached for
  `gatt_check.py`. The auto-lubes tool tests pass and `ble_scan.py` sees
  adverts through the internal adapter (`34:41:5D:1A:A1:11`).
- **`gh`:** the token is stored in GNOME's keyring, which autologin leaves
  locked, so it is lost on every reboot. Log in with
  `gh auth login --insecure-storage`. Git itself uses BD-1's GitHub SSH key.

## New NVMe and a bad RAM module (2026-11-17)

Moved to a new NVMe with the kit in `geeklab-infra/provisioning/t470-nvme-migration/`
(SystemRescue on the 128 GB SD card, live btrfs image, restore with the same UUIDs).
The first restores failed on `crc32 mismatch` and on a checksum that changed between
reads: memtest86+ found one of the two 16 GB modules faulty (single bits stuck at 1).
It had also damaged one block of the home image while it was being taken.

- **System:** restored from the image (clean); `btrfs scrub` and `rpm -Va` clean.
- **Home:** recovered with `btrfs receive -E 0`, which skipped the damaged command;
  the only file lost was an npm file of `@playwright/cli`, reinstalled.
- **GNOME settings:** `~/.config/dconf/user` was not in the recovered home. Reloaded
  from BD-1's `dconf dump /` (login-screen keys left out, they are locked), plus
  `sleep-inactive-ac-type='nothing'` and animations off. Anything changed after the
  2026-10-22 clone has to be redone by hand.
- The Keychain stick was found with its partition table and exFAT signature wiped
  after a failed Fedora install attempt; it is being rebuilt as a rescue stick.

## Second SO-DIMM, 4 GB (2026-11-30)

A Samsung `M471A5244CB0-CTD` (4 GB, 1 rank, x16) went into the empty slot, next to
the surviving 16 GB Hynix. Checked the same day:

- **Detected:** `dmidecode` shows `ChannelA-DIMM0` 16 GB and `ChannelB-DIMM0` 4 GB,
  both at 2133 MT/s, 1.2 V; the kernel sees 20 GB.
- **Dual-channel:** confirmed in the memory controller's decode registers
  (MCHBAR `0xfed10000`, `MAD_INTER_CHANNEL` at `+0x5000` = `0x00004000`, so the small
  channel is 4 GB). That is flex mode: the first 8 GB are interleaved across both
  channels, the other 12 GB of the Hynix are single-channel.
- **Test:** `memtester 12G 1` passed every test, no MCE or EDAC lines in the kernel
  log. `memtester` cannot choose which module it exercises, so this does not certify
  the Samsung on its own — a memtest86+ pass from boot is still pending.
- A bandwidth benchmark (`sysbench memory`, `stress-ng --stream`) read about 12 GB/s,
  below the 17 GB/s single-channel ceiling, so it proves nothing either way.

## App cleanup and app grid, as on C2-B5 (2026-12-08)

Applied C2-B5's 2026-12-03 cleanup here
(`geeklab-infra/docs/c2b5-apps-and-grid-2026-12-03.md`): remove what was removed
there, and sort the app grid into the same two pages.

- **Evidence first:** none of the apps below had a launch in GNOME's record (oldest
  entry 2026-11-18), a config or data directory, or a line in the shell history.
- **Removed, 28 packages, 89 MiB** (`dnf remove --no-autoremove`, nothing else
  dragged along): `htop`, `nvtop`, `timeshift` (never configured; snapper does the
  snapshots), `gnome-calendar`, `gnome-clocks`, `gnome-characters`, `yelp`,
  `snapshot`, `rpi-imager`, VLC (15 packages), and from C2-B5's 2026-11-05 debloat
  `gnome-connections`, `rygel`, `gnome-user-share` and `plocate`.
- **Flatpak:** Discord (system), then the three runtimes it left unused
  (`org.freedesktop.Platform` 26.08, its Locale and `codecs-extra`).
- **Not installed here, so nothing to do:** Boxes, glmark2, KDiskMark, Phoronix,
  Orca IDE, guvcview, Weasis, the Copilot app window.
- **Kept, unlike C2-B5:** the `mediawriter` RPM. C2-B5 keeps the Flatpak and removed
  the RPM; here the Flatpak went on 2026-11-10 and the RPM is the only copy.
- **Dock:** Discord and VLC taken off. Now Chrome, Files, Herdr, Open WebUI, Text
  Editor, WhatsApp Web, Thunderbird, Microsoft Teams, Zoom, ONLYOFFICE, Settings,
  Calculator.

| Page | Contents, in order |
| :--- | :--- |
| 1 — system and general utilities | btop, System Monitor, Disks, Disk Usage Analyzer, Logs, Extensions, Extension Manager, Tweaks, Fedora Media Writer, Document Scanner, Image Viewer, Document Viewer, Video Player (Showtime), Audio Player (Decibels), Fonts, Telegram |
| 2 — PCB and code | KiCad, folder **KiCad Tools** (Schematic Editor, PCB Editor, Gerber Viewer, PCB Calculator, Image Converter), FreeCAD, LibreCAD, OpenSCAD, Wireshark, Alacritty, Kimi Code |

- C2-B5's order is kept; the apps only this laptop has (Tweaks, Telegram, FreeCAD,
  LibreCAD, OpenSCAD, Wireshark, Kimi Code) were placed by purpose.
- **Folders:** `folder-children` is `['KiCad']`; Fedora's *System* and *Utilities*
  and the empty *YaST* and *Pardus* are gone from it, their apps are on page 1.
- **Hidden:** OpenCASCADE Draw, with a `NoDisplay=true` copy of its launcher in
  `~/.local/share/applications/opencascade-draw.desktop` (KiCad requires the package).
- Checked afterwards: 40 visible apps, 12 in the dock, 28 in the grid, every grid
  app has a place and no placed id is stale.

## Antigravity CLI (`agy`) and its skills (2026-12-08)

Checked whether `agy` was set up like on GeekForge and C2-B5, with `agy-yolo` and the
same skills as Claude Code.

| Found | Fix |
| :--- | :--- |
| `agy` 1.1.10 (2026-08), never signed in: no `~/.gemini` at all | `agy update` to 1.5.26; the old binary stays as `~/.local/bin/agy.*.old` until `clean` |
| `agy-yolo` alias and `AGY_CLI_AUTO_COMPACT_OVERRIDE` in `zsh/.zshrc` | Nothing: both load, and 1.5.26 still has `--dangerously-skip-permissions` |
| herdr integrations for `claude` and `antigravity-cli` both "not installed", though this file said they were (2026-08-04). `herdr-update` only reinstalls a hook whose file exists, so once deleted they never came back | `herdr integration install antigravity-cli` and `claude`; both `current` (v11, v4) |
| No `agy` status line | `~/.gemini/antigravity-cli/settings.json` with `statusLine` → `~/.claude/statusline/statusline.py`, what `install.sh` writes when that folder exists |
| `claude-code-skills` 18 commits behind | `git pull --ff-only`; `geeklab-housekeeping`, `howto-email` and `remote-support` linked into `~/.claude/skills` as `install.sh` does |

- **Where `agy` finds skills:** `~/.agents/skills` on its own since 1.5.16 (the 33
  marketplace skills, shared with Claude Code), plus `~/.gemini/config/skills`, which
  wins on a name clash. The custom skills of `claude-code-skills` live only in that
  repo, so each is symlinked into `~/.gemini/config/skills` too (13). 46 in all, no name
  clash, each with a `SKILL.md` whose `name` matches its folder.
- **Left out of `agy`:** `reverse-engineer-anything` (its MCP server is registered for
  Claude Code only), `heygen-skills` (HeyGen's MCP is a Claude plugin) and `synced`
  (claude.ai's own).
- `~/.gemini/config` is the folder the Antigravity desktop app shares with `agy`, so if
  it comes back the skills are already there. It was removed on 2026-11-10 (Jose's
  call) and is still not installed.
- **Pending:** the Google sign-in. `agy` asks for it on first start (URL + pasted
  code); skills show in `/skills` after that.

## C2-B5 launcher, for emergencies (2026-12-08)

A **C2-B5** launcher, last in the dock and in the app grid, opens C2-B5's desktop full screen
over RDP, the same way the lab RPi's icon does: wakes it, unlocks it over `ssh c2b5`, connects
with `sdl-freerdp` (package `freerdp` added for it; Ctrl+Alt+D disconnects) and locks it again
afterwards. It needs the `GeekLab` VPN on, and someone logged in at C2-B5: after a reboot it
says so instead of connecting. Files: `/usr/local/bin/c2b5-connect`, `/etc/c2b5-rdp.env`,
`~/.local/share/applications/c2b5-connect.desktop`, `~/.config/freerdp/sdl-freerdp.json`.
Detail: `geeklab-infra/docs/c2b5-remote-desktop.md`, "T470 launcher".
