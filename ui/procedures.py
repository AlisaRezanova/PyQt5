from datetime import datetime
from PyQt6.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QPushButton, QLabel, QComboBox, QLineEdit, QMessageBox, QTableView, QDateEdit
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QFont, QPixmap, QPainter, QStandardItemModel, QStandardItem
from model.procedures import *


class ProcWid(QWidget):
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

        title = QLabel('Выполнение хранимых процедур')
        title.setFont(QFont('Georgia', 16, QFont.Weight.Bold))
        layout.addWidget(title)

        control_panel = QHBoxLayout()
        control_panel.setSpacing(3)

        self.proc_selector = QComboBox()
        self.proc_selector.addItems([
            'Общая стоимость ингредиентов на складе',
            'Общая сумма заказанной продукции конкретным магазином по категориям',
            'Средняя сумма продаж за день',
            'Информация о поставке с максимальной суммой за последний год',
            'Количество наименований выпускаемой продукции',
            'Найти ингредиенты ТОП-3 с наименьшим остатком на складе',
            'Наиболее популярный товар в конкретном магазине',
            'Продукт с наибольшим количеством различных ингредиентов в рецепте',
            'Владельцев, управляющих более чем двумя магазинами',
            'Магазины, где выручка превышает себестоимость продукции'
        ])
        self.proc_selector.setFixedHeight(35)

        self.shop_label = QLabel('Магазин:')
        self.shop_label.hide()

        self.date_start_label = QLabel('Начало:')
        self.date_start_label.hide()

        self.date_end_label = QLabel('Конец:')
        self.date_end_label.hide()

        self.shop_combo = QComboBox()
        self.shop_combo.setFixedHeight(35)
        self.shop_combo.setMinimumWidth(220)
        self.shop_combo.addItem('— не выбрано —', userData=None)
        self.shop_combo.hide()
        self._load_shop_options()

        self.date_start_input = QDateEdit()
        self.date_start_input.setCalendarPopup(True)
        self.date_start_input.setDisplayFormat("yyyy-MM-dd")
        self.date_start_input.setDate(QDate.currentDate())
        self.date_start_input.setFixedWidth(220)
        self.date_start_input.setFixedHeight(35)
        self.date_start_input.hide()

        self.date_end_input = QDateEdit()
        self.date_end_input.setCalendarPopup(True)
        self.date_end_input.setDisplayFormat("yyyy-MM-dd")
        self.date_end_input.setDate(QDate.currentDate())
        self.date_end_input.setFixedWidth(220)
        self.date_end_input.setFixedHeight(35)
        self.date_end_input.hide()

        btn_show = QPushButton('Выполнить')
        btn_show.setFixedHeight(35)
        btn_show.clicked.connect(self.show_proc)

        control_panel.addWidget(QLabel('Процедура:'))
        control_panel.addWidget(self.proc_selector)
        control_panel.addSpacing(5)
        control_panel.addWidget(self.shop_label)
        control_panel.addWidget(self.shop_combo)
        control_panel.addWidget(self.date_start_label)
        control_panel.addWidget(self.date_start_input)
        control_panel.addWidget(self.date_end_label)
        control_panel.addWidget(self.date_end_input)
        control_panel.addStretch()
        control_panel.addWidget(btn_show)

        layout.addLayout(control_panel)
        self.proc_selector.currentIndexChanged.connect(self.on_proc_changed)
        self.table_view = QTableView()
        layout.addWidget(self.table_view)
        self.setLayout(layout)

    def _load_shop_options(self):
        try:
            cursor = self.con.cursor()
            cursor.execute('SELECT shop_id, name FROM shops ORDER BY name')
            for pk, display in cursor.fetchall():
                self.shop_combo.addItem(display, userData=str(pk))
        except Exception as e:
            QMessageBox.warning(self, 'Ошибка', f'Не удалось загрузить список магазинов:\n{e}')


    def on_proc_changed(self, index):
        self.shop_combo.setCurrentIndex(0)

        if index == 1 or index == 6:
            self.shop_label.show()
            self.shop_combo.show()
            self.date_start_label.hide()
            self.date_start_input.hide()
            self.date_start_input.clear()
            self.date_end_label.hide()
            self.date_end_input.hide()
            self.date_end_input.clear()
        elif index == 2:
            self.shop_label.show()
            self.shop_combo.show()
            self.date_start_label.show()
            self.date_start_input.show()
            self.date_end_label.show()
            self.date_end_input.show()
        else:
            self.shop_label.hide()
            self.shop_combo.hide()
            self.date_start_label.hide()
            self.date_start_input.hide()
            self.date_start_input.clear()
            self.date_end_label.hide()
            self.date_end_input.hide()
            self.date_end_input.clear()

    def show_proc(self):
        index = self.proc_selector.currentIndex()
        shop_id = None
        date_start = None
        date_end =  None

        if index in (1, 2, 6):
            shop_id = self.shop_combo.currentData()
            if shop_id is None:
                QMessageBox.warning(self, 'Ошибка', 'Выберите магазин!')
                return
            shop_id = int(shop_id)

        if index == 2:
            date_start_str = self.date_start_input.text().strip()
            date_end_str = self.date_end_input.text().strip()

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

        try:
            if index == 0:
                headers, data = pro1(self.con)
            elif index == 1:
                headers, data = pro2(self.con, shop_id)
            elif index == 2:
                headers, data = pro3(self.con, shop_id, date_start, date_end)
            elif index == 3:
                headers, data = pro4(self.con)
            elif index == 4:
                headers, data = pro5(self.con)
            elif index == 5:
                headers, data = pro6(self.con)
            elif index == 6:
                headers, data = pro7(self.con, shop_id)
            elif index == 7:
                headers, data = pro8(self.con)
            elif index == 8:
                headers, data = pro9(self.con)
            elif index == 9:
                headers, data = pro10(self.con)

            if not headers or data is None:
                QMessageBox.warning(self, 'Ошибка', 'Не удалось загрузить таблицу или она пустая')
                return

            model = QStandardItemModel()
            model.setHorizontalHeaderLabels(headers)

            for row in data:
                items = []
                for item in row:
                    items.append(QStandardItem(str(item)))
                model.appendRow(items)

            self.table_view.setModel(model)
            self.table_view.resizeColumnsToContents()
        except Exception as e:
            QMessageBox.critical(self, 'Ошибка БД', f'Не удалось выполнить процедуру:\n{str(e)}')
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