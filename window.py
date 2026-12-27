"""The game window."""
import math
from functools import lru_cache

from PySide6.QtCore import QRectF, Qt, QTimer
from PySide6.QtGui import QColor, QFont, QImage, QPainter, QPen, QPixmap
from PySide6.QtWidgets import QWidget

from config import ACTION_MS, ACTIONS, ASSETS, PET_NAME, STATS, TICK_MS

W, H, PET = 400, 660, 300
INK = "#4a2b3f"
ICONS = {"fullness": "🍩", "happiness": "💖", "energy": "⚡", "toilet": "🚽",
         "Donut": "🍩", "Orange": "🍊", "Draw": "🎨", "Gift": "🎁",
         "Toilet": "🚽", "Sleep": "🌙"}
# name, wall, floor, items
ROOMS = [("Kitchen", "#ffb3ba", "#c97b84", ["Donut", "Orange"]),
         ("Playroom", "#ffdf8e", "#d9a441", ["Draw", "Gift"]),
         ("Bathroom", "#aee2f5", "#6fb3cf", ["Toilet"]),
         ("Bedroom", "#c9b8f0", "#8f7bc4", ["Sleep"]),
         ("Wardrobe", "#bfe8c6", "#7fbf8c", [])]


@lru_cache(maxsize=None)
def cutout(name):
    """Load a picture and clear the white around the drawing."""
    img = QImage(str(ASSETS / name))
    if img.isNull():
        return QPixmap()
    img = img.scaled(PET, PET, Qt.KeepAspectRatio, Qt.SmoothTransformation)
    img = img.convertToFormat(QImage.Format_ARGB32)
    w, h = img.width(), img.height()
    todo = [(x, 0) for x in range(w)]
    todo += [(x, y) for x in (0, w - 1) for y in range(h)]
    while todo:
        x, y = todo.pop()
        if 0 <= x < w and 0 <= y < h:
            c = img.pixelColor(x, y)
            if c.alpha() and min(c.red(), c.green(), c.blue()) > 230:
                img.setPixel(x, y, 0)
                todo += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    return QPixmap.fromImage(img)


class GameWindow(QWidget):
    def __init__(self, pet):
        super().__init__()
        self.pet = pet
        self.setWindowTitle(PET_NAME)
        self.setFixedSize(W, H)
        self.room, self.item, self.phase = 0, 0, 0.0
        self.picture, self.spots = QPixmap(), []
        self.action_timer = QTimer(self, singleShot=True)
        self.action_timer.timeout.connect(self.refresh)
        for ms, job in ((30, self.animate), (TICK_MS, self.tick)):
            timer = QTimer(self)
            timer.timeout.connect(job)
            timer.start(ms)
        self.refresh()

    def items(self):
        if ROOMS[self.room][0] == "Wardrobe":
            return ["normal.jpg"] + sorted(p.name for p in ASSETS.glob("outfit_*"))
        return ROOMS[self.room][3]

    def move_room(self, step):
        self.room = (self.room + step) % len(ROOMS)
        self.item = 0

    def move_item(self, step):
        self.item = (self.item + step) % len(self.items())

    def use(self):
        name = self.items()[self.item]
        if name == "Sleep":
            self.pet.asleep = not self.pet.asleep
            self.action_timer.stop()
            self.refresh()
        elif not self.pet.asleep:
            if name in ACTIONS:
                self.pet.do(name)
                name = ACTIONS[name][1]
            else:
                self.pet.outfit = name
            self.action_timer.start(ACTION_MS)
            self.picture = cutout(name)

    def tick(self):
        self.pet.tick()
        self.refresh()

    def refresh(self):
        if not self.action_timer.isActive():
            self.picture = cutout(self.pet.picture)

    def animate(self):
        self.phase += 0.08
        self.update()

    def mousePressEvent(self, event):
        for rect, action in self.spots:
            if rect.contains(event.position()):
                action()
                self.update()
                break

    def box(self, p, rect, color="#ffffff", radius=14):
        p.setPen(QPen(QColor(INK), 3))
        p.setBrush(QColor(color))
        p.drawRoundedRect(rect, radius, radius)

    def text(self, p, rect, words, size=14, color=INK):
        p.setFont(QFont("Comic Sans MS", size, QFont.Bold))
        p.setPen(QColor(color))
        p.drawText(rect, Qt.AlignCenter, words)

    def arrow(self, p, x, y, symbol, action):
        rect = QRectF(x, y, 50, 46)
        self.box(p, rect)
        self.text(p, rect, symbol, 18)
        self.spots.append((rect, action))

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        self.spots = []
        name, wall, floor, _ = ROOMS[self.room]
        p.fillRect(self.rect(), QColor(wall))
        p.fillRect(0, H - 130, W, 130, QColor(floor))

        # pet
        bob = 5 * math.sin(self.phase)
        p.drawPixmap((W - self.picture.width()) // 2,
                     int(H - 100 - self.picture.height() + bob), self.picture)
        if self.pet.asleep:
            p.fillRect(self.rect(), QColor(30, 25, 80, 130))

        # stat meters: the circle fills up with the stat
        for i, stat in enumerate(STATS):
            value = getattr(self.pet, stat)
            circle = QRectF(22 + i * 96, 12, 68, 68)
            self.box(p, circle, "#ffffff", 34)
            p.save()
            p.setClipRect(QRectF(circle.x(), circle.bottom() - 68 * value / 100, 68, 68))
            self.box(p, circle, "#ff8b8b" if value < 35 else "#8fe3b0", 34)
            p.restore()
            self.text(p, circle, ICONS[stat], 22)
            self.text(p, QRectF(circle.x(), 82, 68, 20), f"{value:.0f}%", 10)

        # room switcher
        self.text(p, QRectF(0, 112, W, 46), name, 22)
        self.arrow(p, 20, 112, "◀", lambda: self.move_room(-1))
        self.arrow(p, W - 70, 112, "▶", lambda: self.move_room(1))

        # item picker
        item = self.items()[self.item]
        title = item.rsplit(".", 1)[0].replace("outfit_", "").title()
        if item == "Sleep" and self.pet.asleep:
            title = "Wake"
        big = QRectF(W / 2 - 45, H - 120, 90, 80)
        self.box(p, big, radius=24)
        self.text(p, big, ICONS.get(item, "👗"), 34)
        self.text(p, QRectF(0, H - 36, W, 30), title, 14, "#ffffff")
        self.spots.append((big, self.use))
        if len(self.items()) > 1:
            self.arrow(p, 70, H - 103, "◀", lambda: self.move_item(-1))
            self.arrow(p, W - 120, H - 103, "▶", lambda: self.move_item(1))

    def closeEvent(self, event):
        self.pet.save()
        super().closeEvent(event)