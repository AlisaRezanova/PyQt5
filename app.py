import sys
from PyQt6.QtWidgets import QApplication
from ui.login_window import LoginWindow
from PyQt6.QtGui import QIcon


app = QApplication(sys.argv)
app.setWindowIcon(QIcon('static/img/3'))
with open("styles.qss", "r") as f:
    app.setStyleSheet(f.read())
login = LoginWindow()
login.show()
app.exec()