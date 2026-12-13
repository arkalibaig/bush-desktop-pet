import sys
from PyQt6.QtWidgets import QApplication, QWidget
from PyQt6.QtGui import QPainter
from PyQt6.QtCore import Qt, QTimer


class Pet(QWidget):
    def paintEvent(self, event):
        painter = QPainter(self)    # a brush for this window
        painter.fillRect(50, 50, 50, 50, Qt.GlobalColor.white)
    def step(self):
        self.move(self.x() + 1 , self.y() )
    

app = QApplication(sys.argv)
pet = Pet()
pet.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
pet.setWindowFlags(Qt.WindowType.FramelessWindowHint)
pet.show()
timer = QTimer()
timer.timeout.connect(pet.step)
timer.start(20)
app.exec()