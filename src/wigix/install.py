# SPDX-License-Identifier: GPL-3.0-only
"""`wigix install`: one command from a fresh install to a running, boot-started service.

Steps (each skipped when already done, so it is safe to re-run):
  1. udev rule, the only step that needs root: written through pkexec (graphical prompt) or sudo (terminal),
     or directly when already root. Skipped with --no-udev.
  2. starter config, only if none exists.
  3. systemd user unit + enable + start, tray entry when PyQt6 is present, linger (start at boot).
Works the same from the AppImage, pipx, a wheel or a source checkout: the unit points at whatever is running.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from . import autostart, init


def _rule(headless: bool) -> str:
    return init.UDEV_RULE_HEADLESS if headless else init.UDEV_RULE


def udev_current(headless: bool, path: str = init.UDEV_PATH) -> bool:
    """True when the installed rule file already holds exactly the rule we would write."""
    try:
        return Path(path).read_text() == _rule(headless)
    except OSError:
        return False


def _root_prefix() -> list[str] | None:
    """Command prefix that runs as root, [] if already root, None if there is no way to elevate."""
    if os.geteuid() == 0:
        return []
    has_display = bool(os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY"))
    if has_display and shutil.which("pkexec"):
        return ["pkexec"]
    if shutil.which("sudo"):
        return ["sudo"]
    if shutil.which("pkexec"):
        return ["pkexec"]
    return None


def install_udev(headless: bool = False, say=print, dest: str = init.UDEV_PATH) -> bool:
    """Install the udev rule as root. Returns True when the rule is in place afterwards."""
    if udev_current(headless, dest):
        say(f"udev rule already installed ({dest})")
        return True
    prefix = _root_prefix()
    if prefix is None:
        say("no pkexec or sudo found: install the udev rule by hand:\n" + init.udev_instructions(headless))
        return False
    with tempfile.TemporaryDirectory(prefix="wigix-") as tmp:
        rule = Path(tmp) / "70-wigix.rules"
        rule.write_text(_rule(headless))
        script = Path(tmp) / "install.sh"
        script.write_text("#!/bin/sh\nset -e\n"
                          f"install -m 0644 \"$1\" {dest}\n"
                          + "".join(f"{c}\n" for c in init.UDEV_RELOAD))
        say("installing the udev rule (asks for your password)..." if prefix else "installing the udev rule...")
        try:
            r = subprocess.run([*prefix, "sh", str(script), str(rule)], timeout=120)
        except (OSError, subprocess.TimeoutExpired) as e:
            say(f"could not run the installer: {e}")
            r = None
    if r is None or r.returncode != 0:
        say("the udev rule was not installed. By hand:\n" + init.udev_instructions(headless))
        return False
    say(f"installed {dest}; replug the panel if it is already connected")
    return True


def run(config: str | None = None, udev: bool = True, headless: bool = False, boot: bool = True,
        tray: bool | None = None, say=print) -> int:
    """Run all steps. Returns 0 when the service is enabled; udev trouble is reported but not fatal."""
    cfg = Path(config).expanduser() if config else init.DEFAULT_CONFIG
    say("1/3 udev rule")
    if udev:
        install_udev(headless, say)
    else:
        say("skipped (--no-udev)")
    say("2/3 config")
    if cfg.exists():
        say(f"keeping existing {cfg}")
    else:
        say(init.write_config(cfg))
    say("3/3 service")
    rc = autostart.enable(str(cfg), boot=boot, tray=tray, say=say)
    if rc == 0:
        say(f"done. Check it:  wigix doctor -c {cfg}   (editor: wigix url -c {cfg})")
    return rc
