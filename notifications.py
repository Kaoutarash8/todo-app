from PySide6.QtWidgets import QSystemTrayIcon
from PySide6.QtGui import QIcon

class SimpleNotifier:
    def __init__(self):
        self.tray = QSystemTrayIcon(QIcon("icons/notification.png"))
        self.tray.show()
    
    def show(self, title, message):
        self.tray.showMessage(title, message)