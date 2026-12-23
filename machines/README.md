# machines

Per-machine notes. The dotfiles themselves stay portable — `~/.zshrc` is byte-identical
everywhere and anything machine-specific belongs in `~/.zshrc.local`, which is never
committed. This folder is for the things a dotfile *cannot* carry: hardware quirks,
firmware, driver workarounds and the tuning that only makes sense on one box.

Nothing here is installed or symlinked by `install.sh`. It is documentation.

| Machine | File | What it is |
| :--- | :--- | :--- |
| `gimble` | [gimble.md](gimble.md) | **Santi's laptop**: Google "Gimble" Chromebook reflashed with MrChromebox, running Fedora — Alacritty + herdr as GNOME's default terminal |
| `BD-1` | [BD-1.md](BD-1.md) | **Jose's laptop** (IdeaPad Slim 5 Ultra, from 2026-12-10): Fedora 45 built as a C2-B5 mimic, LUKS + TPM unlock, Windows 11 on a second disk |
| `GNK` | [GNK.md](GNK.md) | **The lab thin client** (HP Chromebox G2, MrChromebox, from 2026-12-22): Debian 13 + LXQt, RDP mirror of C2-B5, zsh + Alacritty + herdr |
| `ThinkPadT470` | [ThinkPadT470.md](ThinkPadT470.md) | Personal work laptop, Fedora — WezTerm → Alacritty + herdr terminal swap |
| `GalaxyS25Ultra` | [GalaxyS25Ultra.md](GalaxyS25Ultra.md) | **Jose's phone** (`SM-S938U`, Android / One UI): OLED GeekendZone style, 3-page Home Screen & 16-folder App Drawer layout, app defaults, Immich/storage rules, `adb`/`scrcpy` notes |

## When to add a machine here

Add a file when a box needs something the portable config deliberately does not do —
a kernel workaround, a hwdb override, a firmware quirk, a driver that needs pinning.
If it fits in `~/.zshrc.local`, it does not need a page.

Record **why**, not just what. The value of these pages is six months later, when the
symptom comes back and nobody remembers which knob was turned or what was already
ruled out.
