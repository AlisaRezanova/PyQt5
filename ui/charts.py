from PyQt6.QtWidgets import QDateEdit, QWidget, QHBoxLayout, QVBoxLayout, QPushButton, QLabel, QStackedWidget, QComboBox, QLineEdit, QMessageBox
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QFont, QPixmap, QPainter
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from model.charts import *
from datetime import datetime


class ChartsWid(QWidget):
    def __init__(self, con, role):
        super().__init__()
        self.con = con
        self.role = role
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(10)

        pixmap = QPixmap('static/img/111.jpg')
        self.bg_pixmap = pixmap if not pixmap.isNull() else None

        title = QLabel("Визуализация данных")
        title.setFont(QFont("Georgia", 16, QFont.Weight.Bold))
        layout.addWidget(title)

        control_panel = QHBoxLayout()
        control_panel.setSpacing(3)

        self.chart_selector = QComboBox()
        self.chart_selector.addItems([
            'Выручка по категориям продукции',
            'Доля магазинов в заказах',
            'Динамика продаж'
        ])
        self.chart_selector.setFixedHeight(35)

        self.shop_label = QLabel('ID магазина:')
        self.shop_label.hide()

        self.date_start_label = QLabel('Начало:')
        self.date_start_label.hide()

        self.date_end_label = QLabel('Конец:')
        self.date_end_label.hide()

        self.shop_input = QLineEdit()
        self.shop_input.setPlaceholderText('Например: 1')
        self.shop_input.setFixedWidth(50)
        self.shop_input.setFixedHeight(35)
        self.shop_input.hide()

        self.date_start_input = QDateEdit()
        self.date_start_input.setCalendarPopup(True)
        self.date_start_input.setDisplayFormat("yyyy-MM-dd")
        self.date_start_input.setDate(QDate.currentDate())
        self.date_start_input.setFixedWidth(130)
        self.date_start_input.setFixedHeight(35)
        self.date_start_input.hide()

        self.date_end_input = QDateEdit()
        self.date_end_input.setCalendarPopup(True)
        self.date_end_input.setDisplayFormat("yyyy-MM-dd")
        self.date_end_input.setDate(QDate.currentDate())
        self.date_end_input.setFixedWidth(130)
        self.date_end_input.setFixedHeight(35)
        self.date_end_input.hide()

        btn_show = QPushButton('Показать график')
        btn_show.setFixedHeight(35)
        btn_show.clicked.connect(self.show_chart)

        control_panel.addWidget(QLabel('График:'))
        control_panel.addWidget(self.chart_selector)
        control_panel.addSpacing(5)
        control_panel.addWidget(self.shop_label)
        control_panel.addWidget(self.shop_input)
        control_panel.addWidget(self.date_start_label)
        control_panel.addWidget(self.date_start_input)
        control_panel.addWidget(self.date_end_label)
        control_panel.addWidget(self.date_end_input)
        control_panel.addStretch()
        control_panel.addWidget(btn_show)

        layout.addLayout(control_panel)

        self.figure = Figure(figsize=(8, 5))
        self.canvas = FigureCanvas(self.figure)
        layout.addWidget(self.canvas)

        self.interpretation = QLabel('Пожалуйста, выбирете вид графика и нажмите показать')
        self.interpretation.setWordWrap(True)
        layout.addWidget(self.interpretation)

        self.chart_selector.currentIndexChanged.connect(self.on_chart_changed)

    def on_chart_changed(self, index):
        if index == 2:
            self.shop_label.show()
            self.shop_input.show()
            self.date_start_label.show()
            self.date_start_input.show()
            self.date_end_label.show()
            self.date_end_input.show()
        else:
            self.shop_label.hide()
            self.shop_input.hide()
            self.shop_input.clear()
            self.date_start_label.hide()
            self.date_start_input.hide()
            self.date_start_input.clear()
            self.date_end_label.hide()
            self.date_end_input.hide()
            self.date_end_input.clear()

    def show_chart(self):
        index = self.chart_selector.currentIndex()
        shop_id = None
        date_start = None
        date_end =  None

        if index == 2:
            shop_id_str = self.shop_input.text().strip()
            date_start_str = self.date_start_input.text().strip()
            date_end_str = self.date_end_input.text().strip()
            if not shop_id_str:
                QMessageBox.warning(self, 'Ошибка', 'Введите ID магазина!')
                return
            if not shop_id_str.isdigit():
                QMessageBox.warning(self, 'Ошибка', 'ID магазина должен быть числом!')
                return

            def parse_date(date_str, field_name):
                if not date_str:
                    QMessageBox.warning(self, 'Ошибка', f'Введите {field_name}!')
                    return None
                try:
                    return datetime.strptime(date_str, '%Y-%m-%d').date()
                except ValueError:
                    QMessageBox.warning(self, 'Ошибка',
                        f'{field_name} должна быть в формате ГГГГ-ММ-ДД\n(например: 2026-04-22)')
                    return None

            date_start = parse_date(date_start_str, 'Дата начала')
            if date_start is None: return
            date_end = parse_date(date_end_str, 'Дата окончания')
            if date_end is None: return

            if date_start > date_end:
                QMessageBox.warning(self, 'Ошибка', 'Дата начала не может быть позже даты окончания!')
                return

            shop_id = int(shop_id_str)

        try:
            if index == 0:
                chart_categories(self.con, self.figure, self.canvas)
            elif index == 1:
                chart_shops_pie(self.con, self.figure, self.canvas)
            elif index == 2:
                chart_sales_dynamics(self.con, self.figure, self.canvas, shop_id, date_start, date_end)
        except Exception as e:
            QMessageBox.critical(self, 'Ошибка. Графика такого не может быть отрисовано:', str(e))
            return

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