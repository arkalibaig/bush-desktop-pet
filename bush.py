import sys
import random
from PyQt6.QtWidgets import QApplication, QWidget
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QPainter, QPixmap, QTransform


class Pet(QWidget):
    def paintEvent(self, event):
        painter = QPainter(self)
        if self.mood == "sleeping":
            sprite = QPixmap("sleep.png")
        else:
            sprite = QPixmap("bush.png")
        if self.direction == -1:    # heading left, so mirror him
            sprite = sprite.transformed(QTransform().scale(-1, 1))
        painter.drawPixmap(0, 0, 96, 96, sprite)

    def step(self):
        if self.mood == "sleeping":    # new: no walking in your sleep
            return

        self.move(self.x() + self.direction, self.y())

        screen_width = self.screen().availableGeometry().width()
        if self.x() + self.width() >= screen_width:
            self.direction = -1
        if self.x() <= 0:
            self.direction = 1

        self.update()    # redraw

    def change_mood(self):    # new
        self.mood = random.choice(["walking", "walking", "sleeping"])
        self.update()


app = QApplication(sys.argv)
pet = Pet()
pet.direction = 1
pet.mood = "walking"    # new
pet.resize(100, 100)
pet.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
pet.setWindowFlags(Qt.WindowType.FramelessWindowHint)
pet.show()

timer = QTimer()
timer.timeout.connect(pet.step)
timer.start(20)

mood_timer = QTimer()    # new
mood_timer.timeout.connect(pet.change_mood)
mood_timer.start(5000)

app.exec()
