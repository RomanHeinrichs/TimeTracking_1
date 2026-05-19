"""
Репозиторий для работы с таблицей Assignment.
Реализует сценарии workflow: просмотр назначений, ввод часов, смена статуса.
"""
from src.repositories.base import BaseRepository
import logging

class AssignmentRepository(BaseRepository):
    
    def get_by_employee(self, employee_id: int):
        """Получить все назначения для сотрудника"""
        query = """
            SELECT 
                a.assignment_id,
                t.task_name,
                p.project_name,
                t.deadline,
                a.hours_planned,
                a.hours_actual,
                a.assignment_status,
                a.progress_note,
                a.work_date
            FROM Assignment a
            JOIN Task t ON a.task_id = t.task_id
            JOIN Project p ON t.project_id = p.project_id
            WHERE a.employee_id = %s
            ORDER BY a.work_date DESC, a.assignment_id DESC
        """
        try:
            rows = self._execute(query, (employee_id,))
            logging.info(f"Загружено {len(rows) if rows else 0} назначений для сотрудника {employee_id}")
            
            if not rows:
                return []
            
            result = []
            for row in rows:
                result.append({
                    'id': row[0],
                    'task': row[1] if row[1] else 'Без названия',
                    'project': row[2] if row[2] else 'Без проекта',
                    'deadline': row[3],
                    'plan': float(row[4]) if row[4] is not None else 0.0,
                    'fact': float(row[5]) if row[5] is not None else 0.0,
                    'status': row[6] if row[6] else 'draft',
                    'note': row[7] if row[7] else '',
                    'date': row[8]
                })
            return result
        except Exception as e:
            logging.error(f"Ошибка при загрузке назначений: {e}")
            raise
    
    def update_assignment(self, assignment_id: int, hours_actual: float, progress_note: str, new_status: str):
        """Обновить назначение: часы, комментарий, статус"""
        query = """
            UPDATE Assignment 
            SET hours_actual = %s, 
                progress_note = %s, 
                assignment_status = %s
            WHERE assignment_id = %s
        """
        try:
            self._execute(query, (hours_actual, progress_note, new_status, assignment_id), fetch=False)
            logging.info(f"Назначение #{assignment_id} обновлено: часы={hours_actual}, статус={new_status}")
        except Exception as e:
            logging.error(f"Ошибка при обновлении назначения {assignment_id}: {e}")
            raise
    
    def get_all_assignments(self):
        """Получить все назначения (для руководителя)"""
        query = """
            SELECT 
                a.assignment_id,
                e.last_name || ' ' || e.first_name as employee_name,
                t.task_name,
                p.project_name,
                a.hours_planned,
                a.hours_actual,
                a.assignment_status,
                a.work_date
            FROM Assignment a
            JOIN Employee e ON a.employee_id = e.employee_id
            JOIN Task t ON a.task_id = t.task_id
            JOIN Project p ON t.project_id = p.project_id
            ORDER BY a.work_date DESC
        """
        rows = self._execute(query)
        
        if not rows:
            return []
        
        result = []
        for row in rows:
            result.append({
                'id': row[0],
                'employee': row[1],
                'task': row[2],
                'project': row[3],
                'plan': float(row[4]) if row[4] else 0.0,
                'fact': float(row[5]) if row[5] else 0.0,
                'status': row[6],
                'date': row[7]
            })
        return result