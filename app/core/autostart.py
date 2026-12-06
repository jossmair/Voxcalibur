"""The app owns only its per-user Windows Run value."""
import ctypes
from functools import lru_cache
from pathlib import Path
import subprocess
import sys
import winreg

RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
VALUE = "Voxcalibur"
LEGACY_VALUE = "Voxcalibur-Legacy"
APPMODEL_ERROR_NO_PACKAGE = 15700


def _package_status():
    get_current_package = ctypes.WinDLL("kernel32").GetCurrentPackageFullName
    get_current_package.argtypes = [ctypes.POINTER(ctypes.c_uint32), ctypes.c_wchar_p]
    get_current_package.restype = ctypes.c_long
    length = ctypes.c_uint32()
    return get_current_package(ctypes.byref(length), None)


@lru_cache(maxsize=1)
def registry_startup_available():
    """Only an unpackaged process may register its executable in HKCU Run."""
    try:
        # A packaged executable lives in a versioned location that can change
        # on update. It needs a manifest StartupTask, not this registry value.
        return _package_status() == APPMODEL_ERROR_NO_PACKAGE
    except (AttributeError, OSError):
        return False


def command():
    args = [sys.executable]
    if not getattr(sys, "frozen", False):
        args.append(str(Path(__file__).resolve().parents[2] / "scripts/run_voxcalibur.py"))
    return subprocess.list2cmdline([*args, "--minimized"])


def is_enabled():
    if not registry_startup_available():
        return False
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
    if not registry_startup_available():
        raise OSError("Le démarrage Windows n’est pas proposé dans le paquet Microsoft Store.")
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
