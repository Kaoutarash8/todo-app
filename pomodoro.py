from PySide6.QtCore import QTimer, QTime, Signal, QObject, QUrl
from PySide6.QtMultimedia import QSoundEffect
from datetime import datetime
from database import DatabaseManager

class PomodoroTimer(QObject):
    time_updated = Signal(str)  # Signal émis quand le temps est mis à jour
    session_completed = Signal()  # Signal émis quand une session est terminée

    def __init__(self, user_id):
        super().__init__()
        self.user_id = user_id
        self.db_manager = DatabaseManager()  # Initialisation du DatabaseManager
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_time)
        self.remaining_time = QTime(0, 25, 0)  # 25 minutes par défaut
        self.is_working = True
        self.is_running = False
        self.current_task_id = None
        

    def start(self, task_id=None, duration=25):
        """Démarre une session Pomodoro"""
        self.current_task_id = task_id
        self.is_working = True
        self.is_running = True
        self.remaining_time = QTime(0, duration, 0)
        self.timer.start(1000)  # Mise à jour toutes les secondes
        self.save_session_start(duration)

    def pause(self):
        """Met en pause la session"""
        self.is_running = False
        self.timer.stop()

    def resume(self):
        """Reprend la session en pause"""
        self.is_running = True
        self.timer.start(1000)

    def stop(self):
        """Arrête complètement la session"""
        self.is_running = False
        self.timer.stop()
        self.save_session_end(completed=False)

    def update_time(self):
        """Met à jour le temps restant"""
        self.remaining_time = self.remaining_time.addSecs(-1)
        self.time_updated.emit(self.remaining_time.toString("mm:ss"))
        
        if self.remaining_time == QTime(0, 0, 0):
            self.timer.stop()
            self.session_completed.emit()
            self.save_session_end(completed=True)
        

    def start_break(self, duration=5):
        """Démarre une pause"""
        self.is_working = False
        self.is_running = True
        self.remaining_time = QTime(0, duration, 0)
        self.timer.start(1000)

    def save_session_start(self, duration):
        """Enregistre le début de la session dans la base de données"""
        conn = self.db_manager.connect()
        if conn:
            try:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO pomodoro_sessions 
                    (user_id, task_id, start_time, duration, completed)
                    VALUES (%s, %s, %s, %s, FALSE)
                """, (self.user_id, self.current_task_id, datetime.now(), duration))
                conn.commit()
                return cursor.lastrowid
            except Exception as e:
                print(f"Erreur enregistrement session: {e}")
                return None
            finally:
                cursor.close()
                self.db_manager.close()
        return None

    def save_session_end(self, completed):
        """Enregistre la fin de la session dans la base de données"""
        conn = self.db_manager.connect()
        if conn:
            try:
                cursor = conn.cursor()
                cursor.execute("""
                    UPDATE pomodoro_sessions 
                    SET end_time = %s, completed = %s
                    WHERE user_id = %s AND end_time IS NULL
                    ORDER BY start_time DESC LIMIT 1
                """, (datetime.now(), completed, self.user_id))
                conn.commit()
                return True
            except Exception as e:
                print(f"Erreur mise à jour session: {e}")
                return False
            finally:
                cursor.close()
                self.db_manager.close()
        return False