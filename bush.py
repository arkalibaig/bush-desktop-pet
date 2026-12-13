import random
import signal
import sys
from pathlib import Path

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QCursor, QPainter, QPixmap, QTransform
from PyQt6.QtWidgets import QApplication, QWidget

FOLDER = Path(__file__).parent / "sprites"
SIZE = 96

# mood: (frames, ticks per frame, speed, shortest, longest, what can come next)
MOODS = {
    "walk":  (["walk0", "walk1", "walk2", "walk3"], 5, 2, 100, 300, ["sit", "sit", "run"]),
    "run":   (["walk0", "walk1", "walk2", "walk3"], 2, 6, 40, 90, ["walk", "sit"]),
    "sit":   (["sit0", "sit1"], 18, 0, 80, 200, ["walk", "walk", "groom", "sleep"]),
    "groom": (["groom0", "groom1"], 7, 0, 80, 150, ["sit", "walk"]),
    "sleep": (["sleep0", "sleep1"], 25, 0, 300, 700, ["sit"]),
}


class Pet(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint
                            | Qt.WindowType.WindowStaysOnTopHint
                            | Qt.WindowType.Tool)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.resize(SIZE, SIZE)
        self.images = {p.stem: QPixmap(str(p)) for p in FOLDER.glob("*.png")}
        self.area = QApplication.primaryScreen().availableGeometry()
        self.floor = self.area.y() + self.area.height() - SIZE
        self.direction = 1
        self.held = False
        self.fall_speed = 0
        self.set_mood("walk")

    def set_mood(self, mood):
        self.mood = mood
        self.ticks = 0
        self.ticks_left = random.randint(*MOODS[mood][3:5])
        if mood in ("walk", "run"):
            self.direction = random.choice([-1, 1])

    def step(self):
        self.ticks += 1
        x, y = self.x(), self.y()
        if self.held:
            spot = QCursor.pos()
            self.move(spot.x() - SIZE // 2, spot.y() - SIZE // 3)
        elif y < self.floor - 2:          # in the air, so fall
            self.fall_speed += 2
            self.move(x, min(y + self.fall_speed, self.floor))
        else:
            self.fall_speed = 0
            x += MOODS[self.mood][2] * self.direction
            if x <= self.area.x():
                self.direction = 1
            if x >= self.area.x() + self.area.width() - SIZE:
                self.direction = -1
            self.move(x, self.floor)      # always glued to the floor
            self.ticks_left -= 1
            if self.ticks_left <= 0:
                self.set_mood(random.choice(MOODS[self.mood][5]))
        self.update()

    def paintEvent(self, event):
        frames, speed = MOODS[self.mood][:2]
        sprite = self.images[frames[self.ticks // speed % len(frames)]]
        if self.direction == -1:
            sprite = sprite.transformed(QTransform().scale(-1, 1))
        QPainter(self).drawPixmap(0, 0, SIZE, SIZE, sprite)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.RightButton:
            QApplication.quit()           # right click to close
        else:
            self.held = True              # pick him up
            self.set_mood("sit")

    def mouseReleaseEvent(self, event):
        self.held = False


signal.signal(signal.SIGINT, signal.SIG_DFL)   # makes Ctrl+C work
app = QApplication(sys.argv)
pet = Pet()
pet.show()
pet.move(pet.area.x(), pet.floor)

timer = QTimer()
timer.timeout.connect(pet.step)
timer.start(30)
app.exec()
