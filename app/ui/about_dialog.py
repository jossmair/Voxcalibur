"""Frameless, keyboard-accessible information panel."""
import os
import subprocess
from PySide6.QtCore import Qt, QRectF, QThread, Signal
from app.services import updates
from PySide6.QtGui import QPainter, QPainterPath, QPixmap, QColor, QPen, QLinearGradient, QFont
from PySide6.QtWidgets import QDialog, QLabel, QPushButton
from app import __version__
from app.ui.caption_button import CaptionButton
from app.ui.premium import asset


class UpdateJob(QThread):
    progress = Signal(int)

    def __init__(self, update, parent):
        super().__init__(parent)
        self.update = update
        self.result = None
        self.error = ""

    def run(self):
        try:
            self.result = updates.stage(self.update, self.progress.emit) if self.update else updates.check()
        except updates.EngineMismatch:
            try:
                self.result = updates.check(full=True)
                self.error = "Moteur différent. Version complète requise."
            except Exception:
                self.error = "Échec de la mise à jour. Réessayez."
        except BufferError as error:
            self.error = "Espace disque insuffisant."
            self.space = str(error)
        except updates.httpx.HTTPError:
            self.error = "Connexion à GitHub impossible."
        except ValueError:
            self.error = "Archive non vérifiée. Installation annulée."
        except Exception:
            self.error = "Échec de la mise à jour. Réessayez."


class UpdateButton(QPushButton):
    """Gold bevel and engraved refresh or download symbol."""

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        hover = self.underMouse() and self.isEnabled()
        down = self.isDown()
        if not self.isEnabled():
            p.setOpacity(.62)
        w, h = self.width(), self.height()

        def outline(inset):
            path = QPainterPath()
            cut = 12 + inset * .4
            path.moveTo(cut, inset)
            for x, y in ((w-cut, inset), (w-inset, cut), (w-inset, h-cut), (w-cut, h-inset),
                         (cut, h-inset), (inset, h-cut), (inset, cut)):
                path.lineTo(x, y)
            path.closeSubpath()
            return path

        gold = QLinearGradient(0, 0, w, h)
        for pos, color in [(0, "#ffaf40"), (.18, "#ffedb0"), (.39, "#b36b25"),
                           (.58, "#ffe892"), (.8, "#bd6d23"), (1, "#ffcd76")]:
            gold.setColorAt(pos, QColor(color))
        face = QLinearGradient(0, 0, 0, h)
        face.setColorAt(0, QColor("#ad6020" if hover else "#76421d"))
        face.setColorAt(.5, QColor("#542908" if hover else "#341b0c"))
        face.setColorAt(1, QColor("#241307"))
        p.setPen(QPen(gold, 1.8 if hover else 1.3))
        p.setBrush(QColor("#271306") if down else face)
        p.drawPath(outline(2))
        p.setBrush(Qt.NoBrush)
        p.setPen(QPen(QColor("#fff1ac" if self.hasFocus() and self.focusVisible else "#ac7134"), .85))
        p.drawPath(outline(5))
        p.translate(0, 1 if down else 0)
        p.setFont(QFont("Segoe UI"))
        font = p.font()
        font.setPixelSize(14)
        font.setWeight(QFont.DemiBold)
        p.setFont(font)
        while p.fontMetrics().horizontalAdvance(self.text()) > w-72 and font.pixelSize() > 11:
            font.setPixelSize(font.pixelSize()-1)
            p.setFont(font)
        p.setPen(QColor("#fff3d4"))
        p.drawText(QRectF(44, 0, w-59, h), Qt.AlignCenter, self.text())
        p.translate((w-p.fontMetrics().horizontalAdvance(self.text()))/2 - 7, h/2)
        p.setPen(QPen(QColor("#ffce78"), 1.8, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        if self.install:
            p.drawLine(0,-8,0,3)
            p.drawLine(-4,-1,0,3)
            p.drawLine(4,-1,0,3)
            p.drawLine(-7,7,7,7)
        else:
            for _ in range(2):
                p.drawArc(QRectF(-8,-8,16,16), 24*16, 145*16)
                p.drawLine(-8,-1,-8,-6)
                p.drawLine(-8,-1,-3,-2)
                p.rotate(180)
        p.end()

    install = False
    focusVisible = False

    def focusInEvent(self, event):
        self.focusVisible = event.reason() in (Qt.TabFocusReason, Qt.BacktabFocusReason)
        super().focusInEvent(event)


class AboutDialog(QDialog):
    def __init__(self, parent):
        super().__init__(parent, Qt.Dialog | Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setFixedSize(608, 342)
        t = self.t = parent.t
        self.update_info = None
        self.job = None
        self.setWindowTitle(t("À propos") + " — Voxcalibur")
        self.art = QPixmap(str(asset("about.png")))
        close = CaptionButton(True)
        close.setParent(self)
        close.move(551, 23)
        close.setAccessibleName(t("Fermer"))
        close.setToolTip(t("Fermer"))
        close.setAutoDefault(False)
        close.clicked.connect(self.reject)

        def caption(text, y, height, style):
            line = QLabel(text, self)
            line.setGeometry(246, y, 332, height)
            line.setAlignment(Qt.AlignCenter)
            line.setAttribute(Qt.WA_TransparentForMouseEvents)
            line.setStyleSheet("background:transparent;border:none;" + style)

        caption(t("À propos").upper(), 63, 24, "font:600 12px 'Segoe UI';letter-spacing:3px;color:#edb568")
        caption("Voxcalibur", 91, 60, "font:46px Georgia;color:#fff0d3")
        caption("Version " + __version__, 151, 24, "font:14px Georgia;color:#ffc878")
        caption(t("Dictée locale hors ligne."), 190, 30, "font:16px 'Segoe UI';color:#fff1dc")
        self.status = QLabel("", self)
        self.status.setGeometry(235, 217, 345, 39)
        self.status.setAlignment(Qt.AlignCenter)
        self.status.setWordWrap(True)
        self.status.setStyleSheet("color:#ffc479;background:transparent;font:13px 'Segoe UI'")
        done = self.action = UpdateButton(t("Rechercher une mise à jour"), self)
        done.setGeometry(275, 258, 274, 46)
        done.setCursor(Qt.PointingHandCursor)
        done.setDefault(True)
        done.clicked.connect(self.start_update)
        done.setFocus()

    def reject(self):
        if not self.job or not self.job.isRunning():
            super().reject()

    def start_update(self):
        if self.update_info and self.parent().controller.session_pending:
            self.status.setText(self.t("Terminez la dictée en cours."))
            return
        self.action.setEnabled(False)
        self.status.setText(self.t("Mise à jour en cours…" if self.update_info else "Recherche en cours…"))
        self.job = UpdateJob(self.update_info, self)
        self.job.progress.connect(lambda n: self.status.setText(f"{n} %" if n < 100 else self.t("Vérification…")))
        self.job.finished.connect(self.finished_update)
        self.job.start()

    def finished_update(self):
        self.action.setEnabled(True)
        if self.job.error:
            message = self.t(self.job.error)
            if self.job.result:
                self.update_info = self.job.result
                message += f" · {self.update_info[-1]/1e6:.0f} Mo"
            if hasattr(self.job, "space"):
                message += " " + self.job.space
            self.status.setText(message)
            if updates.is_packaged():
                os.startfile(updates.STORE)
            return
        if not self.update_info:
            self.update_info = self.job.result
            if self.update_info:
                details = self.update_info[0]
                if len(self.update_info) > 1:
                    kind = "Mise à jour légère" if self.update_info[1].endswith("-Update") else "Version complète"
                    details += f" · {self.t(kind)} · {self.update_info[-1]/1e6:.0f} Mo"
                self.status.setText(details)
                self.action.install = True
                self.action.setText(self.t("Installer la mise à jour"))
            else:
                channel = "Microsoft Store" if updates.is_packaged() else "GitHub"
                self.status.setText(f"{channel} · {self.t('Voxcalibur est à jour.')}")
            return
        target = self.job.result
        if not target:
            self.status.setText(self.t("Mise à jour installée."))
            self.action.hide()
        elif self.parent().controller.session_pending:
            self.status.setText(self.t("Terminez la dictée en cours."))
            self.action.clicked.disconnect()
            self.action.clicked.connect(self.finished_update)
        elif target.name == "Installer-Voxcalibur.exe":
            try:
                subprocess.Popen([str(target)], cwd=target.parent)
                self.accept()
            except OSError:
                self.status.setText(self.t("Échec de la mise à jour. Réessayez."))
        else:
            self.parent().portable_update.emit(str(target))
            self.accept()

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.windowHandle().startSystemMove()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHints(QPainter.Antialiasing | QPainter.SmoothPixmapTransform)
        path = QPainterPath()
        path.addRoundedRect(QRectF(self.rect()), 14, 14)
        painter.setClipPath(path)
        painter.drawPixmap(self.rect(), self.art)
