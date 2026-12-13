import sys
from PyQt6.QtWidgets import QApplication, QWidget

class Pet(QWidget):
    pass

app = QApplication(sys.argv)
pet = Pet()
pet.show()
app.exec()