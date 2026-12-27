"""Pet state and rules. No UI code here."""
import json
from dataclasses import asdict, dataclass

from config import ACTIONS, ASLEEP, AWAKE, SAVE_FILE

@dataclass
class Pet:
    fullness: float = 80
    happiness: float = 80
    energy: float = 80
    cleanliness: float = 80
    asleep: bool = False

    def _apply(self, changes: dict) -> None:
        for stat, amount in changes.items():
            value = getattr(self, stat) + amount
            setattr(self, stat, max(0, min(100, value)))

    def tick(self) -> None:
        self._apply(ASLEEP if self.asleep else AWAKE)
        if self.asleep and self.energy >= 100:
            self.asleep = False

    def do(self, action: str) -> None:
        if not self.asleep:
            self._apply(ACTIONS[action])

    def toggle_sleep(self) -> None:
        self.asleep = not self.asleep

    @property
    def mood(self) -> str:
         if self.asleep:
            return "sleeping"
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
    def load(cls) -> "Pet":
        try:
            return cls(**json.loads(SAVE_FILE.read_text()))
        except (OSError, ValueError, TypeError):
            return cls()
