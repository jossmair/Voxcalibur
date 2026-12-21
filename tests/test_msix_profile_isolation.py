"""Store and standalone installations do not implicitly share vocabularies."""
from app.core import settings


def test_msix_does_not_read_or_update_classic_dictionary(monkeypatch, tmp_path):
    monkeypatch.delenv("VOXCALIBUR_DATA", raising=False)
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    monkeypatch.setattr(settings, "current_package_family", lambda: None)
    classic = settings.Settings(vocabulary=[{"name": "PrivateFixture", "aliases": []}])
    classic.save()
    path = settings.data_root() / "preferences/settings.json"
    original = path.read_bytes()
    family = "JossTice.Voxcalibur_testpublisher"
    monkeypatch.setattr(settings, "current_package_family", lambda: family)
    assert settings.data_root() == tmp_path / "Packages" / family / "LocalState" / "Voxcalibur"
    store = settings.Settings.load()
    assert store.vocabulary == []
    store.vocabulary = [{"name": "Voxcalibur", "aliases": [], "category": "product"}]
    store.save()
    assert [entry["name"] for entry in settings.Settings.load().vocabulary] == ["Voxcalibur"]
    assert path.read_bytes() == original
    monkeypatch.setattr(settings, "current_package_family", lambda: None)
    assert [entry["name"] for entry in settings.Settings.load().vocabulary] == ["PrivateFixture"]


def test_explicit_development_profile_override(monkeypatch, tmp_path):
    monkeypatch.setenv("VOXCALIBUR_DATA", str(tmp_path))
    monkeypatch.setattr(settings, "current_package_family", lambda: "Package_Family")
    assert settings.data_root() == tmp_path
