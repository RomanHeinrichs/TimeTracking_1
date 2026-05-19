"""
Главное окно приложения. Ролевое разделение интерфейса с выбором сотрудника.
ИС учёта рабочего времени - Кайрос Инжиниринг
"""
from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QLabel, QPushButton, QStackedWidget, QGroupBox,
                             QMenuBar, QMenu, QMessageBox, QComboBox)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
import logging

logging.basicConfig(level=logging.INFO, format='%(levelname)-8s %(message)s')


class LoginWindow(QWidget):
    """Окно входа с выбором роли и сотрудника"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.main_window = parent
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Заголовок
        title = QLabel("ИС Учёта рабочего времени")
        title.setFont(QFont("Arial", 24, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        subtitle = QLabel("Компания «Кайрос Инжиниринг»")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet("color: #666; margin-bottom: 50px; font-size: 16px;")
        
        # Выбор роли
        role_label = QLabel("Выберите роль:")
        role_label.setStyleSheet("font-size: 14px; font-weight: bold;")
        layout.addWidget(role_label)
        
        self.combo_role = QComboBox()
        self.combo_role.addItems(["Сотрудник", "Руководитель"])
        self.combo_role.currentIndexChanged.connect(self.on_role_changed)
        self.combo_role.setStyleSheet("padding: 8px; font-size: 14px;")
        layout.addWidget(self.combo_role)
        
        # Выбор сотрудника (появляется только для роли "Сотрудник")
        self.employee_label = QLabel("Выберите сотрудника:")
        self.employee_label.setStyleSheet("font-size: 14px; font-weight: bold; margin-top: 20px;")
        layout.addWidget(self.employee_label)
        
        self.combo_employee = QComboBox()
        self.load_employees()  # Загружаем список сотрудников из БД
        self.combo_employee.setStyleSheet("padding: 8px; font-size: 14px;")
        layout.addWidget(self.combo_employee)
        
        # Кнопка входа
        btn_login = QPushButton("→ Войти в систему")
        btn_login.clicked.connect(self.login)
        btn_login.setStyleSheet("""
            QPushButton {
                padding: 15px 30px; 
                font-size: 16px;
                background-color: #4CAF50;
                color: white;
                border: none;
                border-radius: 5px;
                margin-top: 30px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        layout.addWidget(btn_login)
        
        layout.addStretch()
        self.setLayout(layout)
        
        # Инициализация видимости
        self.on_role_changed(0)

    def load_employees(self):
        """Загрузка списка сотрудников из БД"""
        try:
            from src.db import DatabaseConnection
            db = DatabaseConnection()
            db.connect()
            cursor = db.get_cursor()
            
            # Загружаем сотрудников с их должностями
            cursor.execute("""
                SELECT employee_id, last_name, first_name, middle_name, position 
                FROM Employee 
                ORDER BY last_name, first_name
            """)
            employees = cursor.fetchall()
            
            self.combo_employee.clear()
            for emp in employees:
                emp_id = emp[0]
                full_name = f"{emp[1]} {emp[2][0]}.{emp[3][0] if emp[3] else ''}.".replace('..', '.')
                position = emp[4]
                display_text = f"{full_name} - {position} (ID: {emp_id})"
                self.combo_employee.addItem(display_text, emp_id)
                
            cursor.close()
            db.close()
        except Exception as e:
            logging.error(f"Ошибка загрузки сотрудников: {e}")
            self.combo_employee.addItem("Ошибка загрузки данных", 1)

    def on_role_changed(self, index):
        """Показываем/скрываем выбор сотрудника в зависимости от роли"""
        role = self.combo_role.currentText()
        if role == "Руководитель":
            self.employee_label.hide()
            self.combo_employee.hide()
        else:
            self.employee_label.show()
            self.combo_employee.show()

    def login(self):
        """Обработка входа в систему"""
        role = self.combo_role.currentText()
        
        if role == "Руководитель":
            # Для руководителя всегда ID=1 
            if self.main_window:
                self.main_window.set_role("manager", 1)
        else:
            # Для сотрудника берем выбранный ID из комбобокса
            employee_id = self.combo_employee.currentData()
            if employee_id and self.main_window:
                self.main_window.set_role("employee", employee_id)
            else:
                QMessageBox.warning(self, "Ошибка", "Не удалось определить сотрудника. Попробуйте еще раз.")


class MainWindow(QMainWindow):
    """Главное окно приложения"""
    def __init__(self):
        super().__init__()
        self.current_role = None
        self.current_employee_id = None
        self.employee_widget = None
        self.manager_widget = None
        self.init_ui()
    
    def init_ui(self):
        self.setWindowTitle("ИС Учёта рабочего времени - Кайрос Инжиниринг")
        self.setGeometry(50, 50, 1600, 900)
        self.showMaximized()
        
        # Создаём меню
        self.create_menu_bar()
        
        # Центральный виджет со стеком страниц
        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)
        
        # Страница входа
        self.login_page = LoginWindow(self)
        self.stack.addWidget(self.login_page)
        
        # Страница главного интерфейса
        self.main_page = QWidget()
        main_layout = QVBoxLayout()
        
        # Заголовок с информацией о роли
        self.role_label = QLabel()
        self.role_label.setStyleSheet("""
            font-size: 18px; 
            font-weight: bold; 
            padding: 15px; 
            background-color: #4CAF50; 
            color: white;
            border-radius: 5px;
        """)
        main_layout.addWidget(self.role_label)
        
        # Кнопка выхода
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        btn_logout = QPushButton("← Выйти")
        btn_logout.clicked.connect(self.logout)
        btn_logout.setStyleSheet("""
            QPushButton {
                padding: 10px 25px;
                font-size: 14px;
                background-color: #f44336;
                color: white;
                border: none;
                border-radius: 5px;
                margin: 10px;
            }
            QPushButton:hover {
                background-color: #da190b;
            }
        """)
        btn_layout.addWidget(btn_logout)
        main_layout.addLayout(btn_layout)
        
        # Место для контента 
        self.content_area = QLabel("Выберите роль для входа")
        self.content_area.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.content_area.setStyleSheet("font-size: 16px; padding: 20px; color: #666;")
        main_layout.addWidget(self.content_area)
        
        self.main_page.setLayout(main_layout)
        self.stack.addWidget(self.main_page)
        
        # Показываем страницу входа
        self.stack.setCurrentWidget(self.login_page)
    
    def create_menu_bar(self):
        """Создание меню приложения"""
        menubar = self.menuBar()
        menubar.setStyleSheet("font-size: 14px; padding: 5px;")
        
        # Меню Файл
        file_menu = menubar.addMenu("Файл")
        
        # Меню Справка
        help_menu = menubar.addMenu("Справка")
        about_action = help_menu.addAction("→ О программе")
        about_action.triggered.connect(self.show_about)
    
    def show_about(self):
        """Показать информацию о программе"""
        QMessageBox.about(
            self,
            "О программе",
            "ИС Учёта рабочего времени\n\n"
            "Компания «Кайрос Инжиниринг»\n\n"
            "Версия 1.0\n"
            "Курсовая работа\n"
            "Студент: Погодин Р.Д., группа РИС-24-4\n"
            "НИУ ВШЭ, Пермский филиал, 2025"
        )
    
    def set_role(self, role: str, employee_id: int):
        """Установка роли и переход к главному интерфейсу"""
        self.current_role = role
        self.current_employee_id = employee_id
        
        role_name = "Руководитель отдела" if role == "manager" else "Сотрудник"
        self.role_label.setText(f"→ {role_name} | ID сотрудника: {employee_id}")
        
        self.stack.setCurrentWidget(self.main_page)
        
        # Загружаем интерфейс
        if role == "employee":
            self.load_employee_view()
        else:
            self.load_manager_view()
    
    def logout(self):
        """Выход из системы - возврат на экран входа"""
        # Очищаем предыдущие виджеты
        if self.employee_widget:
            self.employee_widget.deleteLater()
            self.employee_widget = None
        if self.manager_widget:
            self.manager_widget.deleteLater()
            self.manager_widget = None
        
        self.current_role = None
        self.current_employee_id = None
        
        # Удаляем старый content_area если есть (не забыть удалить)
        layout = self.main_page.layout()
        
        # Удаляем все виджеты кроме role_label и кнопки выхода
        for i in reversed(range(layout.count())):
            widget = layout.itemAt(i).widget()
            if widget and widget != self.role_label:
                # Проверяем, не является ли это кнопкой выхода
                if not isinstance(widget, QPushButton) or widget.text() != "← Выйти":
                    widget.deleteLater()
        
        # Создаем новый content_area
        self.content_area = QLabel("Выберите роль для входа")
        self.content_area.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.content_area.setStyleSheet("font-size: 16px; padding: 20px; color: #666;")
        layout.addWidget(self.content_area)
        
        # Возвращаемся на страницу входа
        self.stack.setCurrentWidget(self.login_page)
    
    def load_employee_view(self):
        """Загрузка интерфейса сотрудника"""
        from src.ui.employee_view import EmployeeView
        
        # Удаляем старый content_area если есть
        layout = self.main_page.layout()
        if hasattr(self, 'content_area') and self.content_area:
            self.content_area.deleteLater()
        
        # Создаём виджет сотрудника
        self.employee_widget = EmployeeView(self.current_employee_id)
        layout.addWidget(self.employee_widget)
    
    def load_manager_view(self):
        """Загрузка интерфейса руководителя"""
        from src.ui.manager_view import ManagerView
        
        # Удаляем старый content_area если есть
        layout = self.main_page.layout()
        if hasattr(self, 'content_area') and self.content_area:
            self.content_area.deleteLater()
        
        # Создаём виджет менеджера
        self.manager_widget = ManagerView()
        layout.addWidget(self.manager_widget)