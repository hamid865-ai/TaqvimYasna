# -*- coding: utf-8 -*-
"""Hogwarts-inspired wand cursor and lightweight magical click particles."""

import math
import random
import time

from PyQt5.QtCore import QObject, QPointF, QEvent, Qt, QTimer
from PyQt5.QtGui import (
    QColor, QCursor, QLinearGradient, QPainter, QPen, QPixmap, QRadialGradient
)
from PyQt5.QtWidgets import QApplication, QWidget


def _wand_cursor():
    pixmap = QPixmap(48, 48)
    pixmap.fill(Qt.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.Antialiasing)

    # A tapered wooden wand, angled toward the upper-right.
    shadow = QPen(QColor(20, 10, 8, 220), 8, Qt.SolidLine, Qt.RoundCap)
    painter.setPen(shadow)
    painter.drawLine(QPointF(8, 40), QPointF(39, 7))

    wood = QLinearGradient(9, 39, 39, 7)
    wood.setColorAt(0.0, QColor("#5a2e1d"))
    wood.setColorAt(0.45, QColor("#d7a45b"))
    wood.setColorAt(1.0, QColor("#f8e7ad"))
    painter.setPen(QPen(wood, 4.5, Qt.SolidLine, Qt.RoundCap))
    painter.drawLine(QPointF(8, 40), QPointF(39, 7))

    painter.setPen(QPen(QColor("#f4d28a"), 1.1))
    painter.drawLine(QPointF(10, 37), QPointF(36, 9))
    painter.setPen(QPen(QColor("#8b542e"), 2.2))
    painter.drawLine(QPointF(12, 35), QPointF(16, 39))
    painter.drawLine(QPointF(16, 31), QPointF(20, 35))

    glow = QRadialGradient(39, 7, 9)
    glow.setColorAt(0, QColor(255, 246, 190, 245))
    glow.setColorAt(0.35, QColor(255, 204, 100, 170))
    glow.setColorAt(1, QColor(255, 190, 80, 0))
    painter.setPen(Qt.NoPen)
    painter.setBrush(glow)
    painter.drawEllipse(QPointF(39, 7), 9, 9)
    painter.setBrush(QColor("#fff3c4"))
    painter.drawEllipse(QPointF(39, 7), 2.2, 2.2)
    painter.end()
    return QCursor(pixmap, 8, 40)


class _MagicOverlay(QWidget):
    """Transparent overlay that paints short-lived sparkles above the UI."""

    def __init__(self, parent):
        super().__init__(parent)
        self.setAttribute(Qt.WA_TransparentForMouseEvents, True)
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WA_NoSystemBackground, True)
        self.setAttribute(Qt.WA_ShowWithoutActivating, True)
        self.particles = []
        self.rings = []
        self.timer = QTimer(self)
        self.timer.setInterval(30)
        self.timer.timeout.connect(self._advance)

    def sparkle(self, x, y, burst=False):
        count = 22 if burst else 2
        for index in range(count):
            angle = random.uniform(0, math.pi * 2)
            speed = random.uniform(65, 210) if burst else random.uniform(12, 34)
            life = random.uniform(0.38, 0.82) if burst else random.uniform(0.22, 0.42)
            self.particles.append({
                "x": float(x), "y": float(y),
                "vx": math.cos(angle) * speed,
                "vy": math.sin(angle) * speed,
                "life": life, "max": life,
                "size": random.uniform(1.7, 4.0),
                "color": random.choice(["#fff1bd", "#ffd16e", "#d9b8ff", "#9bd9ff"])
            })
        if burst:
            self.rings.append({"x": float(x), "y": float(y), "radius": 5.0, "life": 0.42})
        if not self.timer.isActive():
            self.timer.start()
        self.update()

    def _advance(self):
        step = 0.03
        for particle in self.particles:
            particle["x"] += particle["vx"] * step
            particle["y"] += particle["vy"] * step
            particle["vx"] *= 0.965
            particle["vy"] = particle["vy"] * 0.965 + 18 * step
            particle["life"] -= step
        self.particles = [p for p in self.particles if p["life"] > 0]

        for ring in self.rings:
            ring["radius"] += 8
            ring["life"] -= step
        self.rings = [r for r in self.rings if r["life"] > 0]

        self.update()
        if not self.particles and not self.rings:
            self.timer.stop()

    def paintEvent(self, event):
        if not self.particles and not self.rings:
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        for ring in self.rings:
            alpha = max(0, min(1, ring["life"] / 0.42))
            color = QColor("#f4cf7c")
            color.setAlphaF(alpha * 0.8)
            painter.setBrush(Qt.NoBrush)
            painter.setPen(QPen(color, 2))
            painter.drawEllipse(QPointF(ring["x"], ring["y"]),
                                ring["radius"], ring["radius"] * 0.72)

        for particle in self.particles:
            alpha = max(0, min(1, particle["life"] / particle["max"]))
            color = QColor(particle["color"])
            color.setAlphaF(alpha)
            painter.setPen(Qt.NoPen)
            painter.setBrush(color)
            x, y, size = particle["x"], particle["y"], particle["size"]
            painter.drawEllipse(QPointF(x, y), size, size)
            if size > 2.5:
                painter.setPen(QPen(color, 1))
                painter.drawLine(QPointF(x - size * 1.8, y),
                                 QPointF(x + size * 1.8, y))
                painter.drawLine(QPointF(x, y - size * 1.8),
                                 QPointF(x, y + size * 1.8))
        painter.end()


class MagicEffects(QObject):
    """Enable a wand cursor and click/trail particles for the magic theme only."""

    def __init__(self, window):
        super().__init__(window)
        self.window = window
        self.overlay = _MagicOverlay(window)
        self.overlay.setGeometry(window.rect())
        self.enabled = False
        self.cursor_installed = False
        self.last_trail = 0.0
        app = QApplication.instance()
        if app is not None:
            app.installEventFilter(self)

    def set_enabled(self, enabled):
        enabled = bool(enabled)
        if enabled == self.enabled:
            if enabled:
                self.overlay.raise_()
            return
        self.enabled = enabled
        app = QApplication.instance()
        if enabled:
            if app is not None and not self.cursor_installed:
                app.setOverrideCursor(_wand_cursor())
                self.cursor_installed = True
            self.overlay.setGeometry(self.window.rect())
            self.overlay.show()
            self.overlay.raise_()
        else:
            self.overlay.hide()
            self.overlay.particles = []
            self.overlay.rings = []
            self.overlay.timer.stop()
            if app is not None and self.cursor_installed:
                app.restoreOverrideCursor()
            self.cursor_installed = False

    def eventFilter(self, watched, event):
        if not self.enabled:
            return False
        event_type = event.type()

        if watched is self.window and event_type == QEvent.Resize:
            self.overlay.setGeometry(self.window.rect())
            self.overlay.raise_()
            return False

        if event_type == QEvent.MouseButtonPress:
            if hasattr(event, "globalPos"):
                point = self.window.mapFromGlobal(event.globalPos())
                if self.window.rect().contains(point):
                    self.overlay.sparkle(point.x(), point.y(), True)
                    self.overlay.raise_()

        elif event_type == QEvent.MouseMove:
            now = time.monotonic()
            if now - self.last_trail >= 0.055:
                point = self.window.mapFromGlobal(event.globalPos())
                if self.window.rect().contains(point):
                    self.overlay.sparkle(point.x(), point.y(), False)
                    self.last_trail = now

        return False

    def shutdown(self):
        self.set_enabled(False)
        app = QApplication.instance()
        if app is not None:
            app.removeEventFilter(self)
