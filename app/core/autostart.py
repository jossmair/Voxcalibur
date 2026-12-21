"""Native MSIX StartupTask, or the existing per-user Run backend."""
import ctypes
from enum import IntEnum
from pathlib import Path
import subprocess
import sys
import winreg

RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
VALUE = "Voxcalibur"
LEGACY_VALUE = "Voxcalibur-Legacy"



class StartupState(IntEnum):
    DISABLED = 0
    DISABLED_BY_USER = 1
    ENABLED = 2
    DISABLED_BY_POLICY = 3
    ENABLED_BY_POLICY = 4

    @property
    def enabled(self):
        return self in (self.ENABLED, self.ENABLED_BY_POLICY)

    @property
    def policy_managed(self):
        return self in (self.DISABLED_BY_POLICY, self.ENABLED_BY_POLICY)


def is_packaged():
    if sys.platform != "win32":
        return False
    length = ctypes.c_uint32(0)
    result = ctypes.windll.kernel32.GetCurrentPackageFullName(ctypes.byref(length), None)
    if result == 15700:  # APPMODEL_ERROR_NO_PACKAGE
        return False
    # Identified processes report ERROR_INSUFFICIENT_BUFFER (122).
    # All unexpected errors also fail closed: never write the classic Run key.
    return True


def packaged_command(action):
    if action not in ("status", "enable", "disable"):
        raise ValueError(action)
    return str(Path(sys.executable).with_name("VoxcaliburStartup.exe")), ["--" + action]


def packaged_state(exit_code):
    try:
        return StartupState(exit_code)
    except ValueError:
        raise OSError("StartupTask unavailable") from None


def command():
    args = [sys.executable]
    if not getattr(sys, "frozen", False):
        args.append(str(Path(__file__).resolve().parents[2] / "scripts/run_voxcalibur.py"))
    return subprocess.list2cmdline([*args, "--minimized"])


def is_enabled():
    if is_packaged():
        raise OSError("Use the native StartupTask backend for this package.")
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as key:
            for name in (VALUE, LEGACY_VALUE):
                try:
                    value, kind = winreg.QueryValueEx(key, name)
                    return kind == winreg.REG_SZ and bool(value)
                except FileNotFoundError:
                    continue
    except FileNotFoundError:
        pass
    return False


def set_enabled(enabled):
    if is_packaged():
        raise OSError("Use the native StartupTask backend for this package.")
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as key:
        if enabled:
            winreg.SetValueEx(key, VALUE, 0, winreg.REG_SZ, command())
        else:
            try:
                winreg.DeleteValue(key, VALUE)
            except FileNotFoundError:
                pass
        try:
            winreg.DeleteValue(key, LEGACY_VALUE)
        except FileNotFoundError:
            pass
