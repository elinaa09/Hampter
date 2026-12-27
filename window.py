"""The game window."""
import math

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QPainter, QPixmap
from PySide6.QtWidgets import (QGridLayout, QHBoxLayout, QLabel, QProgressBar,
                               QPushButton, QStackedWidget, QVBoxLayout, QWidget)

from config import (ACTION_MS, ACTIONS, ASSETS, PET_NAME, PET_SIZE, STATS,
                    TICK_MS)


def load(name, size, mode=Qt.KeepAspectRatio):
    picture = QPixmap(str(ASSETS / name))
    if picture.isNull():
        return picture
    return picture.scaled(size, size, mode, Qt.SmoothTransformation)


def button(text, action):
    b = QPushButton(text)
    b.clicked.connect(lambda: action())
    return b


class Scene(QWidget):
    def __init__(self):
        super().__init__()
        self.setFixedSize(500, 360)
        self.background = load("bg.jpg", 500, Qt.KeepAspectRatioByExpanding)
        self.pet = QPixmap()
        self.phase = 0.0
        timer = QTimer(self)
        timer.timeout.connect(self.bob)
        timer.start(30)

    def show_pet(self, name):
        self.pet = load(name, PET_SIZE)
        self.update()

    def bob(self):
        self.phase += 0.08
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        bg = self.background
        painter.drawPixmap((self.width() - bg.width()) // 2,
                           (self.height() - bg.height()) // 2, bg)
        y = self.height() - self.pet.height() - 20 + int(5 * math.sin(self.phase))
        painter.drawPixmap((self.width() - self.pet.width()) // 2, y, self.pet)


class GameWindow(QWidget):
    def __init__(self, pet):
        super().__init__()
        self.pet = pet
        self.setWindowTitle(PET_NAME)
        layout = QVBoxLayout(self)

        stats = QGridLayout()
        self.bars = {}
        for col, (stat, title) in enumerate(STATS.items()):
            self.bars[stat] = QProgressBar()
            stats.addWidget(QLabel(title), 0, col)
            stats.addWidget(self.bars[stat], 1, col)
        layout.addLayout(stats)

        tabs = QHBoxLayout()
        self.pages = QStackedWidget()
        for index, name in enumerate(("Room", "Wardrobe")):
            tabs.addWidget(button(name, lambda i=index: self.pages.setCurrentIndex(i)))
        layout.addLayout(tabs)

        self.scene = Scene()
        layout.addWidget(self.scene)

        room = QWidget()
        row = QHBoxLayout(room)
        self.action_buttons = []
        for name in ACTIONS:
            b = button(name, lambda n=name: self.act(n))
            self.action_buttons.append(b)
            row.addWidget(b)
        self.sleep_button = button("Sleep", self.toggle_sleep)
        row.addWidget(self.sleep_button)
        self.pages.addWidget(room)

        wardrobe = QWidget()
        row = QHBoxLayout(wardrobe)
        outfits = ["normal.jpg"] + sorted(p.name for p in ASSETS.glob("outfit_*"))
        for file in outfits:
            title = file.rsplit(".", 1)[0].replace("outfit_", "").title()
            row.addWidget(button(title, lambda f=file: self.wear(f)))
        self.pages.addWidget(wardrobe)
        layout.addWidget(self.pages)

        self.action_timer = QTimer(self, singleShot=True)
        self.action_timer.timeout.connect(self.refresh)
        timer = QTimer(self)
        timer.timeout.connect(self.tick)
        timer.start(TICK_MS)
        self.refresh()

    def act(self, name):
        self.pet.do(name)
        self.flash(ACTIONS[name][1])

    def wear(self, file):
        self.pet.outfit = file
        if not self.pet.asleep:
            self.flash(file)

    def flash(self, picture):
        self.action_timer.start(ACTION_MS)
        self.refresh()
        self.scene.show_pet(picture)

    def toggle_sleep(self):
        self.pet.asleep = not self.pet.asleep
        self.action_timer.stop()
        self.refresh()

    def tick(self):
        self.pet.tick()
        self.refresh()

    def refresh(self):
        for stat, bar in self.bars.items():
            bar.setValue(round(getattr(self.pet, stat)))
        for b in self.action_buttons:
            b.setEnabled(not self.pet.asleep)
        self.sleep_button.setText("Wake" if self.pet.asleep else "Sleep")
        if not self.action_timer.isActive():
            self.scene.show_pet(self.pet.picture)

    def closeEvent(self, event):
        self.pet.save()
        super().closeEvent(event)