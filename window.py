"""The game window."""

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
 QGridLayout, QHBoxLayout, QLabel, QProgressBar,
    QPushButton, QVBoxLayout, QWidget,
)   

from config import ACTIONS, ASSETS, IMAGE_SIZE, PET_NAME, PLACEHOLDERS, TICK_MS
from pet import Pet

STATS = ("fullness", "happiness", "energy", "cleanliness")

class GameWindow(QWidget):
    def __init__(self, pet: Pet):
        super().__init__()
        self.pet = pet
        self.setWindowTitle(PET_NAME)
        self.setMinimumWidth(360)

        layout = QVBoxLayout(self)  
        self.image = QLabel(alignment=Qt.AlignCenter)
        self.image.setFixedHeight(IMAGE_SIZE)
        self.status = QLabel(alignment=Qt.AlignCenter)
        layout.addWidget(self.image)
        layout.addWidgett(self.status)

        grid = QGridLayout()
        self.bars = {}
        for row, stat in enumerate(STATS):
             bar = QProgressBar()
             self.bars[stat] = bar
             grid.addWidget(QLabel(stat.title()), row, 0)
             grid.addWidget(bar, row, 1)
        layout.addLayout(grid)

        




