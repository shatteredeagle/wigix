# SPDX-License-Identifier: GPL-3.0-only
import subprocess
from pathlib import Path

import pytest

from wigix import autostart, init, install


def test_udev_current_matches_only_exact_rule(tmp_path):
    f = tmp_path / "r"
    assert not install.udev_current(False, str(f))
    f.write_text(init.UDEV_RULE)
    assert install.udev_current(False, str(f))
    assert not install.udev_current(True, str(f))


def test_install_udev_skips_when_current(tmp_path, monkeypatch):
    f = tmp_path / "r"
    f.write_text(init.UDEV_RULE)
    monkeypatch.setattr(install.subprocess, "run", lambda *a, **k: pytest.fail("must not elevate"))
    out = []
    assert install.install_udev(False, out.append, str(f))
    assert "already installed" in out[0]


def test_install_udev_elevates_and_passes_rule(tmp_path, monkeypatch):
    seen = {}

    def fake_run(cmd, **kw):
        seen["cmd"] = cmd
        seen["rule"] = Path(cmd[-1]).read_text()
        seen["script"] = Path(cmd[-2]).read_text()
        return subprocess.CompletedProcess(cmd, 0)
    monkeypatch.setattr(install, "_root_prefix", lambda: ["pkexec"])
    monkeypatch.setattr(install.subprocess, "run", fake_run)
    assert install.install_udev(True, lambda m: None, str(tmp_path / "x"))
    assert seen["cmd"][:2] == ["pkexec", "sh"]
    assert seen["rule"] == init.UDEV_RULE_HEADLESS
    assert "udevadm control --reload" in seen["script"]


def test_install_udev_failure_prints_manual_steps(tmp_path, monkeypatch):
    monkeypatch.setattr(install, "_root_prefix", lambda: ["sudo"])
    monkeypatch.setattr(install.subprocess, "run", lambda c, **k: subprocess.CompletedProcess(c, 1))
    out = []
    assert not install.install_udev(False, out.append, str(tmp_path / "x"))
    assert any("sudo tee" in m for m in out)


def test_install_udev_no_elevator(tmp_path, monkeypatch):
    monkeypatch.setattr(install, "_root_prefix", lambda: None)
    out = []
    assert not install.install_udev(False, out.append, str(tmp_path / "x"))
    assert "by hand" in out[0]


def test_run_writes_config_once_and_enables_service(tmp_path, monkeypatch):
    cfg = tmp_path / "wigix" / "dashboard.yaml"
    calls = []
    monkeypatch.setattr(install, "install_udev", lambda h, say: calls.append(("udev", h)) or True)
    monkeypatch.setattr(autostart, "enable", lambda c, boot, tray, say: calls.append(("enable", c, boot, tray)) or 0)
    assert install.run(str(cfg), headless=True, say=lambda m: None) == 0
    assert cfg.exists()
    assert calls == [("udev", True), ("enable", str(cfg), True, None)]
    cfg.write_text("pages: []\n")
    install.run(str(cfg), udev=False, boot=False, say=lambda m: None)
    assert cfg.read_text() == "pages: []\n"          # existing config is never overwritten
    assert calls[-1] == ("enable", str(cfg), False, None)


def test_run_returns_enable_failure(tmp_path, monkeypatch):
    monkeypatch.setattr(autostart, "enable", lambda *a, **k: 1)
    assert install.run(str(tmp_path / "c.yaml"), udev=False, say=lambda m: None) == 1
