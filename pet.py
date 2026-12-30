#Pet state and rules. No UI code here

import json
from dataclasses import asdict, dataclass, field

from config import ACTIONS, ASLEEP, AWAKE, SAVE_FILE


@dataclass
class Pet:
    fullness: float = 80
    happiness: float = 80
    energy: float = 80
    toilet: float = 80
    clean: float = 80
    asleep: bool = False
    outfit: str = "normal.jpg"
    hung: dict = field(default_factory=dict)  # room - picture


    def _apply(self, changes):
        for stat, amount in changes.items():
            setattr(self, stat, max(0, min(100, getattr(self, stat) + amount)))

    def tick(self):
        self._apply(ASLEEP if self.asleep else AWAKE)
        if self.energy >= 100:
            self.asleep = False

    def do(self, action):
        self._apply(ACTIONS[action][0])

    def play_ball(self):
        self._apply({"happiness": 3, "energy": 2})

    @property
    def picture(self):
        if self.asleep:
            return "sleeping.jpg"
        if self.fullness < 35:
            return "hungry.png"
        if self.energy < 35:
            return "sleepy.jpg"
        if min(self.happiness, self.toilet) < 35:
            return "sad.jpg"
        return self.outfit

    def save(self):
        SAVE_FILE.write_text(json.dumps(asdict(self)))

    @classmethod
    def load(cls):
        try:
            return cls(**json.loads(SAVE_FILE.read_text()))
        except (OSError, ValueError, TypeError):
            return cls()