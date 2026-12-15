from database.database import DataBaseManager
from gui.main_window import MainWindow
import logging
from models.user import User
from models.boat import Boat
from pathlib import Path
from PyQt6.QtWidgets import QApplication
import sys

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

def create_admin(db : DataBaseManager):
    admin = db.get_user_by_email("admin@boorent.pl")
    if admin:
        logging.info("Admin juz istnieje")
        return
    new_admin = User(
        email="admin@boorent.pl",
        hashed_password="admin",
        role="admin"
    )
    db.create_user(new_admin)
    logging.info("Stworzono nowego admina")
    
def main():

    db = DataBaseManager()
    db.connect()
    db.create_tables()

    # Główny proces aplikacji
    aplikacja = QApplication(sys.argv)
    # Stylizacja całej aplikacji (QSS)
    aplikacja.setStyleSheet("""
        QWidget {
            background-color: #1e1e2e;
            color: #cdd6f4;
            font-family: 'Segoe UI', Arial, sans-serif;
            font-size: 14px;
        }
        QLineEdit {
            background-color: #313244;
            border: 1px solid #45475a;
            border-radius: 6px;
            padding: 8px;
            color: #cdd6f4;
        }
        QLineEdit:focus {
            border: 1px solid #89b4fa;
        }
        QPushButton {
            background-color: #89b4fa;
            color: #11111b;
            border: none;
            border-radius: 6px;
            padding: 10px;
            font-weight: bold;
        }
        QPushButton:hover {
            background-color: #b4befe;
        }
        QPushButton:pressed {
            background-color: #74c7ec;
        }
    """)

    # ZASIEWANIE BAZY LODKAMI
    if not db.get_all_boats():
        db.add_boat(Boat("Błękitna Strzała", "Motorówka", "Yamaha 242X", 450.0, 1, "Szybka i wściekła", "obrazek1.png"))
        db.add_boat(Boat("Spokojna Fala", "Żaglówka", "Antila 24", 250.0, 1, "Idealna na weekend", "obrazek2.png"))
        db.add_boat(Boat("Kaczuszka", "Rower wodny", "Standard", 50.0, 0, "Dla całej rodziny", "obrazek3.png"))
    
    create_admin(db)
    okno = MainWindow(db)
    okno.show()

    exit_code = aplikacja.exec()
    db.close()
    sys.exit(exit_code)

if __name__ == "__main__":
    main()


