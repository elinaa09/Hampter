#Game settings. Tweak these to change how the game feels

from pathlib import Path

ROOT = Path(__file__).parent
ASSETS = ROOT / "assets"
ART = ROOT / "art"  #  drawings are saved here
SAVE_FILE = ROOT / "save.json"

PET_NAME = "Hampter"
TICK_MS = 200000
PET_SIZE = 220
ACTION_MS = 3000  # how long an action picture stays

STATS = {"fullness": "Hunger", "happiness": "Happy",
         "energy": "Energy", "toilet": "Toilet", "clean": "Clean"}

# Change per tick
AWAKE = {"fullness": -1.0, "happiness": -0.8, "energy": -0.6, "toilet": -0.7,"clean": -0.5 }
ASLEEP = {"fullness": -0.5, "happiness": 0.0, "energy": 3.0, "toilet": -0.2,  "toilet": -0.2}

def food(picture):
    return ({"fullness": 30, "toilet": -10, "clean": -2}, picture)

ACTIONS = {
    "Donut":  food ("donoughteat.jpg"),
    "Orange": food ("orangeeat.png"),
    "lolipop":food ("lolipop.png"),
    "pizza": food ("pizza.jpg"),
    "Melon": food ("Melon.jpg"),
    "taki": food ("taki.png"),
    "burger": food ("burger.jpg"),
    "Draw": ({"happiness": 20, "energy": -10}, "draw.jpg"),
    "Gift": ({"happiness": 15}, "gift.jpg"),
    "Toilet": ({"toilet": 100}, "toilet.jpg"),
    "Bath":  ({"clean": 100}, "bath.png"),
}