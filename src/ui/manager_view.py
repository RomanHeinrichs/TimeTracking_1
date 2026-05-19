"""
Экран руководителя: Аналитика, управление и экспорт отчётов.
Версия 3
"""
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QLabel, QPushButton, 
                             QTableView, QHBoxLayout, QTabWidget, QMessageBox, 
                             QFileDialog, QHeaderView)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QStandardItemModel, QStandardItem, QFont
import pandas as pd
import logging
from src.db import DatabaseConnection

class ManagerView(QWidget):
    def __init__(self):
        super().__init__()
        self.db = DatabaseConnection()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        
        # Заголовок
        header = QLabel("→ Панель руководителя")
        header.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        layout.addWidget(header)
        
        # Вкладки
        self.tabs = QTabWidget()
        
        # Вкладка 1: Аналитика
        self.analytics_tab = QWidget()
        self.analytics_layout = QVBoxLayout()
        
        # Таблица 1: Загруженность отделов
        label1 = QLabel("📊 1. Загруженность отделов (План / Факт)")
        label1.setStyleSheet("font-weight: bold; font-size: 14px; margin-top: 10px;")
        self.analytics_layout.addWidget(label1)
        
        self.table_dept = QTableView()
        self.table_dept.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.analytics_layout.addWidget(self.table_dept)
        
        # Таблица 2: Отклонение план/факт по проектам
        label2 = QLabel("⚖️ 2. Отклонение план/факт по проектам")
        label2.setStyleSheet("font-weight: bold; font-size: 14px; margin-top: 20px;")
        self.analytics_layout.addWidget(label2)
        
        self.table_project = QTableView()
        self.table_project.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.analytics_layout.addWidget(self.table_project)

        #Таблица 3: Занятость сотрудников
        label3 = QLabel("👥 3. Занятость сотрудников (План / Факт)")
        label3.setStyleSheet("font-weight: bold; font-size: 14px; margin-top: 20px;")
        self.analytics_layout.addWidget(label3)
        
        self.table_employee = QTableView()
        self.table_employee.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.analytics_layout.addWidget(self.table_employee)
        
        # Кнопки управления
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        self.btn_refresh = QPushButton("↻ Обновить данные")
        self.btn_refresh.clicked.connect(self.load_analytics)
        self.btn_refresh.setStyleSheet("""
            QPushButton { padding: 8px 15px; background-color: #2196F3; color: white; border: none; border-radius: 3px; }
            QPushButton:hover { background-color: #0b7dda; }
        """)
        btn_layout.addWidget(self.btn_refresh)
        
        self.btn_export = QPushButton("📥 Экспорт в Excel")
        self.btn_export.clicked.connect(self.export_to_excel)
        self.btn_export.setStyleSheet("""
            QPushButton { padding: 8px 15px; background-color: #4CAF50; color: white; border: none; border-radius: 3px; }
            QPushButton:hover { background-color: #45a049; }
        """)
        btn_layout.addWidget(self.btn_export)
        
        self.analytics_layout.addLayout(btn_layout)
        self.analytics_layout.addStretch()
        self.analytics_tab.setLayout(self.analytics_layout)
        self.tabs.addTab(self.analytics_tab, "📈 Аналитика")
        
        # Вкладка 2: Управление (Заглушка) 
        self.mgmt_tab = QWidget()
        mgmt_layout = QVBoxLayout()
        mgmt_label = QLabel("Управление сотрудниками и проектами\n(Реализация в следующем релизе)")
        mgmt_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        mgmt_layout.addWidget(mgmt_label)
        self.mgmt_tab.setLayout(mgmt_layout)
        self.tabs.addTab(self.mgmt_tab, "⚙️ Управление")
        
        layout.addWidget(self.tabs)
        self.setLayout(layout)
        
        # Автозагрузка данных
        self.load_analytics()

    def load_analytics(self):
        """Загрузка аналитических запросов в таблицы"""
        try:
            cursor = self.db.get_cursor()
            
            #ЗАПРОС 1: Загрузка отделов
            query_dept = """
                SELECT d.department_name, 
                       COALESCE(SUM(a.hours_planned), 0) as plan, 
                       COALESCE(SUM(a.hours_actual), 0) as fact
                FROM Department d
                LEFT JOIN Employee e ON d.department_id = e.department_id
                LEFT JOIN Assignment a ON e.employee_id = a.employee_id
                GROUP BY d.department_id, d.department_name
                ORDER BY plan DESC
            """
            cursor.execute(query_dept)
            rows_dept = cursor.fetchall()
            
            model_dept = QStandardItemModel()
            model_dept.setHorizontalHeaderLabels(["Отдел", "План (ч)", "Факт (ч)"])
            for row in rows_dept:
                model_dept.appendRow([QStandardItem(str(r)) for r in row])
            self.table_dept.setModel(model_dept)

            #ЗАПРОС 2: Отклонение по проектам
            query_proj = """
                SELECT p.project_name, 
                       SUM(a.hours_planned) as plan, 
                       SUM(a.hours_actual) as fact,
                       (SUM(a.hours_actual) - SUM(a.hours_planned)) as deviation
                FROM Assignment a
                JOIN Task t ON a.task_id = t.task_id
                JOIN Project p ON t.project_id = p.project_id
                WHERE a.assignment_status != 'cancelled'
                GROUP BY p.project_name
                ORDER BY deviation DESC
            """
            cursor.execute(query_proj)
            rows_proj = cursor.fetchall()
            
            model_proj = QStandardItemModel()
            model_proj.setHorizontalHeaderLabels(["Проект", "План (ч)", "Факт (ч)", "Отклонение"])
            for row in rows_proj:
                
                items = [QStandardItem(str(r)) for r in row]
                model_proj.appendRow(items)
            self.table_project.setModel(model_proj)

            # ЗАПРОС 3: Занятость сотрудников 
            query_emp = """
                SELECT 
                    e.last_name || ' ' || e.first_name || ' ' || COALESCE(e.middle_name, '') as full_name,
                    e.position,
                    d.department_name,
                    COALESCE(SUM(a.hours_planned), 0) as plan,
                    COALESCE(SUM(a.hours_actual), 0) as fact,
                    (COALESCE(SUM(a.hours_actual), 0) - COALESCE(SUM(a.hours_planned), 0)) as deviation
                FROM Employee e
                LEFT JOIN Department d ON e.department_id = d.department_id
                LEFT JOIN Assignment a ON e.employee_id = a.employee_id
                GROUP BY e.employee_id, e.last_name, e.first_name, e.middle_name, e.position, d.department_name
                ORDER BY e.last_name
            """
            cursor.execute(query_emp)
            rows_emp = cursor.fetchall()
            
            model_emp = QStandardItemModel()
            model_emp.setHorizontalHeaderLabels(["Сотрудник", "Должность", "Отдел", "План (ч)", "Факт (ч)", "Отклонение"])
            
            for row in rows_emp:
                
                items = [QStandardItem(str(r)) for r in row]
                model_emp.appendRow(items)
            
            self.table_employee.setModel(model_emp)
            
        except Exception as e:
            logging.error(f"Ошибка аналитики: {e}")
            QMessageBox.critical(self, "Ошибка", f"Не удалось загрузить аналитику:\n{e}")
        finally:
            cursor.close()

    def export_to_excel(self):
        """Экспорт данных из всех трех таблиц в Excel-файл"""
        file_path, _ = QFileDialog.getSaveFileName(self, "Сохранить отчёт", "analytics_report.xlsx", "Excel Files (*.xlsx)")
        if not file_path:
            return
            
        try:
            with pd.ExcelWriter(file_path, engine='openpyxl') as writer:
                # Лист 1: Отделы
                dept_data = []
                for row in range(self.table_dept.model().rowCount()):
                    dept_data.append([self.table_dept.model().item(row, col).text() for col in range(3)])
                df_dept = pd.DataFrame(dept_data, columns=["Отдел", "План (ч)", "Факт (ч)"])
                df_dept.to_excel(writer, sheet_name="Загрузка отделов", index=False)
                
                # Лист 2: Проекты
                proj_data = []
                for row in range(self.table_project.model().rowCount()):
                    proj_data.append([self.table_project.model().item(row, col).text() for col in range(4)])
                df_proj = pd.DataFrame(proj_data, columns=["Проект", "План (ч)", "Факт (ч)", "Отклонение"])
                df_proj.to_excel(writer, sheet_name="Отклонения по проектам", index=False)

                # Лист 3: Сотрудники
                emp_data = []
                for row in range(self.table_employee.model().rowCount()):
                    emp_data.append([self.table_employee.model().item(row, col).text() for col in range(6)])
                df_emp = pd.DataFrame(emp_data, columns=["Сотрудник", "Должность", "Отдел", "План (ч)", "Факт (ч)", "Отклонение"])
                df_emp.to_excel(writer, sheet_name="Занятость сотрудников", index=False)
                
            QMessageBox.information(self, "Успех", f"Отчёт успешно сохранён:\n{file_path}")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка экспорта", f"Не удалось создать Excel-файл:\n{e}")