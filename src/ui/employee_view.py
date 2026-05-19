"""
Экран сотрудника: Таблица назначений и кнопка обновления.
"""
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QLabel, QPushButton, 
                             QTableView, QMessageBox, QHBoxLayout, QHeaderView)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QStandardItemModel, QStandardItem, QFont
from src.ui.time_dialog import TimeInputDialog
from src.repositories.assignment_repo import AssignmentRepository
import logging

class EmployeeView(QWidget):
    def __init__(self, employee_id: int):
        super().__init__()
        self.employee_id = employee_id
        self.repo = AssignmentRepository()
        self.current_data = []
        self.init_ui()
        self.load_data()

    def init_ui(self):
        """Инициализация интерфейса"""
        layout = QVBoxLayout()
        
        # Заголовок
        header = QLabel("→ Мои назначения")
        header.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        layout.addWidget(header)
        
        # Таблица
        self.table = QTableView()
        self.table.setEditTriggers(QTableView.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QTableView.SelectionBehavior.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionMode(QTableView.SelectionMode.SingleSelection)
        layout.addWidget(self.table)
        
        # Кнопки
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        self.btn_refresh = QPushButton("↻ Обновить")
        self.btn_refresh.clicked.connect(self.load_data)
        self.btn_refresh.setStyleSheet("""
            QPushButton {
                padding: 8px 15px;
                background-color: #2196F3;
                color: white;
                border: none;
                border-radius: 3px;
            }
            QPushButton:hover {
                background-color: #0b7dda;
            }
        """)
        btn_layout.addWidget(self.btn_refresh)
        
        self.btn_update = QPushButton("→ Внести часы")
        self.btn_update.clicked.connect(self.open_update_dialog)
        self.btn_update.setStyleSheet("""
            QPushButton {
                padding: 8px 15px;
                background-color: #4CAF50;
                color: white;
                border: none;
                border-radius: 3px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        btn_layout.addWidget(self.btn_update)
        
        layout.addLayout(btn_layout)
        self.setLayout(layout)

    def load_data(self):
        """Загрузка данных из БД в таблицу"""
        try:
            logging.info(f"Загрузка данных для сотрудника {self.employee_id}")
            self.current_data = self.repo.get_by_employee(self.employee_id)
            
            logging.info(f"Получено {len(self.current_data)} записей")
            
            model = QStandardItemModel()
            model.setHorizontalHeaderLabels([
                "ID", "Проект", "Задача", "План (ч)", "Факт (ч)", "Статус", "Прогресс"
            ])
            
            for row_data in self.current_data:
                items = [
                    QStandardItem(str(row_data['id'])),
                    QStandardItem(str(row_data['project'])),
                    QStandardItem(str(row_data['task'])),
                    QStandardItem(str(row_data['plan'])),
                    QStandardItem(str(row_data['fact'])),
                    QStandardItem(str(row_data['status'])),
                    QStandardItem(str(row_data['note']))
                ]
                model.appendRow(items)
            
            self.table.setModel(model)
            
            # Автоподбор ширины колонок
            self.table.resizeColumnsToContents()
            
            # Установить минимальную ширину для некоторых колонок
            self.table.setColumnWidth(0, 50)   # ID
            self.table.setColumnWidth(1, 200)  # Проект
            self.table.setColumnWidth(2, 250)  # Задача
            
            if len(self.current_data) == 0:
                QMessageBox.information(
                    self, 
                    "Информация",
                    f"Для сотрудника ID={self.employee_id} нет назначений.\n\n"
                    f"Попробуйте войти под другим ID (2-7)."
                )
            
        except Exception as e:
            logging.error(f"Ошибка загрузки данных сотрудника: {e}", exc_info=True)
            QMessageBox.critical(
                self, 
                "Ошибка", 
                f"Не удалось загрузить данные из БД.\n\n"
                f"Детали: {str(e)}\n\n"
                f"Проверьте:\n"
                f"1. Запущен ли PostgreSQL?\n"
                f"2. Существует ли таблица Assignment?\n"
                f"3. Есть ли данные для employee_id={self.employee_id}"
            )

    def open_update_dialog(self):
        """Открытие диалога обновления для выбранной строки"""
        selection = self.table.selectionModel().selectedRows()
        if not selection:
            QMessageBox.warning(self, "Внимание", "Выберите задачу для обновления!")
            return
        
        row_index = selection[0].row()
        model = self.table.model()
        
        # Получаем данные из выбранной строки
        assignment_id = int(model.item(row_index, 0).text())
        current_plan = float(model.item(row_index, 3).text())
        current_fact = float(model.item(row_index, 4).text())
        current_status = model.item(row_index, 5).text()
        current_note = model.item(row_index, 6).text()
        
        # Открываем диалог
        dialog = TimeInputDialog(
            self, 
            current_hours=current_fact, 
            current_status=current_status, 
            current_note=current_note
        )
        
        if dialog.exec():
            result = dialog.get_data()
            try:
                # Обновляем в БД
                self.repo.update_assignment(
                    assignment_id, 
                    result['hours'], 
                    result['note'], 
                    result['status']
                )
                QMessageBox.information(self, "Успех", "Часы успешно обновлены!")
                self.load_data()  # Перезагружаем таблицу
            except Exception as e:
                QMessageBox.critical(self, "Ошибка БД", f"Не удалось сохранить данные:\n{str(e)}")