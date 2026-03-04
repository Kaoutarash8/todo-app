import mysql.connector
from mysql.connector import Error
import os
from dotenv import load_dotenv

load_dotenv()

class DatabaseManager:
    def __init__(self):
        self.connection = None

    def connect(self):
        """Établit une connexion à la base MySQL et la crée si nécessaire"""
        try:
            # 1. D'abord se connecter sans base de données
            temp_conn = mysql.connector.connect(
                host=os.getenv('DB_HOST'),
                user=os.getenv('DB_USER'),
                password=os.getenv('DB_PASSWORD')
            )
            cursor = temp_conn.cursor()
            
            # 2. Créer la base si elle n'existe pas
            db_name = os.getenv('DB_NAME')
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {db_name}")
            cursor.close()
            temp_conn.close()
            
            # 3. Maintenant se connecter à la base
            self.connection = mysql.connector.connect(
                host=os.getenv('DB_HOST'),
                database=db_name,
                user=os.getenv('DB_USER'),
                password=os.getenv('DB_PASSWORD')
            )
        except Error as e:
            print(f"Erreur de connexion à MySQL: {e}")
            self.connection = None
        return self.connection

    # Le reste de votre code reste exactement pareil...
    def close(self):
        if self.connection and self.connection.is_connected():
            self.connection.close()
            self.connection = None

    def init_db(self):
        conn = self.connect()
        if conn:
            try:
                cursor = conn.cursor()
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS users (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        username VARCHAR(50) UNIQUE NOT NULL,
                        email VARCHAR(100) UNIQUE NOT NULL,
                        password_hash VARCHAR(255) NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS tasks (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        user_id INT NOT NULL,
                        title VARCHAR(255) NOT NULL,
                        description TEXT,
                        completed BOOLEAN DEFAULT FALSE,
                        has_reminder BOOLEAN DEFAULT FALSE,
                        reminder_interval INT DEFAULT 0,
                        parent_id INT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (user_id) REFERENCES users(id),
                        FOREIGN KEY (parent_id) REFERENCES tasks(id) ON DELETE CASCADE
                    )
                """)
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS pomodoro_sessions (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        user_id INT NOT NULL,
                        task_id INT,
                        start_time DATETIME NOT NULL,
                        end_time DATETIME,
                        duration INT NOT NULL,
                        completed BOOLEAN DEFAULT FALSE,
                        FOREIGN KEY (user_id) REFERENCES users(id),
                        FOREIGN KEY (task_id) REFERENCES tasks(id)
                    )
                """)
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS user_settings (
                        user_id INT PRIMARY KEY,
                        location VARCHAR(100) DEFAULT 'Paris',
                        FOREIGN KEY (user_id) REFERENCES users(id)
                    )
                """)
                conn.commit()
                print("Base de données initialisée avec succès")
            except Error as e:
                print(f"Erreur d'initialisation : {e}")
            finally:
                cursor.close()
                self.close()

    def user_exists(self, username, email):
        conn = self.connect()
        if conn:
            try:
                cursor = conn.cursor()
                cursor.execute("SELECT id FROM users WHERE username = %s OR email = %s", (username, email))
                return cursor.fetchone() is not None
            except Error as e:
                print(f"Erreur de vérification utilisateur: {e}")
                return False
            finally:
                cursor.close()
                self.close()
        return False

    def create_user(self, username, email, password_hash):
        conn = self.connect()
        if conn:
            try:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO users (username, email, password_hash) VALUES (%s, %s, %s)",
                    (username, email, password_hash)
                )
                conn.commit()
                return True
            except Error as e:
                print(f"Erreur de création utilisateur: {e}")
                return False
            finally:
                cursor.close()
                self.close()
        return False

    def verify_user(self, username, password_hash):
        conn = self.connect()
        if conn:
            try:
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT id, username FROM users WHERE username = %s AND password_hash = %s",
                    (username, password_hash)
                )
                return cursor.fetchone()
            except Error as e:
                print(f"Erreur de vérification: {e}")
                return None
            finally:
                cursor.close()
                self.close()
        return None

    def get_task_stats(self, user_id):
        conn = self.connect()
        if conn:
            try:
                cursor = conn.cursor(dictionary=True)
                query = """
                    SELECT id, title, created_at, completed
                    FROM tasks
                    WHERE user_id = %s
                    ORDER BY created_at
                """
                cursor.execute(query, (user_id,))
                return cursor.fetchall()
            except Error as e:
                print(f"Erreur lors de la récupération des statistiques des tâches : {e}")
                return []
            finally:
                cursor.close()
                self.close()
        return []

    def get_completion_stats(self, user_id):
        conn = self.connect()
        if conn:
            try:
                cursor = conn.cursor()
                query = """
                    SELECT completed
                    FROM tasks
                    WHERE user_id = %s
                """
                cursor.execute(query, (user_id,))
                return cursor.fetchall()
            except Error as e:
                print(f"Erreur lors de la récupération des stats de complétion : {e}")
                return []
            finally:
                cursor.close()
                self.close()
        return []

    def get_task_stats_by_user(self, user_id):
        conn = self.connect()
        if conn:
            try:
                cursor = conn.cursor()
                cursor.execute("SELECT completed FROM tasks WHERE user_id = %s", (user_id,))
                return cursor.fetchall()
            except Error as e:
                print(f"Erreur lors de la récupération des stats: {e}")
                return []
            finally:
                cursor.close()
                self.close()
        return []

    def get_task_history_by_user(self, user_id, days=30):
        conn = self.connect()
        if conn:
            try:
                cursor = conn.cursor(dictionary=True)
                cursor.execute("""
                    SELECT DATE(created_at) as date, completed 
                    FROM tasks 
                    WHERE user_id = %s AND created_at >= DATE_SUB(CURDATE(), INTERVAL %s DAY)
                    ORDER BY date
                """, (user_id, days))
                return cursor.fetchall()
            except Error as e:
                print(f"Erreur lors de la récupération de l'historique: {e}")
                return []
            finally:
                cursor.close()
                self.close()
        return []

    def get_user_location(self, user_id):
        conn = self.connect()
        if conn:
            try:
                cursor = conn.cursor()
                cursor.execute("SELECT location FROM user_settings WHERE user_id = %s", (user_id,))
                result = cursor.fetchone()
                return result[0] if result else None
            except Error as e:
                print(f"Erreur de localisation: {e}")
                return None
            finally:
                cursor.close()
                self.close()
        return None

    def update_user_location(self, user_id, location):
        conn = self.connect()
        if conn:
            try:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO user_settings (user_id, location)
                    VALUES (%s, %s)
                    ON DUPLICATE KEY UPDATE location = %s
                """, (user_id, location, location))
                conn.commit()
                return True
            except Error as e:
                print(f"Erreur de mise à jour de localisation: {e}")
                return False
            finally:
                cursor.close()
                self.close()
        return False