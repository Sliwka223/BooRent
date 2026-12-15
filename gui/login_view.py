from database.database import DataBaseManager
import logging
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton
from PyQt6.QtCore import Qt, pyqtSignal
from werkzeug.security import check_password_hash 

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

class LoginView(QWidget):

    login_successful = pyqtSignal(int)
    go_to_registration = pyqtSignal()

    def __init__(self, db : DataBaseManager):
        super().__init__()

        self._db = db

        # Ustawienia okna
        self.main_layout = QVBoxLayout()
        self.main_layout.setContentsMargins(40, 40, 40, 40)
        self.main_layout.setSpacing(15)
        self.setLayout(self.main_layout)

        self._setup_ui()
        self._connect_signals()

    def _setup_ui(self):

        self.title_label = QLabel("Logowanie")
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter) # Wyśrodkowanie
        self.main_layout.addWidget(self.title_label)  # Dodawanie tytułu do układu

        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("Wprowadz email...")
        self.main_layout.addWidget(self.email_input)

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Wprowadz haslo...")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.main_layout.addWidget(self.password_input)

        self.buttons_bar = QHBoxLayout()
        self.btn_login = QPushButton("Zaloguj")
        self.btn_go_to_register = QPushButton("Zarejestruj sie")

        self.buttons_bar.addWidget(self.btn_login)
        self.buttons_bar.addWidget(self.btn_go_to_register)
        self.main_layout.addLayout(self.buttons_bar)

        self.login_attempt_label = QLabel()
        self.login_attempt_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.main_layout.addWidget(self.login_attempt_label)

    def _connect_signals(self):
        self.btn_login.clicked.connect(self._handle_login) # type: ignore
        self.btn_go_to_register.clicked.connect(self._handle_go_to_register) # type: ignore
        self.password_input.returnPressed.connect(self._handle_login) # type: ignore
        self.email_input.returnPressed.connect(self._handle_login) # type: ignore

    def _handle_login(self):
        entered_email = self.email_input.text()
        entered_password = self.password_input.text()

        if not entered_email or not entered_password:
            self.login_attempt_label.setText("Wypełnij wszystkie pola!")
            self.login_attempt_label.setStyleSheet("color: red;")
            return
        
        found_user = self._db.get_user_by_email(entered_email)

        if not found_user:
            self.login_attempt_label.setText("Nie znaleziono adresu email")
            self.login_attempt_label.setStyleSheet("color: red;")
            self.clear_password_only()
            logging.warning("Nie znaleziono uzytkownika")
            return

        if not check_password_hash(found_user.hashed_password, entered_password):
            self.login_attempt_label.setText("Niepoprawne haslo")
            self.login_attempt_label.setStyleSheet("color: red;")
            self.clear_password_only()
            logging.warning("Niepoprawne haslo")
            return

        self.login_attempt_label.setText("Zalogowano pomyslnie")
        self.login_attempt_label.setStyleSheet("color: green;")
        self.reset_form()
        self.login_successful.emit(found_user.user_id)
        logging.info("Zalogowano pomyslnie")

    def _handle_go_to_register(self):
        self.go_to_registration.emit()
        self.reset_form()
        logging.info("Przejscie do rejestracji oraz zresetowanie formularza")

    def clear_password_only(self):
        self.password_input.clear()
        self.password_input.setFocus()

    def reset_form(self):
        self.password_input.clear()
        self.login_attempt_label.setText("")
        self.email_input.clear()


