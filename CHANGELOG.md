# Changelog

All notable changes to wigix. Versions follow [semantic versioning](https://semver.org/).

## 0.2.7 (2026-12-21)

- **`wigix install`**: one command from a fresh install to a running service. It installs the udev rule (the only step
  that needs root, through a graphical pkexec prompt or sudo; skipped when already current), writes the starter config
  if none exists, installs and starts the systemd user unit and turns on start-at-boot. Re-runnable; never overwrites
  your config. Works from the AppImage, pipx, a wheel or a checkout. `--no-udev`, `--headless`, `--no-boot`, `--tray`.
- **Camera and video streams recover from stalls**: ffmpeg can hang forever on a dead RTSP/HTTP connection without
  exiting, which froze camera tiles until the dashboard was restarted. A stream that sends no frame for 20 seconds is
  now killed and reconnected.

## 0.2.6 (2026-11-20)

- **GPU graph on the `system` widget**: AMD (through sysfs) and NVIDIA (`nvidia-smi`) GPUs get a utilisation graph next to
  the CPU graph, with VRAM in use, temperature and power in its header. It appears by itself when a GPU is found;
  `gpu: false` turns it off.

## 0.2.5 (2026-11-20)

- **Touch works on more panels**: some units tag their touch reports `0xED` instead of `0xEA`, which wigix ignored.
  Any nonzero tag is accepted now.

## 0.2.4 (2026-11-20)

- `wigix init --udev --headless` prints a udev rule that uses the `plugdev` group, for machines with no logged-in desktop
  (a Raspberry Pi over SSH), where the default `uaccess` rule grants nothing.

## 0.2.3 (2026-11-19)

- **Editor on the network**: `editor: {lan: true}` makes the web editor reachable from other machines (for headless
  Pi/server installs). `wigix url` prints the `<hostname>.local` link. Off by default; the token is still required.

## 0.2.2 (2026-11-17)

- **Tray notifications are calmer**: a problem must last two minutes before it is announced, the same message shows at most
  once an hour, and recoveries are silent. New "Desktop notifications" switch in the tray menu and a `tray:` config block.

## 0.2.1 (2026-11-17)

The same code as 0.2.0, released again because the 0.2.0 tag's CI run failed on a test import (a mistake in a test file, not
in wigix), so that tag only got an AppImage. This is the first complete 0.2 release (wheel, sdist, checksums, PyPI). Everything
new in the 0.2 series is listed under 0.2.0 below.

## 0.2.0 (2026-11-17)

- **Touch**: swiping no longer taps (and zooms into) the card under your finger. A lift now has to last 0.1 s before it counts,
  so a dropped touch sample in the middle of a drag no longer ends the gesture early; a tap also has to stay put the whole
  time, and a swipe fires after 70 px (was 90).

- **Settings that were missing**: switch the screensaver and dimming off (`idle: false` or `enabled: false`) or keep just
  the dimming (`screensaver: false`); rotate through pages automatically with `rotate:` (per-page `seconds` and
  `rotate: false`, holds still while you touch the panel); `page_dots`; `swipe` and `splash` toggles in the editor.
- **Editor**: drag widgets from the list onto the preview (they land in the cell you drop on; clicking an entry only opens its
  settings, which are applied when you place it), drop a widget on a page
  tab to move it, drag tabs to reorder, double-click a tab to rename; searchable, grouped widget list that is two or more cards wide, resizable by dragging its edge (the
  number of cards per row follows the width; the size and collapsed sections are remembered); page and widget
  settings as cards; overlap warnings while dragging; empty-page hint; daemon status pill with previous / pause / next
  buttons for the panel. Settings tab rebuilt as cards with switches; theme preset picker; page rotation options in the Inspector.
- **Tray**: checkable "Auto-rotate pages" and "Screensaver and dimming" items (runtime switches).
- **btop-style tiles**: `system`, `proxmox`, `unraid`, `node` and `checks` draw framed panels with live CPU / memory /
  network graphs (`style: card` keeps the old look); Proxmox graphs start filled from the node's own history.
- **`multi_graph` widget** (several sensors as colour-coded lines on shared graphs) and a `border` colour for `camera`, so a
  pet page can be four quadrants: three camera feeds outlined in their line colours plus one climate graph.
- **`sensor_graphs` widget**: a few Home Assistant sensors as stacked history graphs (pair it with `camera` for a pet page).
- **`air` widget**: radon graph with weekly average and action-level lines, plus temperature, humidity and pressure graphs.
- **Look**: eight theme presets (`theme: nord`), card outlines, page position dots on the panel.

## 0.1.0 (first release)

Linux driver and configurable dashboard for the G.SKILL WigiDash USB touch panel (1016x592).

- **Driver**: display (RGB565 frames, brightness), touch input; protocol notes in `docs/protocol.md`.
- **Dashboard daemon**: YAML config, pages on a grid, tap/swipe/fullscreen, hot reload, idle screensaver and dimming,
  startup splash, Home Assistant triggers that pop up a widget.
- **Web editor** (token protected): drag/resize widgets over a live preview, integrations panel with live status, theme
  and settings, undo/redo, raw YAML.
- **Integrations**: Home Assistant, Proxmox, Unraid, Docker, Prometheus, Alertmanager, Uptime Kuma, Pi-hole, AdGuard Home,
  UniFi, Open-Meteo weather, iCal calendar, MPRIS media, Bambu Lab printers, generic JSON/HTTP.
- **Widgets**: 37, including system stats, clock, service checks, camera/video/image, audio visualizer, macro pad,
  drawing pad, Snake and 2048.
- **Tooling**: `wigix doctor`, `wigix init`, `wigix autostart enable [--boot]`, `wigix url`, optional system tray icon
  (`pip install 'wigix[tray]'`).
- **Packaging**: PyPI package, AppImage, Arch PKGBUILD, Docker image, udev rule and systemd user unit.
- **Security**: editor access token, Host allow-list, strict CSP; code-execution settings are hand-edit only; TLS verified
  by default; secrets read from files. See `SECURITY.md`.
