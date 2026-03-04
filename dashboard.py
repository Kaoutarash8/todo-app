from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QLabel, QLineEdit, QPushButton, QMessageBox, QFrame, QScrollArea,
    QTabWidget, QSizePolicy, QSpinBox, QListWidget, QTextEdit, 
    QDateTimeEdit, QFormLayout, QTreeWidget, QTreeWidgetItem, 
    QGroupBox, QCheckBox, QInputDialog, QProgressBar, QListWidgetItem
)
from PySide6.QtCore import QTimer, Qt, QSize
from PySide6.QtGui import QPixmap, QIcon, QFont
from database import DatabaseManager
from weather import WeatherManager
from tasks import TaskManager
from pomodoro import PomodoroTimer
from notifications import SimpleNotifier
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas

class DashboardWindow(QMainWindow):
    def __init__(self, user_id, username):
        super().__init__()
        self.user_id = user_id
        self.username = username
        self.weather_manager = WeatherManager()
        self.db_manager = DatabaseManager()
        self.task_manager = TaskManager()
        self.reminders = {}
        
        self.setWindowTitle(f"TODO - Bienvenue {username}")
        self.setWindowIcon(QIcon("icons/cloud.png"))
        self.resize(1200, 700)
        self.setup_ui()
        self.setStyle()
        self.notifier = SimpleNotifier()

    def setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(20)

        left_column = QFrame()
        left_column.setObjectName("leftColumn")
        left_layout = QVBoxLayout(left_column)
        left_layout.setSpacing(20)
        
        self.weather_card = self.create_weather_card()
        left_layout.addWidget(self.weather_card)
        
        self.pomodoro_card = self.create_pomodoro_card()
        left_layout.addWidget(self.pomodoro_card)
        
        right_column = QFrame()
        right_column.setObjectName("rightColumn")
        right_layout = QVBoxLayout(right_column)
        right_layout.setSpacing(20)
        
        self.tasks_card = self.create_tasks_card()
        right_layout.addWidget(self.tasks_card)
        
        logout_btn = QPushButton("Déconnexion")
        logout_btn.setIcon(QIcon("icons/logout.png"))
        logout_btn.clicked.connect(self.logout)
        right_layout.addWidget(logout_btn, alignment=Qt.AlignRight)
        
        main_layout.addWidget(left_column, stretch=1)
        main_layout.addWidget(right_column, stretch=2)

    def create_weather_card(self):
        card = QFrame()
        card.setObjectName("weatherCard")
        layout = QVBoxLayout(card)
        
        header = QLabel(" Météo Actuelle")
        header.setObjectName("cardHeader")
        
        self.location_input = QLineEdit()
        self.location_input.setPlaceholderText("Entrez une ville...")
        self.location_input.setClearButtonEnabled(True)
        update_btn = QPushButton("Mettre à jour")
        update_btn.setIcon(QIcon("icons/refresh.png"))
        update_btn.clicked.connect(self.update_location)
        
        location_layout = QHBoxLayout()
        location_layout.addWidget(self.location_input)
        location_layout.addWidget(update_btn)
        
        weather_data = self.get_weather_data()
        
        weather_content = QWidget()
        content_layout = QVBoxLayout(weather_content)
        
        self.location_label = QLabel(weather_data['location'])
        self.location_label.setObjectName("locationLabel")
        
        weather_info = QWidget()
        info_layout = QHBoxLayout(weather_info)
        
        self.icon_label = QLabel()
        self.update_weather_icon(weather_data.get('icon', 'icons/sun.png'))
        
        temp_widget = QWidget()
        temp_layout = QVBoxLayout(temp_widget)
        
        self.temp_label = QLabel(f"{weather_data['temp']}°C")
        self.temp_label.setObjectName("tempLabel")
        
        self.condition_label = QLabel(weather_data['condition'])
        self.condition_label.setObjectName("conditionLabel")
        
        temp_layout.addWidget(self.temp_label)
        temp_layout.addWidget(self.condition_label)
        
        info_layout.addWidget(self.icon_label)
        info_layout.addWidget(temp_widget)
        
        content_layout.addWidget(self.location_label)
        content_layout.addWidget(weather_info)
        
        layout.addWidget(header)
        layout.addLayout(location_layout)
        layout.addWidget(weather_content)
        
        return card

    def get_weather_data(self):
        location = self.db_manager.get_user_location(self.user_id)
        if location:
            weather_data = self.weather_manager.get_current_weather(self.user_id) or {
                'temp': '--', 
                'condition': 'Données indisponibles',
                'icon': 'icons/cloud.png',
                'location': location
            }
        else:
            weather_data = {
                'temp': '--', 
                'condition': 'Localisation non définie',
                'icon': 'icons/cloud.png',
                'location': 'Inconnu'
            }
        return weather_data

    def update_weather_icon(self, icon_path):
        pixmap = QPixmap(icon_path).scaled(64, 64, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.icon_label.setPixmap(pixmap)

    def update_location(self):
        new_location = self.location_input.text().strip()
        if new_location:
            if self.db_manager.update_user_location(self.user_id, new_location):
                self.refresh_weather()
                self.location_input.clear()
            else:
                QMessageBox.warning(self, "Erreur", "Impossible de mettre à jour la localisation")

    def refresh_weather(self):
        weather_data = self.get_weather_data()
        self.location_label.setText(weather_data['location'])
        self.temp_label.setText(f"{weather_data['temp']}°C")
        self.condition_label.setText(weather_data['condition'])
        self.update_weather_icon(weather_data.get('icon', 'icons/cloud.png'))

    def create_pomodoro_card(self):
        card = QFrame()
        card.setObjectName("pomodoroCard")
        layout = QVBoxLayout(card)
        
        header = QLabel("Pomodoro Timer")
        header.setObjectName("cardHeader")
        
        self.time_label = QLabel("25:00")
        self.time_label.setObjectName("timeLabel")
        self.time_label.setAlignment(Qt.AlignCenter)
        
        btn_layout = QHBoxLayout()
        
        self.start_btn = QPushButton("Démarrer")
        self.start_btn.setIcon(QIcon("icons/play.png"))
        self.start_btn.clicked.connect(self.start_pomodoro)
        
        self.pause_btn = QPushButton("Pause")
        self.pause_btn.setIcon(QIcon("icons/pause.png"))
        self.pause_btn.clicked.connect(self.pause_pomodoro)
        self.pause_btn.setEnabled(False)
        
        self.stop_btn = QPushButton("Arrêter")
        self.stop_btn.setIcon(QIcon("icons/stop.png"))
        self.stop_btn.clicked.connect(self.stop_pomodoro)
        self.stop_btn.setEnabled(False)
        
        btn_layout.addWidget(self.start_btn)
        btn_layout.addWidget(self.pause_btn)
        btn_layout.addWidget(self.stop_btn)
        
        options_layout = QHBoxLayout()
        
        work_label = QLabel("Travail:")
        self.work_spin = QSpinBox()
        self.work_spin.setRange(1, 60)
        self.work_spin.setValue(25)
        
        break_label = QLabel("Pause:")
        self.break_spin = QSpinBox()
        self.break_spin.setRange(1, 30)
        self.break_spin.setValue(5)
        
        options_layout.addWidget(work_label)
        options_layout.addWidget(self.work_spin)
        options_layout.addWidget(break_label)
        options_layout.addWidget(self.break_spin)
        
        layout.addWidget(header)
        layout.addWidget(self.time_label)
        layout.addLayout(btn_layout)
        layout.addLayout(options_layout)
        
        self.pomodoro_timer = PomodoroTimer(self.user_id)
        self.pomodoro_timer.time_updated.connect(self.update_time_display)
        self.pomodoro_timer.session_completed.connect(self.session_completed)
        
        return card

    def create_tasks_card(self):
        card = QFrame()
        card.setObjectName("tasksCard")
        layout = QVBoxLayout(card)
        
        header = QLabel(" Gestion des Tâches")
        header.setObjectName("cardHeader")
        layout.addWidget(header)
        
        self.tabs = QTabWidget()
        
        self.management_tab = self.create_management_tab()
        self.view_tab = self.create_view_tab()
        self.stats_tab = self.create_stats_tab()
        
        self.tabs.addTab(self.management_tab, "Gestion")
        self.tabs.addTab(self.view_tab, "Liste")
        self.tabs.addTab(self.stats_tab, "Statistiques")
        
        layout.addWidget(self.tabs)
        return card

    def create_management_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        group_add = QGroupBox("Ajouter une nouvelle tâche")
        form_layout = QFormLayout(group_add)
        
        self.task_title_input = QLineEdit()
        self.task_title_input.setPlaceholderText("Titre de la tâche")
        self.task_desc_input = QTextEdit()
        self.task_desc_input.setPlaceholderText("Description")
        self.task_desc_input.setMaximumHeight(100)
        
        self.reminder_check = QCheckBox("Activer le rappel périodique")
        self.reminder_check.stateChanged.connect(self.toggle_reminder_fields)
        
        self.reminder_layout = QHBoxLayout()
        self.reminder_interval = QSpinBox()
        self.reminder_interval.setRange(1, 24)
        self.reminder_interval.setValue(2)
        self.reminder_interval.setSuffix(" heures")
        self.reminder_layout.addWidget(QLabel("Rappeler toutes les:"))
        self.reminder_layout.addWidget(self.reminder_interval)
        self.reminder_layout.addStretch()
        self.reminder_layout.setEnabled(False)
        
        add_btn = QPushButton("Ajouter la tâche")
        add_btn.clicked.connect(self.add_task)
        
        form_layout.addRow("Titre:", self.task_title_input)
        form_layout.addRow("Description:", self.task_desc_input)
        form_layout.addRow(self.reminder_check)
        form_layout.addRow(self.reminder_layout)
        form_layout.addRow(add_btn)
        
        layout.addWidget(group_add)
        layout.addStretch()
        
        return tab

    def create_view_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        filter_layout = QHBoxLayout()
        filter_btn_all = QPushButton("Toutes")
        filter_btn_pending = QPushButton("En cours")
        filter_btn_completed = QPushButton("Terminées")
        
        filter_btn_all.clicked.connect(lambda: self.filter_tasks("all"))
        filter_btn_pending.clicked.connect(lambda: self.filter_tasks("pending"))
        filter_btn_completed.clicked.connect(lambda: self.filter_tasks("completed"))
        
        filter_layout.addWidget(filter_btn_all)
        filter_layout.addWidget(filter_btn_pending)
        filter_layout.addWidget(filter_btn_completed)
        filter_layout.addStretch()
        
        self.tasks_list = QListWidget()
        self.tasks_list.setAlternatingRowColors(True)
        
        action_layout = QHBoxLayout()
        self.complete_btn = QPushButton("Marquer comme terminé")
        self.complete_btn.clicked.connect(self.mark_selected_task_completed)
        self.delete_btn = QPushButton("Supprimer")
        self.delete_btn.clicked.connect(self.delete_selected_task)
        
        action_layout.addWidget(self.complete_btn)
        action_layout.addWidget(self.delete_btn)
        action_layout.addStretch()
        
        layout.addLayout(filter_layout)
        layout.addWidget(self.tasks_list)
        layout.addLayout(action_layout)
        
        self.load_tasks_list()
        
        return tab

    def create_stats_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        info_label = QLabel("Statistiques de mes tâches")
        info_label.setAlignment(Qt.AlignCenter)
        info_label.setStyleSheet("font-size: 16px; font-weight: bold; margin-bottom: 15px;")
        layout.addWidget(info_label)
        
        refresh_btn = QPushButton("Actualiser")
        refresh_btn.setIcon(QIcon("icons/refresh.png"))
        refresh_btn.clicked.connect(self.update_stats)
        layout.addWidget(refresh_btn, alignment=Qt.AlignRight)
        
        self.stats_container = QWidget()
        self.stats_container.setLayout(QVBoxLayout())
        layout.addWidget(self.stats_container, stretch=1)
        
        self.update_stats()
        
        return tab

    def update_stats(self):
        for i in reversed(range(self.stats_container.layout().count())):
            widget = self.stats_container.layout().itemAt(i).widget()
            if widget is not None:
                widget.setParent(None)

        try:
            completion_data = self.task_manager.get_completion_stats(self.user_id)
            
            if not completion_data:
                no_data_label = QLabel("Aucune donnée statistique disponible")
                no_data_label.setAlignment(Qt.AlignCenter)
                self.stats_container.layout().addWidget(no_data_label)
                return

            df = pd.DataFrame(completion_data, columns=["completed"])
            df['status'] = df['completed'].apply(lambda x: 'Complétées' if x else 'Incomplètes')
            status_counts = df['status'].value_counts()

            fig, ax = plt.subplots(figsize=(8, 6))
            plt.subplots_adjust(top=0.85, bottom=0.15)
            
            # Personnalisation du camembert
            colors = ['#F44336','#4CAF50' ]
            explode = (0.05, 0)
            
            wedges, texts, autotexts = ax.pie(
                status_counts,
                autopct='%1.1f%%',
                startangle=90,
                colors=colors,
                explode=explode,
                shadow=True,
                textprops={'color': 'white', 'fontsize': 12}
            )
            
            ax.set_title("Répartition des tâches", pad=30, fontsize=14, y=1.05)
            ax.legend(wedges, status_counts.index,
                      title="Statut",
                      loc="center left",
                      bbox_to_anchor=(1, 0, 0.5, 1))
            
            plt.tight_layout()
            
            canvas = FigureCanvas(fig)
            self.stats_container.layout().addWidget(canvas)

        except Exception as e:
            error_label = QLabel(f"Erreur: {str(e)}")
            error_label.setStyleSheet("color: red;")
            self.stats_container.layout().addWidget(error_label)

    def toggle_reminder_fields(self, state):
        self.reminder_layout.setEnabled(state == Qt.Checked)

    def add_task(self):
        title = self.task_title_input.text().strip()
        if not title:
            QMessageBox.warning(self, "Erreur", "Le titre de la tâche est obligatoire")
            return
        
        description = self.task_desc_input.toPlainText().strip()
        has_reminder = self.reminder_check.isChecked()
        reminder_interval = self.reminder_interval.value() if has_reminder else 0
        
        task_id = self.task_manager.add_task(
            user_id=self.user_id,
            title=title,
            description=description,
            has_reminder=has_reminder,
            reminder_interval=reminder_interval
        )
        
        if task_id:
            if has_reminder:
                self.setup_reminder(task_id, title, reminder_interval)
            
            self.task_title_input.clear()
            self.task_desc_input.clear()
            self.reminder_check.setChecked(False)
            self.load_tasks_list()
            QMessageBox.information(self, "Succès", "Tâche ajoutée avec succès")
        else:
            QMessageBox.warning(self, "Erreur", "Impossible d'ajouter la tâche")

    def setup_reminder(self, task_id, title, interval_hours):
        timer = QTimer(self)
        timer.setInterval(interval_hours * 3600 * 1000)
        timer.timeout.connect(lambda: self.show_reminder(task_id, title))
        timer.start()
        self.reminders[task_id] = timer

    def show_reminder(self, task_id, title):
        reply = QMessageBox.information(
            self,
            "Rappel de tâche",
            f"Il est temps de : {title}",
            QMessageBox.Ok | QMessageBox.Ignore
        )
        
        if reply == QMessageBox.Ignore:
            if task_id in self.reminders:
                self.reminders[task_id].stop()
                del self.reminders[task_id]
                self.task_manager.update_reminder_status(task_id, False)

    def load_tasks_list(self, filter_type="all"):
        self.tasks_list.clear()
        tasks = self.task_manager.get_tasks_with_subtasks(self.user_id)

        for task in tasks:
            if filter_type == "pending" and task['completed']:
                continue
            if filter_type == "completed" and not task['completed']:
                continue

            item = QListWidgetItem()
            widget = QWidget()
            layout = QHBoxLayout()
            layout.setContentsMargins(10, 10, 10, 10)
            layout.setSpacing(15)

            checkbox = QCheckBox()
            checkbox.setChecked(task['completed'])
            checkbox.stateChanged.connect(lambda state, t=task: self.toggle_task_completion(t['id'], state))

            title_label = QLabel(task['title'])
            title_label.setWordWrap(True)
            if task['completed']:
                title_label.setStyleSheet("text-decoration: line-through; color: gray;")
            if task.get('description'):
                title_label.setToolTip(task['description'])

            layout.addWidget(checkbox)
            layout.addWidget(title_label, 1)
            layout.addStretch()

            widget.setLayout(layout)
            widget.setMinimumHeight(60)

            item.setSizeHint(widget.sizeHint())
            item.setData(Qt.UserRole, task['id'])

            self.tasks_list.addItem(item)
            self.tasks_list.setItemWidget(item, widget)
            widget.mousePressEvent = lambda event, i=item: self.tasks_list.setCurrentItem(i)

    def filter_tasks(self, filter_type):
        self.load_tasks_list(filter_type)

    def toggle_task_completion(self, task_id, state):
        if self.task_manager.toggle_task_completion(task_id):
            self.load_tasks_list()
        else:
            QMessageBox.warning(self, "Erreur", "Impossible de modifier la tâche")

    def mark_selected_task_completed(self):
        selected_items = self.tasks_list.selectedItems()
        if not selected_items:
            QMessageBox.warning(self, "Erreur", "Veuillez sélectionner une tâche")
            return
        
        for item in selected_items:
            task_id = item.data(Qt.UserRole)
            self.task_manager.toggle_task_completion(task_id, True)
        
        self.load_tasks_list()

    def delete_selected_task(self):
        selected_items = self.tasks_list.selectedItems()
        if not selected_items:
            QMessageBox.warning(self, "Erreur", "Veuillez sélectionner une tâche")
            return
        
        reply = QMessageBox.question(
            self,
            "Confirmer la suppression",
            "Voulez-vous vraiment supprimer cette tâche ?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            for item in selected_items:
                task_id = item.data(Qt.UserRole)
                if self.task_manager.delete_task(task_id):
                    if task_id in self.reminders:
                        self.reminders[task_id].stop()
                        del self.reminders[task_id]
            
            self.load_tasks_list()

    def update_time_display(self, time_str):
        self.time_label.setText(time_str)

    def session_completed(self):
        if self.pomodoro_timer.is_working:
            QMessageBox.information(self, "Session terminée", "Prenez une pause!")
        else:
            QMessageBox.information(self, "Pause terminée", "Retour au travail!")

    def start_pomodoro(self):
        duration = self.work_spin.value()
        self.pomodoro_timer.start(duration=duration)
        self.start_btn.setEnabled(False)
        self.pause_btn.setEnabled(True)
        self.stop_btn.setEnabled(True)

    def pause_pomodoro(self):
        if self.pomodoro_timer.is_running:
            self.pomodoro_timer.pause()
            self.pause_btn.setText("Reprendre")
        else:
            self.pomodoro_timer.resume()
            self.pause_btn.setText("Pause")

    def stop_pomodoro(self):
        self.pomodoro_timer.stop()
        self.time_label.setText(f"{self.work_spin.value():02d}:00")
        self.start_btn.setEnabled(True)
        self.pause_btn.setEnabled(False)
        self.stop_btn.setEnabled(False)
        self.pause_btn.setText("Pause")

    def logout(self):
        self.close()

    def setStyle(self):
        self.setStyleSheet("""
            QWidget {
                background-color: #F5F5F5;
                font-family: 'Segoe UI';
            }
            
            #leftColumn, #rightColumn {
                background-color: transparent;
            }
            
            #weatherCard, #tasksCard, #pomodoroCard {
                background-color: #FFFFFF;
                border-radius: 12px;
                padding: 20px;
                border: 1px solid #E0E0E0;
            }
            
            QLabel#cardHeader {
                font-size: 18px;
                font-weight: bold;
                color: #9C64FF;
                margin-bottom: 15px;
            }
            
            QLabel#tempLabel {
                font-size: 32px;
                font-weight: bold;
                color: #333333;
            }
            
            QLabel#conditionLabel {
                font-size: 16px;
                color: #666666;
            }
            
            QLabel#locationLabel {
                font-size: 16px;
                font-weight: bold;
                color: #444444;
                margin-bottom: 10px;
            }
            
            QLabel#timeLabel {
                font-size: 48px;
                font-weight: bold;
                color: #9C64FF;
                margin: 20px 0;
            }
            
            QListWidget {
                border: 1px solid #E0E0E0;
                border-radius: 5px;
                padding: 5px;
            }
            
            QListWidget::item {
                padding: 8px;
                border-bottom: 1px solid #E0E0E0;
            }
            
            QListWidget::item:hover {
                background-color: #F0F0F0;
            }
            
            QLineEdit {
                padding: 10px;
                border-radius: 8px;
                border: 1px solid #E0E0E0;
                font-size: 14px;
            }
            
            QPushButton {
                background-color: #9C64FF;
                color: white;
                padding: 10px 15px;
                border-radius: 8px;
                font-size: 14px;
                border: none;
                min-width: 80px;
            }
            
            QPushButton:hover {
                background-color: #7D4BFF;
            }
            
            QPushButton:pressed {
                background-color: #5D32D8;
            }
            
            QTabWidget::pane {
                border: none;
                margin-top: 5px;
            }
            
            QTabBar::tab {
                background: #F5F5F5;
                padding: 8px 12px;
                border-top-left-radius: 4px;
                border-top-right-radius: 4px;
                margin-right: 2px;
            }
            
            QTabBar::tab:selected {
                background: #FFFFFF;
                border-bottom: 2px solid #9C64FF;
            }
            
            QGroupBox {
                border: 1px solid #E0E0E0;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 15px;
            }
            
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 3px;
            }
            
            FigureCanvas {
                background-color: white;
                border-radius: 10px;
                border: 1px solid #E0E0E0;
                padding: 15px;
                margin: 10px;
            }
        """)

if __name__ == "__main__":
    import sys
    app = QApplication(sys.argv)
    
    window = DashboardWindow(user_id=1, username="TestUser")
    window.show()
    
    sys.exit(app.exec()) 