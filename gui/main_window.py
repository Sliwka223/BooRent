from database.database import DataBaseManager
from gui.dashboard_view import DashBoardView
from gui.login_view import LoginView
from gui.registration_view import RegistrationView
import logging
from PyQt6.QtWidgets import QMainWindow, QStackedWidget

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

class MainWindow(QMainWindow):

    VIEW_LOGIN = 0
    VIEW_DASHBOARD = 1
    VIEW_REGISTER = 2

    def __init__(self, db : DataBaseManager):
        super().__init__()

        self._db = db
        self._current_user_id = None

        db.archive_past_reservations()

        self.setWindowTitle("BooRent - Wypozyczalnia lodzi")
        self.resize(800, 600)

        # Głowny stos widgetów
        self.main_stacked_widget = QStackedWidget()
        # Ustawienie jako centraly punkt glownej ramki
        self.setCentralWidget(self.main_stacked_widget)
        # Inicjalizacja widokow
        self._initialize_views()
        # Dodanie widoku logowania do stosu
        self._add_widgets_to_stack()
        # Laczenie sygnalow do metod
        self._connect_signals()
        # Ustawienie widoku logowania jako aktywny (indeks 0 to pierwszy dodany element)
        self.main_stacked_widget.setCurrentIndex(0)

    def _initialize_views(self):
        self.login_view = LoginView(self._db)
        self.dashboard_view = DashBoardView(self._db)
        self.registration_view = RegistrationView(self._db)

    def _add_widgets_to_stack(self):
        self.main_stacked_widget.addWidget(self.login_view)
        self.main_stacked_widget.addWidget(self.dashboard_view)
        self.main_stacked_widget.addWidget(self.registration_view)

    def _connect_signals(self):
        # GUZIKI W OKNIE LOGOWANIA
        self.login_view.login_successful.connect(self.switch_to_dashboard) #type: ignore
        self.login_view.go_to_registration.connect(lambda: self.main_stacked_widget.setCurrentIndex(self.VIEW_REGISTER)) # type: ignore
        # GUZIKI W OKNIE GLOWNYM
        self.dashboard_view.logout_successful.connect(lambda: self.main_stacked_widget.setCurrentIndex(self.VIEW_LOGIN)) # type: ignore
        # GUZIKI W OKNIE REJESTRACJI
        self.registration_view.register_successful_or_back.connect(lambda: self.main_stacked_widget.setCurrentIndex(self.VIEW_LOGIN)) # type: ignore

    def switch_to_dashboard(self, user_id: int):
        self._current_user_id = user_id
        print(f"Sesja rozpoczęta dla {self._current_user_id}")
        self.dashboard_view.set_current_user(user_id)
        self.main_stacked_widget.setCurrentIndex(self.VIEW_DASHBOARD)
