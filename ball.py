import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QPen

R = 28
GRAVITY = 0.8
BOUNCE = 0.75   # higher = bouncier (keep below 1)


class Ball:
    def __init__(self):
        self.x, self.y = 540, 480
        self.vx = self.vy = self.angle = 0
        self.grab = None

    def press(self, pos):
        offset = pos - QPointF(self.x, self.y)
        if offset.manhattanLength() > R * 1.5:
            return False
        self.grab = offset
        self.vx = self.vy = 0
        return True

    def drag(self, pos):
        new = pos - self.grab
        self.vx = max(-35, min(35, new.x() - self.x))
        self.vy = max(-35, min(35, new.y() - self.y))
        self.x, self.y = new.x(), new.y()

    def step(self, width, height):
        if self.grab is not None:
            self.vx *= 0.7     # holding still means a gentle drop
            self.vy *= 0.7
            return
        self.vy += GRAVITY
        self.x += self.vx
        self.y += self.vy
        self.vx *= 0.995

        if not R <= self.x <= width - R:    # walls
            self.x = max(R, min(width - R, self.x))
            self.vx *= -BOUNCE
        if self.y < R:           # ceiling
            self.y, self.vy = R, -self.vy * BOUNCE
        ground = height - 130 -R
        if self.y >= ground:
            self.y, self.vy = ground, -self.vy * BOUNCE
            self.vx *= 0.97
            if abs(self.vy) < 1.5:
                self.vy = 0
        self.angle += math.degrees(self.vx / R)

    def draw(self, p):
        p.save()
        p.translate(self.x, self.y)
        p.rotate(self.angle)
        circle = QRectF(-R, -R, R * 2, R * 2)
        p.setPen(QPen(QColor("#4a2b3f"), 3))
        p.setBrush(QColor("#ff6b81"))
        p.drawEllipse(circle)
        p.setBrush(QColor("white"))
        p.drawChord(circle, 60 * 16, 60 * 16)
        p.drawChord(circle, 240 * 16, 60 * 16)
        p.setPen(Qt.NoPen)
        p.drawEllipse(QRectF(-7, -7, 14, 14))
        p.restore()