#Pet state and rules. No UI code here
import json
from dataclasses import asdict, dataclass

from config import ACTIONS, ASLEEP, AWAKE, SAVE_FILE

@dataclass
class Pet:
    fullness: float = 80
    happiness: float = 80
    energy: float = 80
    cleanliness: float = 80
    toilet: float = 80
    asleep: bool = False
    outfitt: str = "normal.jpg"


    def _apply(self, changes):
        for stat, amount in changes.items():
            setattr(self, stat, max(0, min(100, getattr(self, stat) + amount)))

    def tick(self):
        self._apply(ASLEEP if self.asleep else AWAKE)
        if self.energy >= 100:
            self.asleep = False

    def do(self, action):
            self._apply(ACTIONS[action][0])


    @property
    def mood(self):
         if self.asleep:
            return "sleeping.jpg"
         needs = {
            "hungry": self.fullness,
            "sad": self.happiness,
            "tired": self.energy,
            "dirty": self.cleanliness,
         }
         mood, value = min(needs.items(), key=lambda item: item[1])
         return mood if value < 35 else "happy"

    def save(self) -> None:
        SAVE_FILE.write_text(json.dumps(asdict(self), indent=2))

    @classmethod
    def load(cls):
        try:
            return cls(**json.loads(SAVE_FILE.read_text()))
        except (OSError, ValueError, TypeError):
            return cls()
