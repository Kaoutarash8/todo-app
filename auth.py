from PySide6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, 
    QLabel, QLineEdit, QPushButton, QMessageBox, QFrame
)
from PySide6.QtGui import QPixmap, QIcon, QFont
from PySide6.QtCore import Qt, QSize
import hashlib
import sys
from database import DatabaseManager

class AuthWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.db_manager = DatabaseManager()  
        self.setWindowTitle("TODO- Connexion")
        self.setWindowIcon(QIcon("icons/cloud.png"))
        self.setFixedSize(800, 600)
        self.setup_ui()
        self.setStyle()
        self.db_manager.init_db()  

    def setup_ui(self):
        # Layout principal
        self.main_layout = QVBoxLayout()
        self.main_layout.setContentsMargins(40, 40, 40, 40)
        self.main_layout.setSpacing(25)
        self.main_layout.addStretch()

        # Logo
        self.logo_label = QLabel()
        pixmap = QPixmap("icons/weather-icon.png").scaled(100, 100, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.logo_label.setPixmap(pixmap)
        self.logo_label.setAlignment(Qt.AlignCenter)

        # Titre
        self.title_label = QLabel("TODO")
        self.title_label.setObjectName("titleLabel")
        self.title_label.setAlignment(Qt.AlignCenter)
        font = QFont()
        font.setFamily("Arial")
        font.setPointSize(22)
        font.setWeight(QFont.Weight.Bold)
        self.title_label.setFont(font)

        # Carte d'authentification
        self.auth_card = QFrame()
        self.auth_card.setObjectName("authCard")
        self.card_layout = QVBoxLayout(self.auth_card)
        self.card_layout.setSpacing(20)

        # Stack pour login/signup
        self.auth_stack = QWidget()
        self.stack_layout = QVBoxLayout(self.auth_stack)
        self.stack_layout.setSpacing(15)

        # Formulaires
        self.login_form = self.create_login_form()
        self.signup_form = self.create_signup_form()

        self.stack_layout.addWidget(self.login_form)
        self.stack_layout.addWidget(self.signup_form)
        self.signup_form.hide()

        # Bouton de bascule
        self.toggle_auth_btn = QPushButton("Créer un compte")
        self.toggle_auth_btn.setFlat(True)
        self.toggle_auth_btn.clicked.connect(self.toggle_auth_mode)

        self.card_layout.addWidget(self.auth_stack)
        self.card_layout.addWidget(self.toggle_auth_btn)

        # Assemblage final
        self.main_layout.addWidget(self.logo_label, alignment=Qt.AlignTop)
        self.main_layout.addWidget(self.title_label)
        self.main_layout.addWidget(self.auth_card)
        self.setLayout(self.main_layout)

    def create_login_form(self):
        form = QFrame()
        layout = QVBoxLayout(form)
        layout.setSpacing(20)
        layout.setContentsMargins(0, 0, 0, 0)

        self.login_username = self.create_input_field("Nom d'utilisateur")
        self.login_password = self.create_input_field("Mot de passe", is_password=True)
        
        login_btn = QPushButton("Se connecter")
        login_btn.clicked.connect(self.handle_login)
        login_btn.setObjectName("primaryBtn")

        layout.addWidget(self.login_username)
        layout.addWidget(self.login_password)
        layout.addWidget(login_btn)
        return form

    def create_signup_form(self):
        form = QFrame()
        layout = QVBoxLayout(form)
        layout.setSpacing(20)
        layout.setContentsMargins(0, 0, 0, 0)

        self.signup_username = self.create_input_field("Nom d'utilisateur")
        self.signup_email = self.create_input_field("Email")
        self.signup_password = self.create_input_field("Mot de passe", is_password=True)
        self.signup_confirm = self.create_input_field("Confirmer le mot de passe", is_password=True)
        
        signup_btn = QPushButton("S'inscrire")
        signup_btn.clicked.connect(self.handle_signup)
        signup_btn.setObjectName("primaryBtn")

        layout.addWidget(self.signup_username)
        layout.addWidget(self.signup_email)
        layout.addWidget(self.signup_password)
        layout.addWidget(self.signup_confirm)
        layout.addWidget(signup_btn)
        return form

    def create_input_field(self, placeholder, is_password=False):
        frame = QFrame()
        frame.setObjectName("inputFrame")
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(0, 0, 0, 0)
        
        field = QLineEdit()
        field.setPlaceholderText(placeholder)
        if is_password:
            field.setEchoMode(QLineEdit.Password)
        
        layout.addWidget(field)
        return frame

    def setStyle(self):
        self.setStyleSheet("""
            QWidget {
                background-color: #FFFFFF;
                font-family: 'Segoe UI';
            }
            
            #authCard {
                background-color: #F5F0FF;
                border-radius: 15px;
                padding: 30px;
                border: 2px solid #D9C7FF;
                box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
            }
            
            #titleLabel {
                color: #9C64FF;
                font-family: 'Arial';
                font-size: 22px;
                font-weight: bold;
            }
            
            #inputFrame {
                background-color: #FFFFFF;
                border-radius: 10px;
                border: 1px solid #D9C7FF;
                padding: 5px;
            }
            
            QLineEdit {
                border: none;
                padding: 8px;
                font-size: 14px;
                background: transparent;
            }
            
            #primaryBtn {
                background-color: #B388FF;
                color: white;
                padding: 12px;
                border-radius: 10px;
                font-size: 14px;
                font-weight: bold;
                border: none;
            }
            
            #primaryBtn:hover {
                background-color: #9C64FF;
            }
            
            QPushButton[flat="true"] {
                background: transparent;
                color: #B388FF;
                text-decoration: underline;
                padding: 5px;
            }
            
            QPushButton[flat="true"]:hover {
                color: #9C64FF;
            }
        """)

    def toggle_auth_mode(self):
        if self.login_form.isVisible():
            self.login_form.hide()
            self.signup_form.show()
            self.toggle_auth_btn.setText("Déjà un compte? Se connecter")
            self.setWindowTitle("TODO- Inscription")
        else:
            self.login_form.show()
            self.signup_form.hide()
            self.toggle_auth_btn.setText("Créer un compte")
            self.setWindowTitle("Assistant Météo - Connexion")

    def hash_password(self, password):
        return hashlib.sha256(password.encode()).hexdigest()

    def handle_login(self):
        username = self.login_username.findChild(QLineEdit).text().strip()
        password = self.login_password.findChild(QLineEdit).text().strip()

        if not username or not password:
            QMessageBox.warning(self, "Erreur", "Veuillez remplir tous les champs")
            return

        password_hash = self.hash_password(password)
        user = self.db_manager.verify_user(username, password_hash)

        if user:
            self.open_dashboard(user[0], user[1])
        else:
            QMessageBox.critical(self, "Erreur", "Identifiants incorrects")

    def handle_signup(self):
        username = self.signup_username.findChild(QLineEdit).text().strip()
        email = self.signup_email.findChild(QLineEdit).text().strip()
        password = self.signup_password.findChild(QLineEdit).text().strip()
        confirm = self.signup_confirm.findChild(QLineEdit).text().strip()

        if not all([username, email, password, confirm]):
            QMessageBox.warning(self, "Erreur", "Veuillez remplir tous les champs")
            return

        if password != confirm:
            QMessageBox.warning(self, "Erreur", "Les mots de passe ne correspondent pas")
            return

        if self.db_manager.user_exists(username, email):
            QMessageBox.warning(self, "Erreur", "Nom d'utilisateur ou email déjà utilisé")
            return

        password_hash = self.hash_password(password)
        if self.db_manager.create_user(username, email, password_hash):
            QMessageBox.information(self, "Succès", "Compte créé avec succès!")
            self.toggle_auth_mode()
            self.login_username.findChild(QLineEdit).setText(username)
            self.login_password.findChild(QLineEdit).setText(password)
        else:
            QMessageBox.critical(self, "Erreur", "Une erreur est survenue lors de la création du compte")

    def open_dashboard(self, user_id, username):
        from dashboard import DashboardWindow
        self.dashboard = DashboardWindow(user_id, username)
        self.dashboard.show()
        self.close()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = AuthWindow()
    window.show()
    sys.exit(app.exec())