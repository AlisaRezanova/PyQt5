from PyQt6.QtWidgets import QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QPushButton, QLabel, QStackedWidget
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QPixmap, QPainter
from ui.tables import TablesWid
from ui.procedures import ProcWid
from ui.charts import ChartsWid

class MainWindow(QMainWindow):
    def __init__(self, con, role):
        super().__init__()
        self.con = con
        self.role = role

        self.setWindowTitle(f'Кондитерская фабрика')
        self.setMinimumSize(1000, 700)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        sidebar = QWidget()
        sidebar.setObjectName('sidebar')
        sidebar.setFixedWidth(200)
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(0, 0, 0, 0)
        sidebar_layout.setSpacing(0)

        logo = QLabel("\nКондитерская\nфабрика")
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo.setFont(QFont('Georgia', 18, QFont.Weight.Bold))
        logo.setFixedHeight(100)



        role_label = QLabel(f"{self.role}")
        role_label.setFont(QFont('Georgia', 12, QFont.Weight.Bold))
        role_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        sidebar_layout.addWidget(logo)
        sidebar_layout.addSpacing(15)
        sidebar_layout.addWidget(role_label)
        sidebar_layout.addSpacing(20)

        self.btn_home = QPushButton("Главная")
        self.btn_tables = QPushButton("Таблицы")
        self.btn_procedures = QPushButton("Процедуры")
        self.btn_charts = QPushButton("Графики")

        for btn in [self.btn_home, self.btn_tables,
                    self.btn_procedures, self.btn_charts]:
            btn.setCheckable(True)
            btn.setFixedHeight(50)
            sidebar_layout.addWidget(btn)

        sidebar_layout.addStretch()

        btn_logout = QPushButton("Выход")
        btn_logout.setFixedHeight(50)
        btn_logout.clicked.connect(self.logout)
        sidebar_layout.addWidget(btn_logout)
        sidebar_layout.addSpacing(10)

        self.stack = QStackedWidget()

        home_page = QLabel()
        pixmap = QPixmap('static/img/1.png')
        self.bg_pixmap = pixmap

        self.stack.addWidget(home_page)
        self.stack.addWidget(TablesWid(self.con, self.role))
        self.stack.addWidget(ProcWid(self.con, self.role))
        self.stack.addWidget(ChartsWid(self.con, self.role))

        self.btn_home.clicked.connect(lambda: self.switch_page(0))
        self.btn_tables.clicked.connect(lambda: self.switch_page(1))
        self.btn_procedures.clicked.connect(lambda: self.switch_page(2))
        self.btn_charts.clicked.connect(lambda: self.switch_page(3))

        self.switch_page(0)

        main_layout.addWidget(sidebar)
        main_layout.addWidget(self.stack)

    def switch_page(self, index):

        self.stack.setCurrentIndex(index)
        for btn in [self.btn_home, self.btn_tables,
                    self.btn_procedures, self.btn_charts]:
            btn.setChecked(False)

        [self.btn_home, self.btn_tables,
         self.btn_procedures, self.btn_charts][index].setChecked(True)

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

    def logout(self):
        from ui.login_window import LoginWindow
        self.login_window = LoginWindow()
        self.login_window.show()
        if self.con:
            self.con.close()
        self.close()

    def closeEvent(self, event):
        if self.con:
            self.con.close()
        event.accept()