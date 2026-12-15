import logging
from models.user import User
from PyQt6.QtWidgets import QVBoxLayout, QHBoxLayout, QWidget, QPushButton, QLineEdit, QLabel
from PyQt6.QtCore import Qt, pyqtSignal
from database.database import DataBaseManager

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

class RegistrationView(QWidget):

    register_successful_or_back = pyqtSignal()

    def __init__(self, db : DataBaseManager):
        super().__init__()

        self._db = db

        self.main_layout = QVBoxLayout()
        self.main_layout.setContentsMargins(40, 40, 40, 40)
        self.main_layout.setSpacing(15)
        self.setLayout(self.main_layout)

        self._setup_ui()
        self._connect_signals()

    def _setup_ui(self):

        # 1. Tytul
        self.title_label = QLabel("Rejestracja")
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.main_layout.addWidget(self.title_label)

        # 2. Wprowadz email
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("Wprowadz email...")
        self.main_layout.addWidget(self.email_input)

        # 3. Wprowadz haslo
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Wprowadz haslo...")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.main_layout.addWidget(self.password_input)

        # 4. Wprowadz haslo ponownie
        self.repeat_password_input = QLineEdit()
        self.repeat_password_input.setPlaceholderText("Wprowadz haslo ponownie...")
        self.repeat_password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.main_layout.addWidget(self.repeat_password_input)

        # 5. Dodawanie guzikow
        self.buttons_layout = QHBoxLayout()
        self.btn_register = QPushButton("Zarejestruj")
        self.btn_return = QPushButton("Powroc do logowania")

        self.buttons_layout.addWidget(self.btn_register)
        self.buttons_layout.addWidget(self.btn_return)
        self.main_layout.addLayout(self.buttons_layout)

        # 6. Tekst zaleznie od wyniku
        self.reg_attempt_label = QLabel()
        self.reg_attempt_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.main_layout.addWidget(self.reg_attempt_label)

    def _connect_signals(self):
        self.btn_return.clicked.connect(self._handle_return_to_login) # type: ignore
        self.btn_register.clicked.connect(self._handle_register) # type: ignore
        self.email_input.returnPressed.connect(self._handle_register) # type: ignore
        self.password_input.returnPressed.connect(self._handle_register) # type: ignore
        self.repeat_password_input.returnPressed.connect(self._handle_register) # type: ignore

    def _handle_return_to_login(self):
        self.register_successful_or_back.emit()
        self._reset_form()
        logging.info("Powrót do okna logowania")

    def _handle_register(self):

        entered_email = self.email_input.text()
        entered_password = self.password_input.text()
        entered_repeat_password = self.repeat_password_input.text()

        if self._has_empty_inputs(entered_email, entered_password, entered_repeat_password):
            return

        if not self._matching_passwords(entered_password, entered_repeat_password):
            return

        if self._existing_user(entered_email):
            return

        self._create_user(entered_email, entered_password)
        self._reset_form()

    def _has_empty_inputs(self, entered_email: str, entered_password: str, entered_repeat_password: str):
        if not entered_email or not entered_password or not entered_repeat_password:
            self.reg_attempt_label.setText("Uzupelnij wszystkie pola")
            self.reg_attempt_label.setStyleSheet("color: red;")
            return True
        return False

    def _existing_user(self, entered_email: str):
        found_user = self._db.get_user_by_email(entered_email)

        if found_user:
            self.reg_attempt_label.setText("Email jest juz zajety")
            self.reg_attempt_label.setStyleSheet("color: red;")
            return True
        return False

    def _matching_passwords(self, entered_password: str, entered_repeat_password: str):
        if entered_password == entered_repeat_password:
            return True
        self.reg_attempt_label.setText("Hasla nie sa takie same")
        self.reg_attempt_label.setStyleSheet("color: red;")
        logging.info("Hasla nie sa takie same")
        self.password_input.clear()
        self.repeat_password_input.clear()
        return False

    def _create_user(self, entered_email: str, entered_password: str):
        new_user = User(entered_email, entered_password)
        self._db.create_user(new_user)
        self.reg_attempt_label.setText("Konto zalozone poprawnie")
        self.reg_attempt_label.setStyleSheet("color: green")

    def _reset_form(self):
        self.email_input.clear()
        self.password_input.clear()
        self.repeat_password_input.clear()
