import hashlib
import io
import zipfile

import pytest
from app.core.controller import Controller
from app.core.settings import Settings
from app.core.text import TextLedger
from app.core.text_options import Vocabulary, normalize_vocabulary
from app.services import updates


def test_snapshot_applies_before_worker_queue_and_survives_reload(tmp_path, monkeypatch):
    monkeypatch.setenv("VOXCALIBUR_DATA", str(tmp_path))
    entries = [
        {"name": "Ci-joint", "aliases": ["six juin"]},
        {"name": "Ci-joint", "aliases": ["Si-joint"]},
        {"name": "Rocareno", "variants": ["double", "spacing", "sounds"]},
    ]
    Settings(vocabulary=entries).save()
    words = Settings.load().vocabulary
    assert len(words) == 2 and words[0]["aliases"] == ["six juin", "Si-joint"]
    c = Controller(Settings(), None)
    c.request("text_options", {"vocabulary": words})
    c.ledger = TextLedger()
    c.ledger.pending.extend(["six ", "juin si joint Roccaréno Rocar reno Roka reno"])
    c._finalize_text()
    assert c.ledger.pending[0].startswith("Ci-joint Ci-joint Rocareno ")
    assert Vocabulary(words).correct("Rocarreno Roca reno Rokareno") == "Rocareno Rocareno Rocareno"


def test_explicit_alias_wins_over_auto():
    words = normalize_vocabulary([{"name":"Rocareno","variants":["double"]},
                                  {"name":"Autre","aliases":["Roccaréno"]}])
    assert Vocabulary(words).correct("roccareno") == "Autre"


def test_update_digest_and_asset(tmp_path, monkeypatch):
    data = io.BytesIO()
    with zipfile.ZipFile(data, "w") as archive:
        archive.writestr("Installation-Voxcalibur-9.0.0/Installer-Voxcalibur.exe", b"fixture")
    content = data.getvalue()
    filename = "Voxcalibur-9.0.0-Installation.zip"
    url = f"https://github.com/{updates.REPO}/releases/download/v9.0.0/{filename}"
    asset = dict(name=filename, browser_download_url=url, size=len(content),
                 digest="sha256:" + hashlib.sha256(content).hexdigest())
    release = dict(tag_name="v9.0.0", assets=[asset])
    monkeypatch.setattr(updates.tempfile, "gettempdir", lambda: str(tmp_path))
    monkeypatch.setattr(updates.shutil, "disk_usage", lambda _: type("Disk", (), {"free": 100000}))
    client = updates.httpx.Client(transport=updates.httpx.MockTransport(
        lambda request: updates.httpx.Response(200, content=content)))
    monkeypatch.setattr(updates.httpx, "stream", client.stream)
    assert updates.stage(updates.select_asset(release, True), lambda _: None).read_bytes() == b"fixture"
    asset["digest"] = "sha256:" + "0" * 64
    with pytest.raises(ValueError, match="SHA-256"):
        updates.stage(updates.select_asset(release, True), lambda _: None)
    assert len(list(tmp_path.iterdir())) == 1
    client.close()


def test_light_portable_checks_and_reuses_engine(tmp_path):
    import json
    from app.services import updates
    model = tmp_path / "models/model.gguf"
    model.parent.mkdir()
    model.write_bytes(b"unchanged")
    with zipfile.ZipFile(tmp_path / "patch.zip", "w") as archive:
        archive.writestr("app/Voxcalibur.exe", b"fixture")
        archive.writestr("reuse.json", json.dumps({"models/model.gguf": updates.file_hash(model)}))
    with zipfile.ZipFile(tmp_path / "patch.zip") as archive:
        exe = updates.unpack_patch(archive, tmp_path / "new", False, tmp_path)
        assert exe.read_bytes() == b"fixture"
        assert model.samefile(exe.parent / "models/model.gguf")
        model.unlink()
        with pytest.raises(updates.EngineMismatch):
            updates.unpack_patch(archive, tmp_path / "missing", False, tmp_path)
