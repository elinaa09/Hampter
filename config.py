#Game settings. Tweak these to change how the game feels

from pathlib import Path

ROOT = Path(__file__).parent
ASSETS = ROOT / "assets"
ART = ROOT / "art"  #  drawings are saved here
SAVE_FILE = ROOT / "save.json"

PET_NAME = "Hampter"
TICK_MS = 2000
PET_SIZE = 220
ACTION_MS = 3000  # how long an action picture stays

STATS = {"fullness": "Hunger",
         "happiness": "Happy",
         "energy": "Energy", 
         "toilet": "Toilet",
         "clean": "Clean"}

# Change per tick
AWAKE = {"fullness": -0.35, "happiness": -0.25, "energy": -0.2, "toilet": -0.25,"clean": -0.15 }
ASLEEP = {"fullness": -0.15, "happiness": 0.1, "energy": 3.0, "toilet": -0.05,  "toilet": -0.05}

def food(picture):
    return ({"fullness": 30, "toilet": -10, "clean": -2}, picture)

ACTIONS = {
    "Donut":  food ("donoughteat.jpg"),
    "Orange": food ("orangeeat.png"),
    "Lolipop":food ("lolipop.png"),
    "Pizza": food ("pizza.jpg"),
    "Melon": food ("Melon.jpg"),
    "Taki": food ("taki.png"),
    "Burger": food ("burger.jpg"),
    "Draw": ({"happiness": 20, "energy": -10}, "draw.jpg"),
    "Gift": ({"happiness": 15}, "gift.jpg"),
    "Toilet": ({"toilet": 100}, "toilet.jpg"),
    "Bath":  ({"clean": 100}, "bath.png"),
    "Warm": food ("warm.jpg"),
    "Wizard": food ("wizard.jpg"),
    "Minnion": food ("minnion.jpg"),

}