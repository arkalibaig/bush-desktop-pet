import sys
from PyQt6.QtWidgets import QApplication, QWidget
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPainter

class Pet(QWidget):
    def paintEvent(self, event):
        painter = QPainter(self)    # a brush for this window
        painter.fillRect(50, 50, 100, 100, Qt.GlobalColor.white)
    

app = QApplication(sys.argv)
pet = Pet()
pet.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
pet.setWindowFlags(Qt.WindowType.FramelessWindowHint)
pet.show()
app.exec()