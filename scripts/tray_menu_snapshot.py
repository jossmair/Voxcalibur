"""Render the production tray menu without starting audio or global hotkeys."""
# ruff: noqa: E402 -- prepare the standalone script path/platform before Qt.
# ruff: noqa: E402 -- standalone script bootstrap precedes application imports
import os
from pathlib import Path
import sys

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from PySide6.QtGui import QFontDatabase
from PySide6.QtWidgets import QApplication
from app.ui.premium import STYLE
from app.ui.tray_menu import TrayMenu


app = QApplication([])
if not QFontDatabase.families():
    for name in ("segoeui.ttf", "segoeuib.ttf"):
        QFontDatabase.addApplicationFont(str(Path(os.environ["SystemRoot"]) / "Fonts" / name))
app.setStyle("Fusion")
app.setStyleSheet(STYLE)
menu = TrayMenu()
menu.add_command("Ouvrir Voxcalibur", "open", lambda: None)
hub = menu.add_command("Masquer l’orbe", "hub", lambda: None)
menu.add_command("Actualiser le microphone", "microphone", lambda: None)
menu.addSeparator()
menu.add_command("Quitter Voxcalibur", "quit", lambda: None)
menu.show()
app.processEvents()
menu.setActiveAction(hub)
destination = root / "docs/validation/tray-menu.png"
assert menu.grab().save(str(destination))
assert menu.grab().toImage().pixelColor(0, 0).alpha() == 0
menu.close()
print(f"Menu vérifié : {destination}")
