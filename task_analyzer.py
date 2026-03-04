from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QTabWidget
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import pandas as pd
from database import DatabaseManager

class taskAnalyzer(QWidget):
    def __init__(self, user_id, parent=None):
        super().__init__(parent)
        self.user_id = user_id
        self.db_manager = DatabaseManager() 
        self.setWindowTitle("Statistiques des Tâches")
        self.setGeometry(100, 100, 800, 600)
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        
 
        self.tabs = QTabWidget()
        
     
        tab1 = QWidget()
        self.setup_completion_tab(tab1)
        self.tabs.addTab(tab1, "Statut des Tâches")
        

        
        layout.addWidget(self.tabs)

    def setup_completion_tab(self, tab):
        layout = QVBoxLayout(tab)
        
       
        data = self.db_manager.get_task_stats_by_user(self.user_id)
        if not data:
            layout.addWidget(QLabel("Aucune donnée disponible"))
            return
        
       
        df = pd.DataFrame(data, columns=["completed"])
        df["status"] = df["completed"].apply(lambda x: "Fait" if x == 1 else "Non fait")
        stats = df["status"].value_counts()
        
       
        fig = Figure(figsize=(6, 4))
        canvas = FigureCanvas(fig)
        ax = fig.add_subplot(111)
        
        stats.plot(kind='pie', 
                 autopct='%1.1f%%', 
                 colors=["#4CAF50", "#F44336"],
                 startangle=90,
                 ax=ax)
        
        ax.set_title("Répartition des tâches (Fait/Non fait)", pad=20)
        ax.set_ylabel("")
        
        layout.addWidget(canvas)

    def setup_trends_tab(self, tab):
        layout = QVBoxLayout(tab)
        
       
        history = self.db_manager.get_task_history_by_user(self.user_id)
        if not history:
            layout.addWidget(QLabel("Aucune donnée historique disponible"))
            return
        
       
        df = pd.DataFrame(history, columns=["date", "completed"])
        df['date'] = pd.to_datetime(df['date'])
        df['day'] = df['date'].dt.date
        daily_stats = df.groupby(['day', 'completed']).size().unstack(fill_value=0)
        
        # Création du graphique
        fig = Figure(figsize=(8, 4))
        canvas = FigureCanvas(fig)
        ax = fig.add_subplot(111)
        
        daily_stats.plot(kind='line', 
                       marker='o',
                       color=['#F44336', '#4CAF50'],
                       ax=ax)
        
        ax.set_title("Évolution des tâches complétées")
        ax.set_xlabel("Date")
        ax.set_ylabel("Nombre de tâches")
        ax.grid(True)
        ax.legend(['Non faites', 'Faites'])
        
        layout.addWidget(canvas)