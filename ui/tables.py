from PyQt6.QtWidgets import QWidget, QMessageBox, QTableView, QHBoxLayout, QVBoxLayout, QPushButton, QLabel, QComboBox, QDialog, QFormLayout, QLineEdit, QDialogButtonBox
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QPixmap, QPainter, QStandardItemModel, QStandardItem
from model.tables import *
from model.crud import *


class TablesWid(QWidget):
    def __init__(self, con, role):
        super().__init__()
        self.con = con
        self.role = role
        self.current_table = None
        self.current_headers = []
        self.pk_column = None
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        pixmap = QPixmap('static/img/111.jpg')
        self.bg_pixmap = pixmap

        title = QLabel(f'Таблицы')
        title.setFont(QFont('Georgia', 16, QFont.Weight.Bold))
        layout.addWidget(title)

        control_panel = QHBoxLayout()

        self.table_selector = QComboBox()
        self.table_selector.addItems([x for x in tables.keys()])
        self.table_selector.setFixedHeight(35)
        self.table_selector.setMinimumWidth(200)

        btn_show = QPushButton('Показать таблицу')
        btn_show.setFixedHeight(35)
        btn_show.clicked.connect(self.show_table)

        control_panel.addWidget(QLabel('Выберите таблицу:'))
        control_panel.addWidget(self.table_selector)
        control_panel.addStretch()
        control_panel.addWidget(btn_show)

        layout.addLayout(control_panel)

        crud_panel = QHBoxLayout()
        self.btn_add = QPushButton('Добавить')
        self.btn_edit = QPushButton('Изменить')
        self.btn_delete = QPushButton('Удалить')

        for btn in [self.btn_add, self.btn_edit, self.btn_delete]:
            btn.setFixedHeight(35)
            btn.setEnabled(False)
            crud_panel.addWidget(btn)
        crud_panel.addStretch()
        layout.addLayout(crud_panel)

        self.btn_add.clicked.connect(lambda: self.open_crud(is_new=True))
        self.btn_edit.clicked.connect(lambda: self.open_crud(is_new=False))
        self.btn_delete.clicked.connect(self.delete_selected)

        self.table_view = QTableView()
        layout.addWidget(self.table_view)

        self.setLayout(layout)

    def show_table(self):
        selected_value = self.table_selector.currentText()
        try:
            headers, data = get_table(tables[selected_value], self.con)
            if not headers or data is None:
                QMessageBox.warning(self, 'Ошибка', 'Не удалось загрузить таблицу или она пустая')
                return
        except Exception as e:
            QMessageBox.critical(self, 'Не удалось получить данные из таблицы:', str(e))
            return

        self.current_table = tables[selected_value]
        self.current_headers = headers
        self.pk_column = headers[0] if headers else None

        model = QStandardItemModel()
        model.setHorizontalHeaderLabels(headers)

        for row in data:
            items = []
            for item in row:
                items.append(QStandardItem(str(item)))
            model.appendRow(items)

        self.table_view.setModel(model)
        self.table_view.resizeColumnsToContents()

        for btn in [self.btn_add, self.btn_edit, self.btn_delete]:
            btn.setEnabled(True)

    FK_MAP = {
        'shop_id': ('shops', 'name', 'shop_id'),
        'product_id': ('products', 'name', 'product_id'),
    }

    def _load_fk_options(self, fk_table, display_col, pk_col):
        cursor = self.con.cursor()
        cursor.execute(f'SELECT {pk_col}, {display_col} FROM {fk_table} ORDER BY {display_col}')
        return [(str(display), str(pk)) for pk, display in cursor.fetchall()]

    def open_crud(self, is_new=False):
        if is_new:
            row_data = None
            title = "Добавление записи"
        else:
            selected = self.table_view.selectionModel().selectedRows()
            if not selected:
                QMessageBox.warning(self, 'Ошибка:', 'Выберите строку для редактирования!')
                return
            row_idx = selected[0].row()
            row_data = [self.table_view.model().item(row_idx, c).text()
                        for c in range(len(self.current_headers))]
            title = "Редактирование записи"

        dialog = QDialog(self)
        dialog.setWindowTitle(title)
        dialog.setMinimumWidth(350)
        form_layout = QFormLayout(dialog)

        self.input_fields = {}
        self.fk_fields = {}

        tables_with_manual_pk = ['store', 'recipes']
        cols_to_show = (self.current_headers
                        if not is_new or self.current_table in tables_with_manual_pk
                        else self.current_headers[1:])

        for col in cols_to_show:
            current_val = row_data[self.current_headers.index(col)] if row_data else None
            is_readonly_pk = (col == self.pk_column and not is_new)
            col_label = col.replace('_', ' ').title().removesuffix(' Id')
            if col in self.FK_MAP and not is_readonly_pk:
                fk_table, display_col, pk_col = self.FK_MAP[col]
                try:
                    options = self._load_fk_options(fk_table, display_col, pk_col)
                except Exception as e:
                    options = []
                    QMessageBox.warning(self, 'Ошибка',
                                        f'Не удалось загрузить список для {col}:\n{e}')

                combo = QComboBox()
                combo.setObjectName("combo")
                combo.addItem('— не выбрано —', userData=None)
                selected_index = 0
                for i, (display, pk) in enumerate(options, start=1):
                    combo.addItem(display, userData=pk)
                    if current_val is not None and str(pk) == str(current_val):
                        selected_index = i
                combo.setCurrentIndex(selected_index)

                form_layout.addRow(col_label, combo)

                self.fk_fields[col] = (combo, options)
            else:
                line = QLineEdit()
                if current_val is not None:
                    line.setText(current_val)
                if is_readonly_pk:
                    line.setReadOnly(True)

                form_layout.addRow(col_label, line)
                self.input_fields[col] = line

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        form_layout.addRow(buttons)

        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.save_crud_changes(is_new, row_data)

    def save_crud_changes(self, is_new, old_row_data):
        columns, values = [], []

        for col in (self.input_fields.keys() | self.fk_fields.keys()):
            columns.append(col)

            if col in self.fk_fields:
                combo, _ = self.fk_fields[col]
                pk_val = combo.currentData()
                values.append(pk_val)
            else:
                val = self.input_fields[col].text().strip()
                values.append(None if val == "" else val)

        order = [c for c in self.current_headers if c in columns]
        col_idx = {c: i for i, c in enumerate(columns)}
        columns = order
        values = [values[col_idx[c]] for c in order]

        try:
            if is_new:
                data = {'columns': columns, 'values': tuple(values)}
                insert(self.con, self.current_table, data)
            else:
                data = {
                    'set_columns': self.current_headers,
                    'set_values': tuple(values),
                    'where_columns': self.current_headers,
                    'where_values': tuple(str(x) for x in old_row_data),
                }
                update(self.con, self.current_table, data)

            QMessageBox.information(self, 'Операция выполнена успешно!', 'Данные сохранены')
            self.show_table()
        except Exception as e:
            QMessageBox.critical(self, 'Ошибка', f'Не удалось сохранить:\n{str(e)}')


    def delete_selected(self):
        selected = self.table_view.selectionModel().selectedRows()
        if not selected:
            QMessageBox.warning(self, 'Ошибка:', 'Выберите строку для удаления!')
            return

        row_idx = selected[0].row()
        row_values = []
        for c in range(len(self.current_headers)):
            val = self.table_view.model().item(row_idx, c).text()
            row_values.append(val)
        '''pk_val = self.table_view.model().item(row_idx, 0).text()'''

        if QMessageBox.question(self, 'Подтверждение',
                                f'Удалить запись?',
                                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No) == QMessageBox.StandardButton.Yes:
            try:
                data = {
                    'columns': self.current_headers,
                    'values': tuple(row_values)
                }
                '''data = {'pk_column': self.pk_column, 'pk_val': pk_val}'''
                delete(self.con, self.current_table, data)
                QMessageBox.information(self, 'Операция выполнена успешно!', 'Запись была удалена')
                self.show_table()
            except Exception as e:
                QMessageBox.critical(self, 'Ошибка', f'Не удалось удалить:\n{str(e)}')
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
