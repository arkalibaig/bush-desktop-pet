import random
import signal
import sys
import time
from pathlib import Path

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QColor, QCursor, QFont, QPainter, QPixmap, QTransform
from PyQt6.QtWidgets import QApplication, QWidget

FOLDER = Path(__file__).parent / "sprites"
SIZE = 96
TOP = 34
TEST = "--test" in sys.argv

# seconds
VISIT = (80, 90) if TEST else (5 * 60, 10 * 60)    # how long he hangs out
AWAY = (10, 12) if TEST else (4 * 60, 8 * 60)      # how long he is gone
MOUSE_EVERY = 20 * 60

# activity: (frames, ticks per frame, pixels per tick, shortest, longest seconds)
ACTIONS = {
    "walk":    (["walk0", "walk1", "walk2", "walk3"], 6, 2, 3, 9),
    "run":     (["walk0", "walk1", "walk2", "walk3"], 2, 6, 3, 3),
    "sit":     (["sit0"] * 7 + ["blink"] + ["sit0"] * 4 + ["sit1"] * 3, 8, 0, 5, 14),
    "groom":   (["groom0", "groom1"], 8, 0, 5, 10),
    "sleep":   (["sleep0", "sleep1"], 28, 0, 30, 70),
    "stretch": (["stretch0", "stretch1", "stretch1", "stretch1"], 24, 0, 3, 3),
    "crouch":  (["crouch0", "crouch1"], 5, 0, 1.5, 1.5),
    "butt":    (["butt0", "butt1"], 14, 0, 3, 4),
    "nose":    (["nose0", "nose1"], 11, 0, 3, 4),
    "roll":    (["roll0", "roll1"], 12, 0, 4, 6),
    "play":    (["play0", "play1"], 10, 0, 6, 10),
    "meow":    (["sit0"], 10, 0, 2, 2),
}
# how often he picks each one. RARE ones happen once per visit at most
WEIGHTS = {"walk": 5, "sit": 5, "groom": 3, "sleep": 2,
           "stretch": 0.5, "roll": 1, "play": 1, "nose": 0.4, "butt": 0.3, "meow": 0.6}
RARE = {"stretch", "roll", "play", "nose", "butt", "meow"}


def load(name):
    return QPixmap(str(FOLDER / f"{name}.png"))


def flipped(sprite, direction):
    return sprite if direction == 1 else sprite.transformed(QTransform().scale(-1, 1))


class Window(QWidget):
    def __init__(self, width, height):
        super().__init__()
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint
                            | Qt.WindowType.WindowStaysOnTopHint
                            | Qt.WindowType.Tool)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.resize(width, height)
        self.sprite = None
        self.direction = 1

    def paintEvent(self, event):      # used by the mouse and the hole
        if self.sprite:
            QPainter(self).drawPixmap(self.rect(), flipped(self.sprite, self.direction))


class Pet(Window):
    def __init__(self):
        super().__init__(SIZE, SIZE + TOP)
        names = {n for action in ACTIONS.values() for n in action[0]}
        self.images = {n: load(n) for n in names}
        self.area = QApplication.primaryScreen().availableGeometry()
        self.left = self.area.x()
        self.right = self.area.x() + self.area.width() - SIZE
        self.floor = self.area.y() + self.area.height() - SIZE - TOP
        self.mouse = Window(48, 48)
        self.mouse_images = [load("mouse0"), load("mouse1")]
        self.hole = Window(SIZE, SIZE)
        self.hole.sprite = load("hole")
        self.held = False
        self.chase = None
        self.next_mouse = float("inf")
        self.text, self.text_until = "", 0
        self.first_visit = True
        self.hunt, self.next_hunt = 0, 0
        self.come_out()

    def say(self, text):
        self.text, self.text_until = text, time.monotonic() + 3

    def do(self, name, seconds=None):
        self.action = name
        self.ticks = 0
        shortest, longest = ACTIONS[name][3:]
        self.ticks_left = int((seconds or random.uniform(shortest, longest)) * 33)
        if name == "walk":
            self.direction = random.choice([-1, 1])
        if name == "meow":
            self.say("meow")

    def next_action(self):
        if self.queue:
            name, seconds = self.queue.pop(0)
            if name == "mouse":
                self.start_chase()
            else:
                self.do(name, seconds)
            return
        pool = [n for n in WEIGHTS if n != self.action and n not in self.used]
        name = random.choices(pool, [WEIGHTS[n] for n in pool])[0]
        if name in RARE:
            self.used.add(name)
        self.do(name)

    # ----- hole: he is only drawn on the outside of its middle -----
    def open_hole(self, side):
        self.side = side                  # 1 = hole on the left, -1 = on the right
        x = self.left + 110 if side == 1 else self.right - 110
        self.middle = x + SIZE // 2
        self.hole.move(x, self.floor + TOP)
        self.hole.show()
        self.raise_()

    def come_out(self):
        self.open_hole(random.choice([1, -1]))
        self.portal = "out"
        self.wait = 40                    # hole sits empty for a moment
        self.direction = self.side
        self.do("walk")
        self.direction = self.side
        self.move(self.middle - SIZE if self.side == 1 else self.middle, self.floor)
        self.show()
        self.raise_()

    def arrived(self):
        self.portal = None
        self.hole.hide()
        self.used = set()
        self.visit_ends = time.monotonic() + random.uniform(*VISIT)
        if self.first_visit:
            self.first_visit = False
            self.queue = [("stretch", None), ("walk", 3), ("butt", None), ("walk", 10),
                          ("mouse", None), ("sleep", 25), ("stretch", None),
                          ("play", None), ("nose", None)]
            self.used = {"butt", "play", "nose", "stretch"}
        else:
            self.queue = [("stretch", None)]
        self.next_action()

    def portal_step(self):
        if self.portal == "go":           # walk up to the hole
            goal = self.middle if self.side == 1 else self.middle - SIZE
            gap = goal - self.x()
            if abs(gap) <= 2:
                self.portal = "in"
                self.direction = -self.side
            else:
                self.direction = 1 if gap > 0 else -1
                self.move(self.x() + 2 * self.direction, self.floor)
        elif self.portal == "in":         # head goes in first
            self.move(self.x() + self.direction, self.floor)
            if (self.x() + SIZE // 2 - self.middle) * self.direction >= SIZE // 2:
                self.portal = "gone"
                self.back_at = time.monotonic() + random.uniform(*AWAY)
                self.hole.hide()
                self.hide()
        elif self.portal == "gone":
            if time.monotonic() > self.back_at:
                self.come_out()
        elif self.portal == "out":        # head comes out first
            if self.wait:
                self.wait -= 1
                return
            self.move(self.x() + self.direction, self.floor)
            if (self.x() + SIZE // 2 - self.middle) * self.direction >= SIZE // 2:
                self.arrived()

    # ----- mouse -----
    def start_chase(self):
        first = self.next_mouse == float("inf")
        self.next_mouse = time.monotonic() + MOUSE_EVERY
        self.chase = "escape" if first else random.choice(["escape", "catch", "trick"])
        self.direction = 1 if self.x() < (self.left + self.right) / 2 else -1
        self.mouse.direction = self.direction
        self.mouse_x = self.x() + 24 + self.direction * 230
        self.chase_ticks, self.jump, self.tricked = 0, 0, False
        self.mouse.sprite = self.mouse_images[0]
        self.mouse.move(int(self.mouse_x), self.floor + TOP + 48)
        self.mouse.show()
        self.do("crouch")                 # wiggle first, then pounce

    def end_chase(self, then):
        self.chase = None
        self.mouse.hide()
        self.do(then)

    def chase_step(self):
        self.chase_ticks += 1
        if self.chase_ticks < 50:
            return
        if self.action != "run":
            self.do("run")
        gap = self.mouse_x + 24 - (self.x() + SIZE / 2)
        speed = {"escape": 9, "catch": 4, "trick": 4}[self.chase]
        if self.chase == "trick" and not self.tricked and abs(gap) < 110:
            self.tricked, self.jump = True, 36
            self.mouse.direction *= -1
        if self.tricked:
            speed = 9
        self.mouse_x += speed * self.mouse.direction
        height = 0
        if self.jump:
            self.jump -= 1
            height = int(130 * (1 - ((self.jump - 18) / 18) ** 2))
        self.direction = 1 if gap > 0 else -1
        if abs(gap) > 30:
            self.move(int(max(self.left, min(self.x() + 6 * self.direction, self.right))), self.floor)
        end = self.area.x() + self.area.width() - 48
        at_edge = not self.left < self.mouse_x < end
        if self.chase == "catch" and self.chase_ticks > 80 and abs(gap) < 55:
            self.end_chase("groom")
        elif at_edge and self.chase == "catch":
            self.mouse_x = max(self.left, min(self.mouse_x, end))
        elif (at_edge and not self.jump) or self.chase_ticks > 300:
            self.end_chase("sit")
        self.mouse.sprite = self.mouse_images[self.chase_ticks // 3 % 2]
        self.mouse.move(int(self.mouse_x), self.floor + TOP + 48 - height)
        self.mouse.update()

    # ----- hunting the cursor -----
    def sees_cursor(self):
        spot = QCursor.pos()
        return (self.action in ("sit", "walk", "groom")
                and time.monotonic() > self.next_hunt
                and abs(spot.x() - self.x() - SIZE // 2) < 160
                and spot.y() > self.floor - 60)

    def hunt_step(self):
        self.hunt += 1
        gap = QCursor.pos().x() - (self.x() + SIZE // 2)
        if self.hunt == 1:
            self.do("crouch")
        if self.hunt < 40:                # watch and wiggle
            self.direction = 1 if gap > 0 else -1
        elif self.hunt == 40:             # lock on
            self.do("run")
            self.leap = max(-10, min(gap / 20, 10))
        elif self.hunt <= 60:             # in the air
            t = (self.hunt - 40) / 20
            x = max(self.left, min(self.x() + round(self.leap), self.right))
            self.move(x, self.floor - int(280 * t * (1 - t)))
        else:
            self.hunt = 0
            self.next_hunt = time.monotonic() + random.uniform(8, 20)
            self.do("sit")

    # ----- main loop -----
    def step(self):
        self.ticks += 1
        now = time.monotonic()
        if self.held:
            spot = QCursor.pos()
            self.move(spot.x() - SIZE // 2, spot.y() - TOP - SIZE // 2)
        elif self.portal:
            self.portal_step()
        elif self.hunt or self.sees_cursor():
            self.hunt_step()
        elif self.y() < self.floor - 2:
            self.move(self.x(), min(self.y() + 12, self.floor))
        elif self.chase:
            self.chase_step()
        else:
            x = self.x() + ACTIONS[self.action][2] * self.direction
            if x <= self.left:
                self.direction = 1
            if x >= self.right:
                self.direction = -1
            self.move(max(self.left, min(x, self.right)), self.floor)
            self.ticks_left -= 1
            if self.ticks_left <= 0:
                if now > self.visit_ends and not self.queue:
                    self.open_hole(1 if self.x() < (self.left + self.right) / 2 else -1)
                    self.portal = "go"
                    self.do("walk")
                    self.say("bye")
                elif now > self.next_mouse:
                    self.start_chase()
                else:
                    self.next_action()
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        frames, speed = ACTIONS[self.action][:2]
        sprite = self.images[frames[self.ticks // speed % len(frames)]]
        p.save()
        if self.portal in ("in", "out"):  # hide whatever is inside the hole
            cut = self.middle - self.x()
            if self.side == 1:
                p.setClipRect(cut, 0, 4 * SIZE, self.height())
            else:
                p.setClipRect(cut - 4 * SIZE, 0, 4 * SIZE, self.height())
        p.drawPixmap(0, TOP, SIZE, SIZE, flipped(sprite, self.direction))
        p.restore()
        if time.monotonic() < self.text_until:
            p.setFont(QFont("Monospace", 11, QFont.Weight.Bold))
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor("white"))
            p.drawRect(20, 6, 56, 22)
            p.setPen(QColor("black"))
            p.drawText(20, 6, 56, 22, Qt.AlignmentFlag.AlignCenter, self.text)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.RightButton:
            QApplication.quit()
        elif not self.portal:
            if self.chase:
                self.end_chase("sit")
            self.held = True
            self.hunt = 0
            self.do("sit")

    def mouseReleaseEvent(self, event):
        self.held = False
        self.next_hunt = time.monotonic() + 5


signal.signal(signal.SIGINT, signal.SIG_DFL)
app = QApplication(sys.argv)
pet = Pet()
timer = QTimer()
timer.timeout.connect(pet.step)
timer.start(30)
app.exec()
