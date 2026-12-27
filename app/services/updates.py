"""Version discovery and verified staging for desktop and Store editions."""
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

import httpx
from app import __version__
from app.core.autostart import is_packaged

REPO = "jossmair/Voxcalibur"
STORE = "ms-windows-store://pdp/?ProductId=9NH8XXKQ83ZV"


def store_action(action):
    helper = Path(sys.executable).with_name("VoxcaliburStartup.exe")
    return subprocess.run([str(helper), action], timeout=3600, creationflags=subprocess.CREATE_NO_WINDOW).returncode


def version(text):
    if not re.fullmatch(r"v?\d+\.\d+\.\d+", text):
        raise ValueError("version")
    return tuple(map(int, text.lstrip("v").split(".")))


def select_asset(data, installed):
    tag = data["tag_name"]
    if version(tag) <= version(__version__):
        return None
    kind = "Installation" if installed else "Portable"
    filename = f"Voxcalibur-{tag[1:]}-{kind}.zip"
    url = f"https://github.com/{REPO}/releases/download/{tag}/{filename}"
    for asset in data["assets"]:
        if (asset["name"] == filename and asset["browser_download_url"] == url
                and re.fullmatch("sha256:[0-9a-f]{64}", asset.get("digest") or "")
                and 0 < asset["size"] < 2**31):
            return tag, kind, url, asset["digest"][7:], asset["size"]
    raise ValueError("archive")


def check():
    if is_packaged():
        code = store_action("--check-update")
        if code == 0:
            return None
        if code != 10:
            raise OSError("Store")
        return ("Microsoft Store",)
    response = httpx.get(f"https://api.github.com/repos/{REPO}/releases/latest", timeout=15)
    response.raise_for_status()
    return select_asset(response.json(), Path(sys.executable).with_name("installation.json").is_file())


def stage(update, progress):
    if update == ("Microsoft Store",):
        if store_action("--install-update") != 0:
            raise OSError("Store")
        return None
    tag, kind, url, expected, size = update
    installed = kind == "Installation"
    parent = Path(tempfile.gettempdir()) if installed else Path(sys.executable).parent.parent
    if shutil.disk_usage(parent).free < size * 3:
        raise BufferError()
    folder = Path(tempfile.mkdtemp(prefix=f"Voxcalibur-{tag}-", dir=parent))
    try:
        archive = folder / "update.zip"
        digest = hashlib.sha256()
        with httpx.stream("GET", url, follow_redirects=True, timeout=60) as response, archive.open("xb") as stream:
            response.raise_for_status()
            if response.url.scheme != "https":
                raise ValueError("HTTPS")
            last = -1
            for chunk in response.iter_bytes(1024 * 1024):
                stream.write(chunk)
                digest.update(chunk)
                if stream.tell() > size:
                    raise ValueError("length")
                percent = stream.tell() * 100 // size
                if percent != last:
                    progress(percent)
                    last = percent
        if archive.stat().st_size != size or digest.hexdigest() != expected:
            raise ValueError("SHA-256")
        with zipfile.ZipFile(archive) as source:
            for info in source.infolist():
                if any(part in ("..", ".") or ":" in part for part in info.filename.split("/")) or (
                    info.filename.startswith("/") or "\\" in info.filename
                ):
                    raise ValueError("path")
            source.extractall(folder)
        archive.unlink()
        target = (folder / f"Installation-Voxcalibur-{tag[1:]}" / "Installer-Voxcalibur.exe"
                  if installed else folder / "Voxcalibur.exe")
        if not target.is_file():
            raise ValueError("package")
        if not installed:
            subprocess.run([str(target), "--smoke-test"], check=True, timeout=100,
                           env={**os.environ, "VOXCALIBUR_DATA": str(folder / ".check")})
            shutil.rmtree(folder / ".check", ignore_errors=True)
        return target
    except Exception:
        shutil.rmtree(folder, ignore_errors=True)
        raise
