-- ============================================================================
-- РАСШИРЕНИЕ БАЗЫ ДАННЫХ ИС УЧЁТА РАБОЧЕГО ВРЕМЕНИ
-- Добавление 13 новых таблиц
-- Нормализация: 3NF | СУБД: PostgreSQL 12+
-- Автор: Погодин Р.Д., группа РИС-24-4, НИУ ВШЭ
-- ============================================================================

BEGIN;

-- ============================================================================
-- 1. ТАБЛИЦА: UserRole (Роли пользователей)
-- ============================================================================
CREATE TABLE UserRole (
    role_id SERIAL PRIMARY KEY,
    role_name VARCHAR(50) UNIQUE NOT NULL,
    description TEXT,
    permissions JSONB DEFAULT '{}',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT chk_role_name CHECK (role_name IN (
        'admin', 'manager', 'employee', 'client', 'hr'
    ))
);

COMMENT ON TABLE UserRole IS 'Справочник ролей пользователей системы';

-- ============================================================================
-- 2. ТАБЛИЦА: AuditLog (Журнал аудита)
-- ============================================================================
CREATE TABLE AuditLog (
    log_id SERIAL PRIMARY KEY,
    table_name VARCHAR(100) NOT NULL,
    record_id INTEGER NOT NULL,
    action VARCHAR(20) NOT NULL,
    old_values JSONB,
    new_values JSONB,
    changed_by INTEGER REFERENCES Employee(employee_id),
    changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT chk_action CHECK (action IN ('INSERT', 'UPDATE', 'DELETE'))
);

CREATE INDEX idx_audit_table ON AuditLog(table_name);
CREATE INDEX idx_audit_employee ON AuditLog(changed_by);

COMMENT ON TABLE AuditLog IS 'Журнал аудита всех изменений в системе';

-- ============================================================================
-- 3. ТАБЛИЦА: Skill (Навыки сотрудников)
-- ============================================================================
CREATE TABLE Skill (
    skill_id SERIAL PRIMARY KEY,
    skill_name VARCHAR(150) UNIQUE NOT NULL,
    category VARCHAR(100),
    description TEXT,
    
    CONSTRAINT chk_category CHECK (category IN (
        'technical', 'soft', 'management', 'language', 'other'
    ))
);

CREATE INDEX idx_skill_category ON Skill(category);

COMMENT ON TABLE Skill IS 'Справочник навыков и компетенций';

-- ============================================================================
-- 4. ТАБЛИЦА: EmployeeSkill (Навыки сотрудников - связь M:M)
-- ============================================================================
CREATE TABLE EmployeeSkill (
    employee_skill_id SERIAL PRIMARY KEY,
    employee_id INTEGER NOT NULL REFERENCES Employee(employee_id) ON DELETE CASCADE,
    skill_id INTEGER NOT NULL REFERENCES Skill(skill_id) ON DELETE CASCADE,
    proficiency_level INTEGER NOT NULL DEFAULT 1,
    years_experience DECIMAL(3,1),
    last_used_date DATE,
    
    CONSTRAINT uq_employee_skill UNIQUE (employee_id, skill_id),
    CONSTRAINT chk_proficiency CHECK (proficiency_level BETWEEN 1 AND 5)
);

CREATE INDEX idx_emp_skill_employee ON EmployeeSkill(employee_id);
CREATE INDEX idx_emp_skill_skill ON EmployeeSkill(skill_id);

COMMENT ON TABLE EmployeeSkill IS 'Навыки сотрудников с уровнем владения (1-5)';

-- ============================================================================
-- 5. ТАБЛИЦА: TimeLog (Детальный почасовой учёт)
-- ============================================================================
CREATE TABLE TimeLog (
    log_id SERIAL PRIMARY KEY,
    assignment_id INTEGER NOT NULL REFERENCES Assignment(assignment_id) ON DELETE CASCADE,
    work_date DATE NOT NULL,
    start_time TIME,
    end_time TIME,
    hours_worked DECIMAL(5,2) NOT NULL,
    description TEXT,
    billable BOOLEAN DEFAULT TRUE,
    approved BOOLEAN DEFAULT FALSE,
    approved_by INTEGER REFERENCES Employee(employee_id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT chk_hours CHECK (hours_worked > 0 AND hours_worked <= 24)
);

CREATE INDEX idx_timelog_assignment ON TimeLog(assignment_id);
CREATE INDEX idx_timelog_date ON TimeLog(work_date);

COMMENT ON TABLE TimeLog IS 'Почасовой учёт рабочего времени';

-- ============================================================================
-- 6. ТАБЛИЦА: TaskComment (Комментарии к задачам)
-- ============================================================================
CREATE TABLE TaskComment (
    comment_id SERIAL PRIMARY KEY,
    task_id INTEGER NOT NULL REFERENCES Task(task_id) ON DELETE CASCADE,
    employee_id INTEGER NOT NULL REFERENCES Employee(employee_id),
    comment_text TEXT NOT NULL,
    is_internal BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    parent_comment_id INTEGER REFERENCES TaskComment(comment_id) ON DELETE SET NULL
);

CREATE INDEX idx_comment_task ON TaskComment(task_id);
CREATE INDEX idx_comment_employee ON TaskComment(employee_id);

COMMENT ON TABLE TaskComment IS 'Комментарии и обсуждения задач';

-- ============================================================================
-- 7. ТАБЛИЦА: ProjectMilestone (Вехи проекта)
-- ============================================================================
CREATE TABLE ProjectMilestone (
    milestone_id SERIAL PRIMARY KEY,
    project_id INTEGER NOT NULL REFERENCES Project(project_id) ON DELETE CASCADE,
    milestone_name VARCHAR(200) NOT NULL,
    description TEXT,
    target_date DATE NOT NULL,
    actual_date DATE,
    status VARCHAR(30) DEFAULT 'planned',
    responsible_id INTEGER REFERENCES Employee(employee_id),
    
    CONSTRAINT chk_milestone_status CHECK (status IN (
        'planned', 'in_progress', 'completed', 'delayed', 'cancelled'
    ))
);

CREATE INDEX idx_milestone_project ON ProjectMilestone(project_id);

COMMENT ON TABLE ProjectMilestone IS 'Ключевые вехи и этапы проектов';

-- ============================================================================
-- 8. ТАБЛИЦА: TaskDependency (Зависимости задач)
-- ============================================================================
CREATE TABLE TaskDependency (
    dependency_id SERIAL PRIMARY KEY,
    task_id INTEGER NOT NULL REFERENCES Task(task_id) ON DELETE CASCADE,
    depends_on_task_id INTEGER NOT NULL REFERENCES Task(task_id) ON DELETE CASCADE,
    dependency_type VARCHAR(10) DEFAULT 'FS',
    lag_days INTEGER DEFAULT 0,
    
    CONSTRAINT uq_task_dependency UNIQUE (task_id, depends_on_task_id),
    CONSTRAINT chk_dependency_type CHECK (dependency_type IN ('FS', 'SS', 'FF', 'SF')),
    CONSTRAINT chk_not_self_reference CHECK (task_id != depends_on_task_id)
);

CREATE INDEX idx_dependency_task ON TaskDependency(task_id);

COMMENT ON TABLE TaskDependency IS 'Зависимости между задачами';

-- ============================================================================
-- 9. ТАБЛИЦА: ClientContact (Контактные лица клиентов)
-- ============================================================================
CREATE TABLE ClientContact (
    contact_id SERIAL PRIMARY KEY,
    client_id INTEGER NOT NULL REFERENCES Client(client_id) ON DELETE CASCADE,
    full_name VARCHAR(200) NOT NULL,
    position VARCHAR(150),
    email VARCHAR(255),
    phone VARCHAR(50),
    is_primary BOOLEAN DEFAULT FALSE,
    
    CONSTRAINT chk_contact_email CHECK (email IS NULL OR email LIKE '%@%.%')
);

CREATE INDEX idx_contact_client ON ClientContact(client_id);

COMMENT ON TABLE ClientContact IS 'Контактные лица организаций-клиентов';

-- ============================================================================
-- 10. ТАБЛИЦА: OvertimeRequest (Заявки на сверхурочные)
-- ============================================================================
CREATE TABLE OvertimeRequest (
    overtime_id SERIAL PRIMARY KEY,
    employee_id INTEGER NOT NULL REFERENCES Employee(employee_id),
    request_date DATE NOT NULL,
    hours_requested DECIMAL(4,2) NOT NULL,
    reason TEXT NOT NULL,
    project_id INTEGER REFERENCES Project(project_id),
    status VARCHAR(30) DEFAULT 'pending',
    submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    approved_by INTEGER REFERENCES Employee(employee_id),
    approved_at TIMESTAMP,
    
    CONSTRAINT chk_overtime_hours CHECK (hours_requested > 0 AND hours_requested <= 12),
    CONSTRAINT chk_overtime_status CHECK (status IN ('pending', 'approved', 'rejected', 'cancelled'))
);

CREATE INDEX idx_overtime_employee ON OvertimeRequest(employee_id);

COMMENT ON TABLE OvertimeRequest IS 'Заявки на оплату сверхурочной работы';

-- ============================================================================
-- 11. ТАБЛИЦА: VacationRequest (Заявки на отпуск)
-- ============================================================================
CREATE TABLE VacationRequest (
    vacation_id SERIAL PRIMARY KEY,
    employee_id INTEGER NOT NULL REFERENCES Employee(employee_id),
    vacation_type VARCHAR(30) NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    total_days INTEGER NOT NULL,
    reason TEXT,
    status VARCHAR(30) DEFAULT 'pending',
    submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    approved_by INTEGER REFERENCES Employee(employee_id),
    approved_at TIMESTAMP,
    
    CONSTRAINT chk_vacation_type CHECK (vacation_type IN ('annual', 'sick_leave', 'unpaid', 'maternity', 'study')),
    CONSTRAINT chk_vacation_status CHECK (status IN ('pending', 'approved', 'rejected', 'cancelled', 'taken')),
    CONSTRAINT chk_vacation_dates CHECK (end_date >= start_date),
    CONSTRAINT chk_vacation_days CHECK (total_days > 0)
);

CREATE INDEX idx_vacation_employee ON VacationRequest(employee_id);

COMMENT ON TABLE VacationRequest IS 'Заявки на отпуск';

-- ============================================================================
-- 12. ТАБЛИЦА: Notification (Уведомления)
-- ============================================================================
CREATE TABLE Notification (
    notification_id SERIAL PRIMARY KEY,
    employee_id INTEGER NOT NULL REFERENCES Employee(employee_id) ON DELETE CASCADE,
    title VARCHAR(200) NOT NULL,
    message TEXT NOT NULL,
    notification_type VARCHAR(50) DEFAULT 'info',
    is_read BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT chk_notification_type CHECK (notification_type IN ('info', 'warning', 'task', 'project', 'system'))
);

CREATE INDEX idx_notification_employee ON Notification(employee_id);

COMMENT ON TABLE Notification IS 'Система уведомлений сотрудников';

-- ============================================================================
-- 13. ТАБЛИЦА: ProjectDocument (Документы проектов)
-- ============================================================================
CREATE TABLE ProjectDocument (
    document_id SERIAL PRIMARY KEY,
    project_id INTEGER NOT NULL REFERENCES Project(project_id) ON DELETE CASCADE,
    document_name VARCHAR(255) NOT NULL,
    document_type VARCHAR(100),
    file_path VARCHAR(500),
    uploaded_by INTEGER REFERENCES Employee(employee_id),
    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT chk_document_type CHECK (document_type IN ('specification', 'contract', 'report', 'drawing', 'other'))
);

CREATE INDEX idx_document_project ON ProjectDocument(project_id);

COMMENT ON TABLE ProjectDocument IS 'Документация проектов';

-- ============================================================================
-- ДОБАВЛЕНИЕ СВЯЗЕЙ
-- ============================================================================

ALTER TABLE Employee ADD COLUMN IF NOT EXISTS role_id INTEGER REFERENCES UserRole(role_id);
ALTER TABLE Department ADD COLUMN IF NOT EXISTS parent_department_id INTEGER REFERENCES Department(department_id);

CREATE INDEX IF NOT EXISTS idx_employee_role ON Employee(role_id);
CREATE INDEX IF NOT EXISTS idx_department_parent ON Department(parent_department_id);

-- ============================================================================
-- ЗАПОЛНЕНИЕ СПРАВОЧНИКОВ
-- ============================================================================

INSERT INTO UserRole (role_name, description) VALUES
('admin', 'Администратор системы'),
('manager', 'Руководитель проекта/отдела'),
('employee', 'Рядовой сотрудник'),
('hr', 'HR-специалист');

INSERT INTO Skill (skill_name, category) VALUES
('PostgreSQL', 'technical'),
('Python', 'technical'),
('Project Management', 'management'),
('AutoCAD', 'technical'),
('English', 'language'),
('Communication', 'soft');

INSERT INTO ClientContact (client_id, full_name, position, email, is_primary) VALUES
(1, 'Иванов Пётр Сергеевич', 'Технический директор', 'ivanov@technoprom.ru', TRUE),
(2, 'Смирнова Елена Игоревна', 'Руководитель проекта', 'smirnova@digital-sol.ru', TRUE);

INSERT INTO ProjectMilestone (project_id, milestone_name, target_date, status, responsible_id) VALUES
(1, 'Завершение проектирования', '2024-04-30', 'completed', 1),
(2, 'Прототип приложения', '2024-06-30', 'in_progress', 2);

-- ============================================================================
-- ПРЕДСТАВЛЕНИЯ (VIEW) - ИСПРАВЛЕНО: CONCAT вместо ||
-- ============================================================================

CREATE OR REPLACE VIEW EmployeeFullInfo AS
SELECT 
    e.employee_id,
    CONCAT(e.last_name, ' ', e.first_name, ' ', COALESCE(e.middle_name, '')) as full_name,
    e.position,
    e.email,
    d.department_name,
    ur.role_name,
    COUNT(DISTINCT es.skill_id) as skills_count,
    COUNT(DISTINCT a.assignment_id) as active_tasks
FROM Employee e
LEFT JOIN Department d ON e.department_id = d.department_id
LEFT JOIN UserRole ur ON e.role_id = ur.role_id
LEFT JOIN EmployeeSkill es ON e.employee_id = es.employee_id
LEFT JOIN Assignment a ON e.employee_id = a.employee_id AND a.assignment_status = 'active'
GROUP BY e.employee_id, e.last_name, e.first_name, e.middle_name, e.position, e.email, d.department_name, ur.role_name;

CREATE OR REPLACE VIEW ProjectStatistics AS
SELECT 
    p.project_id,
    p.project_name,
    p.status,
    c.client_name,
    COUNT(DISTINCT t.task_id) as total_tasks,
    SUM(a.hours_planned) as total_planned_hours,
    SUM(a.hours_actual) as total_actual_hours
FROM Project p
LEFT JOIN Client c ON p.client_id = c.client_id
LEFT JOIN Task t ON p.project_id = t.project_id
LEFT JOIN Assignment a ON t.task_id = a.task_id
GROUP BY p.project_id, p.project_name, p.status, c.client_name;

-- ============================================================================
-- ФИНАЛЬНАЯ ПРОВЕРКА
-- ============================================================================

SELECT 'Total tables' as metric, COUNT(*)::text as value 
FROM information_schema.tables 
WHERE table_schema = 'public' AND table_type = 'BASE TABLE'
UNION ALL
SELECT 'Total views', COUNT(*)::text 
FROM information_schema.views 
WHERE table_schema = 'public';

COMMIT;