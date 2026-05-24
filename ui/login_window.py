from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QLineEdit, QPushButton, QMessageBox
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap, QPainter, QFont
import psycopg2


class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Авторизация")
        self.setFixedSize(400, 300)

        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(15)

        title = QLabel("Кондитерская фабрика")
        title.setFont(QFont("Georgia", 16, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        pixmap = QPixmap('static/img/2.png')
        self.bg_pixmap = pixmap

        subtitle = QLabel("Вход в систему")
        subtitle.setFont(QFont("Georgia", 12))
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.login_input = QLineEdit()
        self.login_input.setPlaceholderText("Введите логин")
        self.login_input.setFixedHeight(38)

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Введите пароль")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setFixedHeight(38)

        self.login_btn = QPushButton("Войти")
        self.login_btn.setFixedHeight(40)
        self.login_btn.clicked.connect(self.check_login)

        self.password_input.returnPressed.connect(self.check_login)

        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addSpacing(10)
        layout.setSpacing(6)
        layout.addWidget(QLabel("Логин:"))
        layout.addWidget(self.login_input)
        layout.addSpacing(3)
        layout.addWidget(QLabel("Пароль:"))
        layout.addWidget(self.password_input)
        layout.addSpacing(12)
        layout.addWidget(self.login_btn)

        self.setLayout(layout)

    def paintEvent(self, event):
        painter = QPainter(self)
        if not self.bg_pixmap.isNull():
            scaled = self.bg_pixmap.scaled(
                self.size(),
                Qt.AspectRatioMode.IgnoreAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            painter.drawPixmap(0, 0, scaled)
        super().paintEvent(event)

    def open_main_window(self, con, role):
        from ui.main_window import MainWindow
        self.main_window = MainWindow(con, role)
        self.main_window.show()
        self.close()

    def check_login(self):
        login = self.login_input.text().strip()
        password = self.password_input.text().strip()

        if not login:
            QMessageBox.warning(self, 'Ошибка', 'Логин не был введен! Введите логин')
            return
        if not password:
            QMessageBox.warning(self, 'Ошибка', 'Пароль не был введен! Введите пароль')
            return

        try:
            con = psycopg2.connect(
                dbname="confectionery",
                user=login,
                password=password,
                host="localhost",
                port="5432"
            )
            cursor = con.cursor()

            cursor.execute("""
                            select r.rolname
                            from pg_roles u
                            join pg_auth_members m on u.oid = m.member
                            join pg_roles r on m.roleid = r.oid
                            where u.rolname = current_user
                        """)
            result = cursor.fetchone()
            role = result[0] if result else 'guest'
            self.open_main_window(con, role)


        except psycopg2.OperationalError:
            QMessageBox.critical(self, 'Ошибка', 'Неверный логин или пароль!')
            self.password_input.clear()

