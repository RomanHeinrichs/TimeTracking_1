"""
Диалоговое окно для ввода фактических часов и комментария о прогрессе.
"""
from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                             QPushButton, QComboBox, QTextEdit, 
                             QDoubleSpinBox, QFormLayout, QMessageBox)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
import logging

class TimeInputDialog(QDialog):
    def __init__(self, parent=None, current_hours=0.0, current_status='draft', current_note=''):
        super().__init__(parent)
        self.hours = current_hours
        self.status = current_status
        self.note = current_note
        self.init_ui()

    def init_ui(self):
        """Инициализация интерфейса диалога"""
        self.setWindowTitle("→ Ввод отработанного времени")
        self.resize(450, 350)
        
        layout = QVBoxLayout()
        
        # Заголовок
        title = QLabel("Внесите данные о выполненной работе")
        title.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        layout.addWidget(title)
        
        # Форма ввода
        form = QFormLayout()
        form.setSpacing(10)
        
        # Часы
        self.spin_hours = QDoubleSpinBox()
        self.spin_hours.setRange(0, 100)
        self.spin_hours.setSingleStep(0.5)
        self.spin_hours.setValue(self.hours)
        self.spin_hours.setSuffix(" ч.")
        self.spin_hours.setDecimals(2)
        form.addRow("Факт часов:", self.spin_hours)
        
        # Статус
        self.combo_status = QComboBox()
        self.combo_status.addItems(["draft", "submitted", "approved", "completed"])
        self.combo_status.setCurrentText(self.status)
        form.addRow("Статус:", self.combo_status)
        
        # Комментарий
        form.addRow("Прогресс:", QLabel(""))
        self.text_note = QTextEdit()
        self.text_note.setPlaceholderText("Опишите, что именно было выполнено...\n\nНапример:\n- Разработан модуль авторизации\n- Протестирован API\n- Исправлены ошибки")
        self.text_note.setText(self.note)
        self.text_note.setMaximumHeight(120)
        layout.addWidget(self.text_note)
        
        layout.addLayout(form)
        
        # Кнопки
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        self.btn_save = QPushButton("→ Сохранить")
        self.btn_save.clicked.connect(self.validate_and_accept)
        self.btn_save.setStyleSheet("""
            QPushButton {
                padding: 10px 20px;
                background-color: #4CAF50;
                color: white;
                border: none;
                border-radius: 3px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        
        self.btn_cancel = QPushButton("← Отмена")
        self.btn_cancel.clicked.connect(self.reject)
        self.btn_cancel.setStyleSheet("""
            QPushButton {
                padding: 10px 20px;
                background-color: #f44336;
                color: white;
                border: none;
                border-radius: 3px;
            }
            QPushButton:hover {
                background-color: #da190b;
            }
        """)
        
        btn_layout.addWidget(self.btn_save)
        btn_layout.addWidget(self.btn_cancel)
        layout.addLayout(btn_layout)
        
        self.setLayout(layout)

    def validate_and_accept(self):
        """Проверка данных перед сохранением"""
        hours = self.spin_hours.value()
        note = self.text_note.toPlainText().strip()
        
        if hours < 0:
            QMessageBox.warning(self, "Ошибка", "Количество часов не может быть отрицательным!")
            return
        
        if not note:
            reply = QMessageBox.question(
                self,
                "Подтверждение",
                "Вы не заполнили комментарий о прогрессе.\nПродолжить без комментария?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if reply != QMessageBox.StandardButton.Yes:
                return
        
        self.accept()

    def get_data(self):
        """Возвращает введенные данные: (hours, status, note)"""
        return {
            'hours': self.spin_hours.value(),
            'status': self.combo_status.currentText(),
            'note': self.text_note.toPlainText()
        }