[1mdiff --git a/config.py b/config.py[m
[1mindex 5bff2f9..d50943f 100644[m
[1m--- a/config.py[m
[1m+++ b/config.py[m
[36m@@ -8,7 +8,7 @@[m [mART = ROOT / "art"  #  drawings are saved here[m
 SAVE_FILE = ROOT / "save.json"[m
 [m
 PET_NAME = "Hampter"[m
[31m-TICK_MS = 200000[m
[32m+[m[32mTICK_MS = 2000[m
 PET_SIZE = 220[m
 ACTION_MS = 3000  # how long an action picture stays[m
 [m
[36m@@ -28,13 +28,17 @@[m [mdef food(picture):[m
 ACTIONS = {[m
     "Donut":  food ("donoughteat.jpg"),[m
     "Orange": food ("orangeeat.png"),[m
[31m-    "lolipop":food ("lolipop.png"),[m
[31m-    "pizza": food ("pizza.jpg"),[m
[32m+[m[32m    "Lolipop":food ("lolipop.png"),[m
[32m+[m[32m    "Pizza": food ("pizza.jpg"),[m
     "Melon": food ("Melon.jpg"),[m
[31m-    "taki": food ("taki.png"),[m
[31m-    "burger": food ("burger.jpg"),[m
[32m+[m[32m    "Taki": food ("taki.png"),[m
[32m+[m[32m    "Burger": food ("burger.jpg"),[m
     "Draw": ({"happiness": 20, "energy": -10}, "draw.jpg"),[m
     "Gift": ({"happiness": 15}, "gift.jpg"),[m
     "Toilet": ({"toilet": 100}, "toilet.jpg"),[m
     "Bath":  ({"clean": 100}, "bath.png"),[m
[32m+[m[32m    "Warm": food ("warm.jpg"),[m
[32m+[m[32m    "Wizard": food ("wizard.jpg"),[m
[32m+[m[32m    "Minnion": food ("minnion.jpg"),[m
[32m+[m
 }[m
\ No newline at end of file[m
