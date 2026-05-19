-- ============================================================================
-- ИС УЧЁТА РАБОЧЕГО ВРЕМЕНИ И ЗАДАЧ
-- Схема базы данных (PostgreSQL 12+)
-- Нормализация: 3NF
-- Автор: студент 2 курса, 38.03.05 «БИ», НИУ ВШЭ
-- ============================================================================

-- Удаление таблиц (если существуют) в правильном порядке
DROP TABLE IF EXISTS Assignment CASCADE;
DROP TABLE IF EXISTS Task CASCADE;
DROP TABLE IF EXISTS Project CASCADE;
DROP TABLE IF EXISTS Employee CASCADE;
DROP TABLE IF EXISTS Department CASCADE;
DROP TABLE IF EXISTS Client CASCADE;

-- ============================================================================
-- ТАБЛИЦА: Client (Клиенты)
-- ============================================================================
CREATE TABLE Client (
    client_id SERIAL PRIMARY KEY,
    client_name VARCHAR(200) NOT NULL,
    contact_person VARCHAR(200),
    email VARCHAR(255),
    phone VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT uk_client_email UNIQUE (email),
    CONSTRAINT chk_client_email CHECK (email ~* '^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$' OR email IS NULL)
);

COMMENT ON TABLE Client IS 'Справочник клиентов компании';
COMMENT ON COLUMN Client.client_id IS 'Уникальный идентификатор клиента (PK)';
COMMENT ON COLUMN Client.client_name IS 'Наименование клиента (организация или ФИО)';
COMMENT ON COLUMN Client.contact_person IS 'Контактное лицо';
COMMENT ON COLUMN Client.email IS 'Email клиента (уникальный)';
COMMENT ON COLUMN Client.phone IS 'Телефон';

-- ============================================================================
-- ТАБЛИЦА: Department (Отделы)
-- ============================================================================
CREATE TABLE Department (
    department_id SERIAL PRIMARY KEY,
    department_name VARCHAR(100) NOT NULL,
    description TEXT,
    budget DECIMAL(15, 2),
    
    CONSTRAINT uk_department_name UNIQUE (department_name),
    CONSTRAINT chk_department_budget CHECK (budget >= 0 OR budget IS NULL)
);

COMMENT ON TABLE Department IS 'Структурные подразделения организации';
COMMENT ON COLUMN Department.department_id IS 'Уникальный идентификатор отдела (PK)';
COMMENT ON COLUMN Department.department_name IS 'Название отдела (уникальное)';
COMMENT ON COLUMN Department.description IS 'Описание функций отдела';
COMMENT ON COLUMN Department.budget IS 'Бюджет отдела';

-- ============================================================================
-- ТАБЛИЦА: Employee (Сотрудники)
-- ============================================================================
CREATE TABLE Employee (
    employee_id SERIAL PRIMARY KEY,
    last_name VARCHAR(100) NOT NULL,
    first_name VARCHAR(100) NOT NULL,
    middle_name VARCHAR(100),
    position VARCHAR(150) NOT NULL,
    email VARCHAR(255) NOT NULL,
    phone VARCHAR(50),
    hire_date DATE NOT NULL DEFAULT CURRENT_DATE,
    salary DECIMAL(12, 2) NOT NULL,
    department_id INTEGER NOT NULL,
    
    CONSTRAINT uk_employee_email UNIQUE (email),
    CONSTRAINT fk_employee_department FOREIGN KEY (department_id) 
        REFERENCES Department(department_id) ON DELETE RESTRICT,
    CONSTRAINT chk_employee_email CHECK (email ~* '^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$'),
    CONSTRAINT chk_employee_salary CHECK (salary > 0),
    CONSTRAINT chk_employee_hire_date CHECK (hire_date <= CURRENT_DATE)
);

COMMENT ON TABLE Employee IS 'Сотрудники организации';
COMMENT ON COLUMN Employee.employee_id IS 'Уникальный идентификатор сотрудника (PK)';
COMMENT ON COLUMN Employee.last_name IS 'Фамилия';
COMMENT ON COLUMN Employee.first_name IS 'Имя';
COMMENT ON COLUMN Employee.middle_name IS 'Отчество';
COMMENT ON COLUMN Employee.position IS 'Должность';
COMMENT ON COLUMN Employee.email IS 'Корпоративный email (уникальный)';
COMMENT ON COLUMN Employee.phone IS 'Контактный телефон';
COMMENT ON COLUMN Employee.hire_date IS 'Дата приёма на работу';
COMMENT ON COLUMN Employee.salary IS 'Оклад (руб.)';
COMMENT ON COLUMN Employee.department_id IS 'Ссылка на отдел (FK)';

-- ============================================================================
-- ТАБЛИЦА: Project (Проекты)
-- ============================================================================
CREATE TABLE Project (
    project_id SERIAL PRIMARY KEY,
    project_name VARCHAR(200) NOT NULL,
    description TEXT,
    client_id INTEGER,
    start_date DATE NOT NULL,
    end_date DATE,
    budget_planned DECIMAL(15, 2) NOT NULL,
    budget_actual DECIMAL(15, 2) DEFAULT 0,
    status VARCHAR(50) DEFAULT 'planned',
    
    CONSTRAINT fk_project_client FOREIGN KEY (client_id) 
        REFERENCES Client(client_id) ON DELETE SET NULL,
    CONSTRAINT chk_project_dates CHECK (end_date IS NULL OR end_date >= start_date),
    CONSTRAINT chk_project_budget CHECK (budget_planned > 0),
    CONSTRAINT chk_project_status CHECK (status IN ('planned', 'active', 'completed', 'cancelled')),
    CONSTRAINT uk_project_name UNIQUE (project_name)
);

COMMENT ON TABLE Project IS 'Проекты компании';
COMMENT ON COLUMN Project.project_id IS 'Уникальный идентификатор проекта (PK)';
COMMENT ON COLUMN Project.project_name IS 'Название проекта (уникальное)';
COMMENT ON COLUMN Project.description IS 'Описание проекта';
COMMENT ON COLUMN Project.client_id IS 'Клиент проекта (FK)';
COMMENT ON COLUMN Project.start_date IS 'Дата начала';
COMMENT ON COLUMN Project.end_date IS 'Плановая дата завершения';
COMMENT ON COLUMN Project.budget_planned IS 'Плановый бюджет';
COMMENT ON COLUMN Project.budget_actual IS 'Фактический бюджет';
COMMENT ON COLUMN Project.status IS 'Статус: planned/active/completed/cancelled';

-- ============================================================================
-- ТАБЛИЦА: Task (Задачи)
-- ============================================================================
CREATE TABLE Task (
    task_id SERIAL PRIMARY KEY,
    task_name VARCHAR(255) NOT NULL,
    description TEXT,
    project_id INTEGER NOT NULL,
    estimated_hours DECIMAL(8, 2),
    priority INTEGER DEFAULT 3,
    status VARCHAR(50) DEFAULT 'todo',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    deadline DATE,
    
    CONSTRAINT fk_task_project FOREIGN KEY (project_id) 
        REFERENCES Project(project_id) ON DELETE CASCADE,
    CONSTRAINT chk_task_priority CHECK (priority BETWEEN 1 AND 5),
    CONSTRAINT chk_task_status CHECK (status IN ('todo', 'in_progress', 'review', 'done', 'cancelled')),
    CONSTRAINT chk_task_hours CHECK (estimated_hours > 0 OR estimated_hours IS NULL),
    CONSTRAINT chk_task_deadline CHECK (deadline IS NULL OR deadline >= created_at::date)
);

COMMENT ON TABLE Task IS 'Задачи в рамках проектов';
COMMENT ON COLUMN Task.task_id IS 'Уникальный идентификатор задачи (PK)';
COMMENT ON COLUMN Task.task_name IS 'Название задачи';
COMMENT ON COLUMN Task.description IS 'Описание задачи';
COMMENT ON COLUMN Task.project_id IS 'Проект, к которому относится задача (FK)';
COMMENT ON COLUMN Task.estimated_hours IS 'Плановые часы';
COMMENT ON COLUMN Task.priority IS 'Приоритет: 1(высокий)-5(низкий)';
COMMENT ON COLUMN Task.status IS 'Статус: todo/in_progress/review/done/cancelled';
COMMENT ON COLUMN Task.created_at IS 'Дата создания';
COMMENT ON COLUMN Task.deadline IS 'Дедлайн';

-- ============================================================================
-- ТАБЛИЦА: Assignment (Назначения задач) - связь M:M
-- ============================================================================
CREATE TABLE Assignment (
    assignment_id SERIAL PRIMARY KEY,
    task_id INTEGER NOT NULL,
    employee_id INTEGER NOT NULL,
    assigned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    hours_planned DECIMAL(8, 2),
    hours_actual DECIMAL(8, 2) DEFAULT 0,
    work_date DATE DEFAULT CURRENT_DATE,
    notes TEXT,
    
    CONSTRAINT fk_assignment_task FOREIGN KEY (task_id) 
        REFERENCES Task(task_id) ON DELETE CASCADE,
    CONSTRAINT fk_assignment_employee FOREIGN KEY (employee_id) 
        REFERENCES Employee(employee_id) ON DELETE CASCADE,
    CONSTRAINT uk_assignment UNIQUE (task_id, employee_id, work_date),
    CONSTRAINT chk_assignment_hours CHECK (hours_planned > 0 OR hours_planned IS NULL),
    CONSTRAINT chk_assignment_hours_actual CHECK (hours_actual >= 0),
    CONSTRAINT chk_assignment_work_date CHECK (work_date <= CURRENT_DATE)
);

COMMENT ON TABLE Assignment IS 'Назначение сотрудников на задачи (связь M:M)';
COMMENT ON COLUMN Assignment.assignment_id IS 'Уникальный идентификатор назначения (PK)';
COMMENT ON COLUMN Assignment.task_id IS 'Задача (FK)';
COMMENT ON COLUMN Assignment.employee_id IS 'Сотрудник (FK)';
COMMENT ON COLUMN Assignment.assigned_at IS 'Дата назначения';
COMMENT ON COLUMN Assignment.hours_planned IS 'Запланировано часов';
COMMENT ON COLUMN Assignment.hours_actual IS 'Фактически отработано часов';
COMMENT ON COLUMN Assignment.work_date IS 'Дата работы';
COMMENT ON COLUMN Assignment.notes IS 'Комментарии';

-- ============================================================================
-- ИНДЕКСЫ для ускорения запросов
-- ============================================================================

-- Индексы для Employee
CREATE INDEX idx_employee_department ON Employee(department_id);
CREATE INDEX idx_employee_last_name ON Employee(last_name);
CREATE INDEX idx_employee_email ON Employee(email);

-- Индексы для Project
CREATE INDEX idx_project_client ON Project(client_id);
CREATE INDEX idx_project_status ON Project(status);
CREATE INDEX idx_project_dates ON Project(start_date, end_date);

-- Индексы для Task
CREATE INDEX idx_task_project ON Task(project_id);
CREATE INDEX idx_task_status ON Task(status);
CREATE INDEX idx_task_priority ON Task(priority);
CREATE INDEX idx_task_deadline ON Task(deadline);

-- Индексы для Assignment
CREATE INDEX idx_assignment_task ON Assignment(task_id);
CREATE INDEX idx_assignment_employee ON Assignment(employee_id);
CREATE INDEX idx_assignment_work_date ON Assignment(work_date);
CREATE INDEX idx_assignment_employee_date ON Assignment(employee_id, work_date);

-- ============================================================================
-- SEED-ДАННЫЕ (тестовые данные)
-- ============================================================================

-- Клиенты
INSERT INTO Client (client_name, contact_person, email, phone) VALUES
('ООО "ТехноПром"', 'Иванов Пётр Сергеевич', 'ivanov@technoprom.ru', '+7 (495) 123-45-67'),
('АО "Цифровые Решения"', 'Смирнова Анна Владимировна', 'smirnova@digital-sol.ru', '+7 (812) 987-65-43'),
('ИП Козлов М.Д.', 'Козлов Михаил Дмитриевич', 'kozlov.md@mail.ru', '+7 (916) 555-12-34'),
('ООО "ФинансГрупп"', 'Петрова Елена Игоревна', 'petrova@financegroup.ru', '+7 (495) 777-88-99');

-- Отделы
INSERT INTO Department (department_name, description, budget) VALUES
('IT-отдел', 'Разработка и поддержка программного обеспечения', 5000000.00),
('Отдел продаж', 'Продажа продуктов и услуг компании', 2000000.00),
('Бухгалтерия', 'Финансовый учёт и отчётность', 1500000.00),
('Отдел маркетинга', 'Продвижение продуктов компании', 1800000.00);

-- Сотрудники
INSERT INTO Employee (last_name, first_name, middle_name, position, email, phone, hire_date, salary, department_id) VALUES
('Сидоров', 'Алексей', 'Петрович', 'Руководитель IT-отдела', 'sidorov@company.ru', '+7 (916) 111-22-33', '2020-03-15', 150000.00, 1),
('Козлова', 'Мария', 'Андреевна', 'Senior разработчик', 'kozlova@company.ru', '+7 (916) 222-33-44', '2021-06-01', 120000.00, 1),
('Новиков', 'Дмитрий', 'Сергеевич', 'Middle разработчик', 'novikov@company.ru', '+7 (916) 333-44-55', '2022-01-10', 90000.00, 1),
('Волкова', 'Ольга', 'Ивановна', 'Junior разработчик', 'volkova@company.ru', '+7 (916) 444-55-66', '2023-09-01', 60000.00, 1),
('Морозов', 'Игорь', 'Владимирович', 'Менеджер по продажам', 'morozov@company.ru', '+7 (916) 555-66-77', '2021-04-20', 70000.00, 2),
('Лебедева', 'Анна', 'Михайловна', 'Бухгалтер', 'lebedeva@company.ru', '+7 (916) 666-77-88', '2019-11-05', 75000.00, 3),
('Павлов', 'Сергей', 'Александрович', 'Маркетолог', 'pavlov@company.ru', '+7 (916) 777-88-99', '2022-07-15', 80000.00, 4);

-- Проекты
INSERT INTO Project (project_name, description, client_id, start_date, end_date, budget_planned, budget_actual, status) VALUES
('Разработка CRM-системы', 'Создание CRM для управления клиентской базой', 1, '2024-01-15', '2024-12-31', 2500000.00, 1800000.00, 'active'),
('Мобильное приложение', 'Разработка мобильного приложения для iOS и Android', 2, '2024-03-01', '2025-02-28', 3500000.00, 1200000.00, 'active'),
('Аудит ИТ-инфраструктуры', 'Анализ и оптимизация ИТ-систем', 3, '2024-06-01', '2024-08-31', 500000.00, 500000.00, 'completed'),
('Веб-сайт компании', 'Разработка корпоративного сайта', 4, '2025-01-10', '2025-06-30', 1200000.00, 0.00, 'planned');

-- Задачи
INSERT INTO Task (task_name, description, project_id, estimated_hours, priority, status, created_at, deadline) VALUES
('Проектирование БД', 'Разработка структуры базы данных', 1, 40.0, 1, 'done', '2024-01-15', '2024-02-01'),
('Разработка API', 'Создание REST API для backend', 1, 120.0, 1, 'in_progress', '2024-02-01', '2024-04-01'),
('Frontend разработка', 'Разработка пользовательского интерфейса', 1, 160.0, 2, 'in_progress', '2024-02-15', '2024-05-01'),
('Тестирование', 'Функциональное и нагрузочное тестирование', 1, 80.0, 2, 'todo', '2024-04-01', '2024-06-01'),
('Дизайн приложения', 'UI/UX дизайн мобильного приложения', 2, 60.0, 1, 'done', '2024-03-01', '2024-04-01'),
('Разработка iOS', 'Native iOS разработка', 2, 200.0, 1, 'in_progress', '2024-04-01', '2024-10-01'),
('Разработка Android', 'Native Android разработка', 2, 200.0, 1, 'in_progress', '2024-04-01', '2024-10-01'),
('Анализ требований', 'Сбор и анализ требований клиента', 3, 20.0, 3, 'done', '2024-06-01', '2024-06-15');

-- Назначения (Assignment)
INSERT INTO Assignment (task_id, employee_id, hours_planned, hours_actual, work_date, notes) VALUES
(1, 1, 20.0, 22.0, '2024-01-20', 'Проектирование завершено'),
(1, 2, 20.0, 18.0, '2024-01-25', 'Нормализация до 3NF'),
(2, 1, 40.0, 35.0, '2024-02-10', 'Основные endpoints'),
(2, 2, 60.0, 45.0, '2024-03-01', 'В разработке'),
(2, 3, 20.0, 10.0, '2024-03-15', 'Помощь с API'),
(3, 2, 40.0, 30.0, '2024-03-01', 'React компоненты'),
(3, 4, 80.0, 50.0, '2024-03-15', 'Верстка страниц'),
(3, 3, 40.0, 25.0, '2024-04-01', 'Интеграция с API'),
(5, 4, 40.0, 42.0, '2024-03-10', 'Дизайн готов'),
(6, 2, 100.0, 60.0, '2024-05-01', 'Swift разработка'),
(6, 3, 100.0, 40.0, '2024-05-15', 'Swift разработка'),
(7, 2, 80.0, 50.0, '2024-05-01', 'Kotlin разработка'),
(7, 3, 120.0, 45.0, '2024-05-15', 'Kotlin разработка'),
(8, 1, 20.0, 20.0, '2024-06-05', 'Требования собраны');

-- ============================================================================
-- Проверка данных
-- ============================================================================
SELECT 'Client' as table_name, COUNT(*) as records FROM Client
UNION ALL
SELECT 'Department', COUNT(*) FROM Department
UNION ALL
SELECT 'Employee', COUNT(*) FROM Employee
UNION ALL
SELECT 'Project', COUNT(*) FROM Project
UNION ALL
SELECT 'Task', COUNT(*) FROM Task
UNION ALL
SELECT 'Assignment', COUNT(*) FROM Assignment
ORDER BY table_name;