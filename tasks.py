from datetime import datetime
from database import DatabaseManager
import pandas as pd

class TaskManager:
    def __init__(self):
        self.db_manager = DatabaseManager()

    def add_task(self, user_id, title, description="", has_reminder=False, reminder_interval=0, parent_id=None):
        """Ajoute une nouvelle tâche avec options de rappel"""
        conn = self.db_manager.connect()
        if conn:
            try:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO tasks 
                    (user_id, title, description, has_reminder, reminder_interval, parent_id)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """, (user_id, title, description, has_reminder, reminder_interval, parent_id))
                conn.commit()
                return cursor.lastrowid
            except Exception as e:
                print(f"Erreur lors de l'ajout de la tâche: {e}")
                return None
            finally:
                cursor.close()
                self.db_manager.close()
        return None

    def add_subtask(self, parent_id, title):
        """Ajoute une sous-tâche"""
        return self.add_task(
            user_id=None,  # Récupéré via parent_id si besoin
            title=title,
            parent_id=parent_id
        )

    def get_tasks_with_subtasks(self, user_id):
        """Récupère toutes les tâches avec leurs sous-tâches"""
        conn = self.db_manager.connect()
        if conn:
            try:
                cursor = conn.cursor(dictionary=True)
                
                # Récupération tâches principales
                cursor.execute("""
                    SELECT id, title, description, completed, has_reminder, reminder_interval
                    FROM tasks 
                    WHERE user_id = %s AND parent_id IS NULL
                    ORDER BY created_at DESC
                """, (user_id,))
                
                tasks = cursor.fetchall()
                
                # Récupération sous-tâches pour chaque tâche
                for task in tasks:
                    cursor.execute("""
                        SELECT id, title, description, completed
                        FROM tasks 
                        WHERE parent_id = %s
                        ORDER BY created_at
                    """, (task['id'],))
                    task['subtasks'] = cursor.fetchall()
                
                return tasks
            except Exception as e:
                print(f"Erreur lors de la récupération des tâches: {e}")
                return []
            finally:
                cursor.close()
                self.db_manager.close()
        return []

    def toggle_task_completion(self, task_id, completed=None):
        """Bascule l'état de complétion d'une tâche"""
        conn = self.db_manager.connect()
        if conn:
            try:
                cursor = conn.cursor()
                if completed is None:
                    # Basculer l'état actuel
                    cursor.execute("""
                        UPDATE tasks 
                        SET completed = NOT completed 
                        WHERE id = %s
                    """, (task_id,))
                else:
                    # Définir un état spécifique
                    cursor.execute("""
                        UPDATE tasks 
                        SET completed = %s 
                        WHERE id = %s
                    """, (completed, task_id))
                conn.commit()
                return True
            except Exception as e:
                print(f"Erreur lors de la mise à jour de la tâche: {e}")
                return False
            finally:
                cursor.close()
                self.db_manager.close()
        return False

    def delete_task(self, task_id):
        """Supprime une tâche et ses sous-tâches (via CASCADE)"""
        conn = self.db_manager.connect()
        if conn:
            try:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM tasks WHERE id = %s", (task_id,))
                conn.commit()
                return cursor.rowcount > 0
            except Exception as e:
                print(f"Erreur lors de la suppression de la tâche: {e}")
                return False
            finally:
                cursor.close()
                self.db_manager.close()
        return False

    def update_reminder_status(self, task_id, has_reminder, interval=0):
        """Met à jour le statut de rappel"""
        conn = self.db_manager.connect()
        if conn:
            try:
                cursor = conn.cursor()
                cursor.execute("""
                    UPDATE tasks 
                    SET has_reminder = %s, reminder_interval = %s
                    WHERE id = %s
                """, (has_reminder, interval, task_id))
                conn.commit()
                return True
            except Exception as e:
                print(f"Erreur lors de la mise à jour du rappel: {e}")
                return False
            finally:
                cursor.close()
                self.db_manager.close()
        return False

    def get_task_stats(self, user_id):
        """Récupère des statistiques détaillées sur les tâches"""
        conn = self.db_manager.connect()
        if conn:
            try:
                cursor = conn.cursor(dictionary=True)
                query = """
                    SELECT 
                        id, 
                        title, 
                        description, 
                        completed,
                        created_at,
                        has_reminder,
                        reminder_interval
                    FROM tasks
                    WHERE user_id = %s
                    ORDER BY created_at
                """
                cursor.execute(query, (user_id,))
                return cursor.fetchall()
            except Exception as e:
                print(f"Erreur lors de la récupération des stats: {e}")
                return []
            finally:
                cursor.close()
                self.db_manager.close()
        return []

    def get_completion_stats(self, user_id):
        """Récupère les stats de complétion des tâches"""
        conn = self.db_manager.connect()
        if conn:
            try:
                cursor = conn.cursor(dictionary=True)
                query = """
                    SELECT completed
                    FROM tasks
                    WHERE user_id = %s
                """
                cursor.execute(query, (user_id,))
                return cursor.fetchall()
            except Exception as e:
                print(f"Erreur lors de la récupération des stats de complétion: {e}")
                return []
            finally:
                cursor.close()
                self.db_manager.close()
        return []

    def get_tasks_by_date(self, user_id, days=30):
        """Récupère le nombre de tâches créées par jour"""
        conn = self.db_manager.connect()
        if conn:
            try:
                cursor = conn.cursor(dictionary=True)
                query = """
                    SELECT 
                        DATE(created_at) as date,
                        COUNT(*) as count,
                        SUM(completed) as completed_count
                    FROM tasks
                    WHERE user_id = %s 
                    AND created_at >= DATE_SUB(CURDATE(), INTERVAL %s DAY)
                    GROUP BY DATE(created_at)
                    ORDER BY date
                """
                cursor.execute(query, (user_id, days))
                return cursor.fetchall()
            except Exception as e:
                print(f"Erreur lors de la récupération des stats par date: {e}")
                return []
            finally:
                cursor.close()
                self.db_manager.close()
        return []

    def get_reminder_tasks(self, user_id):
        """Récupère les tâches avec rappel activé"""
        conn = self.db_manager.connect()
        if conn:
            try:
                cursor = conn.cursor(dictionary=True)
                query = """
                    SELECT id, title, reminder_interval
                    FROM tasks
                    WHERE user_id = %s AND has_reminder = TRUE
                """
                cursor.execute(query, (user_id,))
                return cursor.fetchall()
            except Exception as e:
                print(f"Erreur lors de la récupération des tâches avec rappel: {e}")
                return []
            finally:
                cursor.close()
                self.db_manager.close()
        return []