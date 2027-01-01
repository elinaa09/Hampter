#The game window

import math
import time
from functools import lru_cache

from PySide6.QtCore import QPointF, QRectF, Qt, QTimer
from PySide6.QtGui import QColor, QFont, QImage, QPainter, QPen, QPixmap
from PySide6.QtWidgets import QInputDialog, QWidget

from config import ACTION_MS, ACTIONS, ART, ASSETS, PET_NAME, STATS, TICK_MS
from paint import PaintDialog
from ball import Ball
from sound import Sound


PET = 250 
INK = "#4a2b3f"
ICONS = {"fullness": "🍩", "happiness": "💖", "energy": "⚡", "toilet": "🚽",
         "clean": "🫧", "Donut": "🍩", "Orange": "🍊", "Burger": "🍔",
         "Pizza": "🍕", "Lolipop": "🍭", "Melon": "🍉", "Taki": "🌶️",
         "Draw": "🎨", "Gift": "🎁", "Wall": "🖌️", "Frame": "🖼️",
         "My Picture": "📝", "Toilet": "🚽", "Bath": "🛁", "Sleep": "🌙" }

# name, wall, floor, items
ROOMS = [("Kitchen", "#ffb3ba", "#c97b84",
          ["Donut", "Orange", "Burger", "Pizza", "Lolipop", "Melon", "Taki"]),
         ("Playroom", "#ffdf8e", "#d9a441",
          ["Draw", "Gift", "Wall", "Frame", "My Picture"]),
         ("Bathroom", "#aee2f5", "#6fb3cf", ["Bath", "Toilet"]),
         ("Bedroom", "#c9b8f0", "#8f7bc4", ["Sleep"]),
         ("Wardrobe", "#bfe8c6", "#7fbf8c", ["warm", "wizard","minnion"])]

STAINS = [(.45, .55), (.62, .75), (.35, .8), (.55, .3), (.68, .5), (.4, .4)]


@lru_cache(maxsize=None)
def cutout(name):
    #Keep everything between the left and right outline, row by row
    img = QImage(str(ASSETS / name))
    if img.isNull():
        print("Could not load", name)
        return cutout("normal.jpg") if name != "normal.jpg" else QPixmap()
    img = img.scaled(PET, PET, Qt.KeepAspectRatio, Qt.SmoothTransformation)
    img = img.convertToFormat(QImage.Format_ARGB32)
    original = img.copy()

    left, right = img.width(), -1
    for y in range(img.height()):
        xs = [x for x in range(img.width())
              if img.pixelColor(x, y).alpha()
              and min(img.pixelColor(x, y).getRgb()[:3]) < 180]
        if xs:
            # the body only gets wider going down, so gaps don't matter
            left, right = min(left, xs[0]), max(right, xs[-1])
        for x in range(img.width()):
            if not left <= x <= right:
                img.setPixel(x, y, 0)

     # a very faint drawing would vanish, so show it uncut
    return QPixmap.fromImage(original if right < 0 else img)


class GameWindow(QWidget):
    def __init__(self, pet):
        super().__init__()
        ART.mkdir(exist_ok=True)   #so drawings can be saved
        self.pet = pet
        self.setWindowTitle(PET_NAME)
        self.setMinimumSize(420, 600)
        self.resize(600, 650)
        
        self.room, self.item, self.phase = 0, 0, 0.0
        self.picture, self.spots = QPixmap(), []
        self.dx, self.dy = 0, 0            # how far he has been dragged
        self.pet_rect, self.grab, self.moved = QRectF(), None, False
        self.click_number = 0
        self.ball = Ball()                #ball
        self.click_sound = Sound("whenclicked.mp3")
        self.eat_sound = Sound("eating.mp3")
        self.picture_sounds = {"bath.png": Sound("bath.mp3"),
                               "toilet.jpg": Sound("toilet.mp3")}
        self.sleep_sound = Sound("sleep.mp3", loop=True)
        self.action_timer = QTimer(self, singleShot=True)
        self.action_timer.timeout.connect(self.refresh)
        self.action_timer.timeout.connect(                      #stop the loop
            lambda: [s.stop() for s in self.picture_sounds.values()])
        for ms, job in ((30, self.animate), (TICK_MS, self.tick)):
            timer = QTimer(self)
            timer.timeout.connect(job)
            timer.start(ms)
        self.refresh()

    def items(self):
        if ROOMS[self.room][0] == "Wardrobe":
            outfits = sorted(p.name for p in ASSETS.iterdir()
                             if p.stem.lower() in ("warm", "wizard", "minnion"))
            return ["normal.jpg"] + outfits
        return ROOMS[self.room][3]

    def move_room(self, step):
        self.click_sound.play()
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
        elif self.pet.asleep:
            return
        elif name == "Wall":
            self.draw_wall()

        elif name == "Frame":
            self.draw_frame()

        elif name == "My Picture":
            self.draw_own()

        elif name in ACTIONS:
            if name in ROOMS[0][3]:  # kitchen food
                self.eat_sound.play()
            self.pet.do(name)
            self.show_for_a_moment(ACTIONS[name][1])
        else:
            self.pet.outfit = name
            self.action_timer.start(ACTION_MS)
            self.picture = cutout(name)

    def show_for_a_moment(self, file):
        for sound in self.picture_sounds.values():
            sound.stop()
        self.action_timer.start(ACTION_MS)
        self.picture = cutout(file)
        if file in self.picture_sounds:
            self.picture_sounds[file].play()

    def poke(self):
        files = sorted(p.name for p in ASSETS.glob("click*"))
        if files and not self.pet.asleep:
            self.show_for_a_moment(files[self.click_number % len(files)])
            self.click_number += 1


    def draw_wall(self):
        base = QPixmap(self.width(), self.height() - 130)
        base.fill(QColor(ROOMS[self.room][1]))
        ink = QPixmap(base.size())
        ink.fill(Qt.transparent)
        p = QPainter(ink)
        p.drawPixmap(0, 0, QPixmap(str(ART / "wall.png")))
        p.end()
        dialog = PaintDialog(self, base, ink)
        if dialog.exec():
            dialog.canvas.ink.save(str(ART / "wall.png"))
            self.pet.do("Draw")
    def load_paper(self, name):
        return QPixmap(str(ASSETS / name)).scaled(
            400, 500, Qt.KeepAspectRatio, Qt.SmoothTransformation)

    def draw_frame(self):
        frame, ok = QInputDialog.getItem(
            self, "Frame", "Which frame?", ["frame.jpg", "frame2.jpg"], 0, False)
        if not ok:
             return
        dialog = PaintDialog(self, self.load_paper(frame))
        if not dialog.exec():
            return

        file = f"frame_{int(time.time())}.png"
        dialog.result_picture().save(str(ART / file))
        self.pet.do("Draw")
        rooms = [r[0] for r in ROOMS]
        room, ok = QInputDialog.getItem(
            self, "Hang it", "Which room?", rooms, 0, False)
        if ok:
            self.pet.hung[room] = file

    def draw_own(self):
        saved = QPixmap(str(ART / "my_picture.png"))
        base = self.load_paper("empty.jpg") if saved.isNull() else saved
        dialog = PaintDialog(self, base)
        if dialog.exec():
            dialog.result_picture().save(str(ART / "my_picture.png"))
            self.pet.do("Draw")

    def tick(self):
        self.pet.tick()
        self.refresh()

    def refresh(self):
        if not self.action_timer.isActive():
            for sound in self.picture_sounds.values():
                sound.stop()
            self.picture = cutout(self.pet.picture)
        if not self.pet.asleep:
            self.sleep_sound.stop()
        elif not self.sleep_sound.playing():
            self.sleep_sound.play()

    def animate(self):
        self.phase += 0.08
        self.ball.step(self.width(), self.height())    #ball
        self.update()

    def mousePressEvent(self, event):
        pos = event.position()
        for rect, action in self.spots:
               if rect.contains(pos):  
                action()
                self.update()
                return
        if ROOMS[self.room][0] == "Playroom" and self.ball.press(pos):  #ball in room
            return
        if self.pet_rect.contains(pos):
            self.grab = pos - QPointF(self.dx, self.dy)
            self.moved = False

    def mouseMoveEvent(self, event):
        self.ball_reward_cd = 0
        if self.ball.grab is not None:         #ball
            self.ball.drag(event.position())
            return

        if self.grab is None:
            return

        new = event.position() - self.grab
        if abs(new.x() - self.dx) + abs(new.y() - self.dy) > 3:
           self.moved = True
        if self.moved:
            self.dx, self.dy = new.x(), new.y()  

    def mouseReleaseEvent(self, event):
        if self.ball.grab is not None and not self.pet.asleep:
            self.pet._apply({"happiness": 3, "energy": 2})     #ball here insted of pet.py
        self.ball.grab = None
        if self.grab is not None and not self.moved:
            self.poke()
        self.grab = None
            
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

    def dirty_picture(self):
        #The pet with stains painted only on top of its body
        picture = self.picture.copy()
        count = int(max(0, 70 - self.pet.clean) // 10)
        if count and not picture.isNull():
            p = QPainter(picture)
            p.setCompositionMode(QPainter.CompositionMode_SourceAtop)
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(120, 80, 40, 130))
            for fx, fy in STAINS[:count]:
                x, y = int(fx * picture.width()), int(fy * picture.height())
                p.drawEllipse(x - 14, y - 10, 28, 20)
                p.drawEllipse(x + 8, y + 4, 14, 12)
            p.end()
        return picture

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        self.spots = []
        w, h = self.width(), self.height()
        name, wall, floor, _ = ROOMS[self.room]
        p.fillRect(self.rect(), QColor(wall))
        p.fillRect(0, h - 130, w, 130, QColor(floor))
        if name == "Playroom":

            p.drawPixmap(0, 0, QPixmap(str(ART / "wall.png")))
        if name in self.pet.hung:
            art = QPixmap(str(ART / self.pet.hung[name]))
            if not art.isNull():
                p.drawPixmap(14, 170, art.scaled(
                    100, 120, Qt.KeepAspectRatio, Qt.SmoothTransformation))


        # pet, kept inside the room

        floor_y = h - 130
        pet = self.dirty_picture()
        half = pet.width() / 2
        cx = max(half, min(w - half, w / 2 + self.dx))
        bottom = max(165 + pet.height(), min(floor_y, floor_y + 10 + self.dy))  #ligning with floor
        self.dx, self.dy = cx - w / 2, bottom - (floor_y + 10)
        bob = 0 if self.grab is not None else 5 * math.sin(self.phase)
        self.pet_rect = QRectF(cx - half, bottom - pet.height(),
                               pet.width(), pet.height())
        p.drawPixmap(int(cx - half), int(bottom - pet.height() + bob), pet)
        if name == "Playroom":     #ball 
            self.ball.draw(p)
        if self.pet.asleep:
            p.fillRect(self.rect(), QColor(30, 25, 80, 130))


        # stat meters, the circle fills up with the stat
        for i, stat in enumerate(STATS):
            value = getattr(self.pet, stat)
            circle = QRectF(12 + i * 78, 12, 64, 64)
            self.box(p, circle, "#ffffff", 32)
            p.save()
            p.setClipRect(QRectF(circle.x(), circle.bottom() - .64 * value, 64, 64))
            self.box(p, circle, "#ff8b8b" if value < 35 else "#8fe3b0", 32)
            p.restore()
            self.text(p, circle, ICONS[stat], 20)
            self.text(p, QRectF(circle.x(), 78, 64, 20), f"{value:.0f}%", 10)


        # room switcher
        self.text(p, QRectF(0, 112, w, 46), name, 22)
        self.arrow(p, 20, 112, "◀", lambda: self.move_room(-1))
        self.arrow(p, w - 70, 112, "▶", lambda: self.move_room(1))


        # item picker
        item = self.items()[self.item]
        title = item.rsplit(".", 1)[0].replace("outfit_", "").title()
        if item == "Sleep" and self.pet.asleep:
            title = "Wake"
        big = QRectF(w / 2 - 45, h - 120, 90, 80)
        self.box(p, big, radius=24)
        self.text(p, big, ICONS.get(item, "👗"), 34)
        self.text(p, QRectF(0, h - 36, w, 30), title, 14, "#ffffff")
        self.spots.append((big, self.use))
        if len(self.items()) > 1:
            self.arrow(p, w / 2 - 115, h - 103, "◀", lambda: self.move_item(-1))
            self.arrow(p, w / 2 + 65, h - 103, "▶", lambda: self.move_item(1))
    def closeEvent(self, event):
        self.pet.save()
        super().closeEvent(event)