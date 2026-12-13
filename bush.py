import sys
from PyQt6.QtGui import QPainter, QPixmap
from PyQt6.QtWidgets import QApplication, QWidget
from PyQt6.QtCore import Qt, QTimer


class Pet(QWidget):
    def paintEvent(self, event):
        painter = QPainter(self)    # a brush for this window
        sprite = QPixmap("bush.png")
        painter.drawPixmap(0, 0, 96, 96, sprite)
    def step(self):
        self.move(self.x() + self.direction, self.y())
        
        screen_width = self.screen().availableGeometry().width()
        right_side = self.x() + self.width()
        left_side = self.x()
        
        if left_side <= 0:
            self.direction = 1
        if right_side >= screen_width:
            self.direction = -1
    

app = QApplication(sys.argv)
pet = Pet()
pet.direction = 1        # 1 is right, -1 is left
pet.resize(100, 100)
pet.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
pet.setWindowFlags(Qt.WindowType.FramelessWindowHint)
pet.show()
timer = QTimer()
timer.timeout.connect(pet.step)
timer.start(20)
app.exec()
