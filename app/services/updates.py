"""Version discovery and verified staging for desktop and Store editions."""
import hashlib
import json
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


def select_asset(data, installed, full=False):
    tag = data["tag_name"]
    if version(tag) <= version(__version__):
        return None
    kind = "Installation" if installed else "Portable"
    number = tag.removeprefix("v")
    patch = f"Voxcalibur-{number}-Update.zip"
    if not full and any(a["name"] == patch for a in data["assets"]):
        kind += "-Update"
        filename = patch
    else:
        filename = f"Voxcalibur-{number}-{kind}.zip"
    url = f"https://github.com/{REPO}/releases/download/{tag}/{filename}"
    for asset in data["assets"]:
        if (asset["name"] == filename and asset["browser_download_url"] == url
                and re.fullmatch("sha256:[0-9a-f]{64}", asset.get("digest") or "")
                and 0 < asset["size"] < 2**31):
            return tag, kind, url, asset["digest"][7:], asset["size"]
    raise ValueError("archive")


def check(full=False):
    if is_packaged():
        code = store_action("--check-update")
        if code == 0:
            return None
        if code != 10:
            raise OSError("Store")
        return ("Microsoft Store",)
    response = httpx.get(f"https://api.github.com/repos/{REPO}/releases/latest", timeout=15)
    response.raise_for_status()
    return select_asset(response.json(), Path(sys.executable).with_name("installation.json").is_file(), full)


class EngineMismatch(Exception):
    pass


def require_space(parent, size):
    free = shutil.disk_usage(parent).free
    if free < size:
        raise BufferError(f"{parent.anchor} · {free/1e9:.2f} / {size/1e9:.2f} Go")


def file_hash(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def unpack_patch(source, folder, installed, current):
    reuse = json.loads(source.read("reuse.json"))
    for name, digest in reuse.items():
        path = (current / name).resolve()
        if not name.startswith(("models/", "runtimes/")) or not path.is_relative_to(current):
            raise ValueError("path")
        if not path.is_file() or file_hash(path) != digest:
            raise EngineMismatch()
    files = [n for n in source.namelist() if n.startswith("app/")]
    if "app/Voxcalibur.exe" not in files:
        raise ValueError("package")
    if installed:
        for name in ("Installer-Voxcalibur.exe", "uninstaller.exe"):
            source.extract(name, folder)
        payload = folder / "payload.zip"
        hashes = dict(reuse)
        with zipfile.ZipFile(payload, "w") as archive:
            for name in files:
                data = source.read(name)
                archive.writestr(name[4:], data)
                hashes[name[4:]] = hashlib.sha256(data).hexdigest()
        (folder / "payload.json").write_text(json.dumps(dict(
            sha256=file_hash(payload), files=hashes, reuse=list(reuse))), "utf8")
        return folder / "Installer-Voxcalibur.exe"
    source.extractall(folder, files)
    for name in reuse:
        target = folder / "app" / name
        target.parent.mkdir(parents=True, exist_ok=True)
        try:
            os.link(current / name, target)
        except OSError:
            require_space(folder, (current / name).stat().st_size)
            shutil.copy2(current / name, target)
    return folder / "app" / "Voxcalibur.exe"


def retarget_shortcuts(old, new, extra=()):
    import win32com.client

    old, new = Path(old).resolve(), Path(new).resolve()
    shell = win32com.client.Dispatch("WScript.Shell")
    roots = [Path(shell.SpecialFolders(name)) for name in ("Desktop", "Programs", "Startup")]
    roots += [Path(os.environ["APPDATA"]) / "Microsoft/Internet Explorer/Quick Launch/User Pinned/TaskBar",
              old.parent, old.parent.parent, *extra]
    if old.parent.name == "app" and old.parent.parent.name.startswith("Voxcalibur-v"):
        roots.append(old.parent.parent.parent)
    from app.core.settings import directory
    index = directory("preferences") / "portable-links.json"
    try:
        known = json.loads(index.read_text("utf8"))
        if isinstance(known, list):
            roots += [Path(name).parent for name in known if isinstance(name, str)
                      and Path(name).drive == old.drive and Path(name).is_absolute()]
    except (OSError, ValueError):
        pass
    changed = []
    for root in set(roots):
        links = root.rglob("*.lnk") if root == roots[1] else root.glob("*.lnk")
        for path in links:
            try:
                link = shell.CreateShortcut(str(path))
                if not link.TargetPath or Path(link.TargetPath) != old:
                    continue
                link.TargetPath = str(new)
                if Path(link.WorkingDirectory) == old.parent:
                    link.WorkingDirectory = str(new.parent)
                if link.IconLocation.lower().startswith(str(old).lower() + ","):
                    link.IconLocation = str(new) + ",0"
                link.Save()
                changed.append(str(path))
            except Exception:
                continue
    if changed:
        index.write_text(json.dumps(changed), "utf8")
    return changed


def stage(update, progress):
    if update == ("Microsoft Store",):
        if store_action("--install-update") != 0:
            raise OSError("Store")
        return None
    tag, kind, url, expected, size = update
    installed = kind.startswith("Installation")
    patch = kind.endswith("-Update")
    current = Path(sys.executable).resolve().parent
    parent = Path(tempfile.gettempdir()) if installed else current.parent
    if not installed and current.parent.name.startswith("Voxcalibur-v") and current.name == "app":
        parent = current.parent.parent
    require_space(parent, size)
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
            require_space(parent, sum(info.file_size for info in source.infolist()))
            if patch:
                target = unpack_patch(source, folder, installed, current)
            else:
                source.extractall(folder)
                target = (folder / f"Installation-Voxcalibur-{tag.removeprefix('v')}" / "Installer-Voxcalibur.exe"
                          if installed else folder / "Voxcalibur.exe")
        archive.unlink()
        if not target.is_file():
            raise ValueError("package")
        if installed:
            payload = target.parent / "payload.zip"
            if payload.exists():
                with zipfile.ZipFile(payload) as contents:
                    require_space(current, sum(i.file_size for i in contents.infolist()) + 256 * 2**20)
        if not installed:
            subprocess.run([str(target), "--smoke-test"], check=True, timeout=100,
                           env={**os.environ, "VOXCALIBUR_DATA": str(folder / ".check")})
            shutil.rmtree(folder / ".check", ignore_errors=True)
        return target
    except Exception:
        shutil.rmtree(folder, ignore_errors=True)
        raise
