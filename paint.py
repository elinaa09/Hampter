from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPainter, QPen, QPixmap
from PySide6.QtWidgets import (QDialog, QHBoxLayout, QPushButton, QVBoxLayout,
                               QWidget)

class Canvas(QWidget):
    def __init__(self, base, ink):
        super().__init__()
        self.base, self.ink = base, ink
        self.color, self.size_, self.last = QColor("black"), 5, None
        self.setFixedSize(base.size())

    def paintEvent(self, event):
        p = QPainter(self)
        p.drawPixmap(0, 0, self.base)
        p.drawPixmap(0, 0, self.ink)

    def stroke(self, pos):
        p = QPainter(self.ink)
        if self.color is None:  # eraser
            p.setCompositionMode(QPainter.CompositionMode_Clear)
        width = self.size_ * (4 if self.color is None else 1)
        p.setPen(QPen(self.color or QColor("black"), width,
                      Qt.SolidLine, Qt.RoundCap))
        p.drawLine(self.last, pos)
        p.end()
        self.last = pos
        self.update()

    def mousePressEvent(self, event):
        self.last = event.position()
        self.stroke(self.last)

    def mouseMoveEvent(self, event):
        self.stroke(event.position())

class PaintDialog(QDialog):
    def __init__(self, parent, base, ink=None):
        super().__init__(parent)
        self.setWindowTitle("Draw")
        if ink is None or ink.isNull():
            ink = QPixmap(base.size())
            ink.fill(Qt.transparent)
            self.canvas = Canvas(base, ink)
        layout = QVBoxLayout(self)
        layout.addWidget(self.canvas) 

        colors = QHBoxLayout()
        for name in ("black", "red", "orange", "gold", "green", "blue",
                     "purple", "hotpink", "white"):
            b = QPushButton()
            b.setFixedSize(30, 30)
            b.setStyleSheet(f"background:{name}; border-radius:15px;")
            b.clicked.connect(lambda _=False, n=name: self.pick(QColor(n)))
            colors.addWidget(b)
        layout.addLayout(colors)

        tools = QHBoxLayout()
        for text, job in (("Thin", lambda: self.brush(5)),
                          ("Thick", lambda: self.brush(12)),
                          ("Eraser", lambda: self.pick(None)),
                          ("Save", self.accept)):
            b = QPushButton(text)
            b.clicked.connect(lambda _=False, j=job: j())
            tools.addWidget(b)
        layout.addLayout(tools)

    def pick(self, color):
        self.canvas.color = color

    def brush(self, size):
        self.canvas.size_ = size

    def result_picture(self):
        picture = self.canvas.base.copy()
        p = QPainter(picture)
        p.drawPixmap(0, 0, self.canvas.ink)
        p.end()
        return picture 