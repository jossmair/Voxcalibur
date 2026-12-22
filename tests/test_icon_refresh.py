"""The Windows icons reproduce the six-icon Salle des Boss gold palette."""
from hashlib import sha256
from pathlib import Path
from PIL import Image

ASSETS = Path(__file__).resolve().parents[1] / "assets"
MASTER_SHA = "0caaf0845a8b23f20cba95c5e53130335efadcc900bf503d16c53c04026fcd89"
ICO_SHA = "b2661b405ef453d17deed6034f8e17dfcd12d07172177f52c5d433a0246d16e1"


def test_release_icon_uses_approved_master():
    master = ASSETS / "voxcalibur-emblem.png"
    png = ASSETS / "voxcalibur.png"
    ico = ASSETS / "voxcalibur.ico"
    assert sha256(master.read_bytes()).hexdigest() == MASTER_SHA
    assert sha256(png.read_bytes()).hexdigest() == MASTER_SHA
    assert sha256(ico.read_bytes()).hexdigest() == ICO_SHA
    with Image.open(master) as image:
        assert image.mode == "RGBA" and image.size == (256, 256)
        assert image.getextrema()[3][0] == 0
    with Image.open(ico) as image:
        assert {(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)} <= image.ico.sizes()
