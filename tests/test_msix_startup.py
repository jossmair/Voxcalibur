"""Contract shared by the Windows helper, the Qt toggle and the legacy path."""
import pytest
from app.core import autostart


@pytest.mark.parametrize(("exit_code", "enabled", "policy"), [
    (0, False, False), (1, False, False), (2, True, False),
    (3, False, True), (4, True, True),
])
def test_native_startup_exit_status(exit_code, enabled, policy):
    state = autostart.packaged_state(exit_code)
    assert state.enabled is enabled
    assert state.policy_managed is policy


@pytest.mark.parametrize("exit_code", [None, -1, 100, 101, 102, 255])
def test_native_failure_is_not_an_enabled_status(exit_code):
    with pytest.raises(OSError):
        autostart.packaged_state(exit_code)


@pytest.mark.parametrize("action", ["status", "enable", "disable"])
def test_packaged_helper_invocation_is_explicit(monkeypatch, tmp_path, action):
    monkeypatch.setattr(autostart.sys, "executable", str(tmp_path / "Path with spaces" / "Voxcalibur.exe"))
    program, arguments = autostart.packaged_command(action)
    assert program == str(tmp_path / "Path with spaces" / "VoxcaliburStartup.exe")
    assert arguments == ["--" + action]


def test_packaged_process_never_falls_back_to_run_registry(monkeypatch):
    monkeypatch.setattr(autostart, "is_packaged", lambda: True)

    def wrong_backend(*args):
        pytest.fail("Packaged application entered classic Run-key backend")

    monkeypatch.setattr(autostart.winreg, "OpenKey", wrong_backend)
    monkeypatch.setattr(autostart.winreg, "CreateKey", wrong_backend)
    with pytest.raises(OSError):
        autostart.is_enabled()
    for enabled in (True, False):
        with pytest.raises(OSError):
            autostart.set_enabled(enabled)
