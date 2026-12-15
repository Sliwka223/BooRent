from database.database import DataBaseManager
from gui.boat_card_widget import BoatCardWidget
from gui.boat_details_view import BoatDetailsView
from gui.user_reservation_view import UserReservationView
import logging
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QScrollArea, QStackedWidget

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

class DashBoardView(QWidget):

    VIEW_USER_RESERVATIONS = 2
    VIEW_DETAILS = 1
    VIEW_SCROLL_AREA = 0

    logout_successful = pyqtSignal()

    def __init__(self, db : DataBaseManager):
        super().__init__()

        self._db = db
        self._current_user_id = None

        self.main_layout = QHBoxLayout()
        self.main_layout.setContentsMargins(40, 40, 40, 40)
        self.main_layout.setSpacing(15)
        self.setLayout(self.main_layout)

        self._setup_ui()
        self._connect_signals()

        self._load_boats()
        
    def _setup_ui(self):

        self._setup_sidebar()
        self._setup_content_area()

        # 3. Dodanie sidebar oraz content do glownego ukladu w odpowiedniej kolejnosci
        self.main_layout.addLayout(self.sidebar_layout)
        self.main_layout.addWidget(self.content_stacked_widget)

    def _connect_signals(self):
        self.sidebar_btn_logout.clicked.connect(self._handle_logout) # type: ignore
        self.details_content.go_back.connect(lambda: self.content_stacked_widget.setCurrentIndex(self.VIEW_SCROLL_AREA)) # type: ignore
        self.sidebar_btn_boats.clicked.connect(lambda: self.content_stacked_widget.setCurrentIndex(self.VIEW_SCROLL_AREA)) #type: ignore
        self.sidebar_btn_reservations.clicked.connect(self._show_user_reservations) #type: ignore
    
    def _handle_logout(self):
        self.logout_successful.emit()
        logging.info("Wylogowano pomyslnie")

    def _load_boats(self):
        self._clear_scroll_area_boats()

        boats_data = self._db.get_all_boats()

        for boat in boats_data:
            single_card = BoatCardWidget(boat)
            single_card.details_clicked.connect(self._show_details) # type: ignore
            self.scroll_content_layout.addWidget(single_card)
            
    def _setup_sidebar(self):
        """Pasek boczny po lewej"""
        self.sidebar_layout = QVBoxLayout()
        self.sidebar_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        # Przyciski do paska bocznego
        self.sidebar_btn_reservations = QPushButton("Moje rezerwacje")
        self.sidebar_layout.addWidget(self.sidebar_btn_reservations)

        self.sidebar_btn_boats = QPushButton("Dostepne lodzie")
        self.sidebar_layout.addWidget(self.sidebar_btn_boats)

        self.sidebar_btn_logout = QPushButton("Wyloguj")
        self.sidebar_layout.addWidget(self.sidebar_btn_logout)

    def _setup_content_area(self):
        """Glowny obszar zawartosci po prawej do przewijania"""
        self.content_stacked_widget = QStackedWidget()

        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True) #dostosowuje sie do okna
        self.scroll_area.setStyleSheet("border: none")
        # pojemnik na karty
        self.scroll_content = QWidget()

        self.scroll_content_layout = QVBoxLayout(self.scroll_content)
        self.scroll_content_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        self.scroll_area.setWidget(self.scroll_content)

        self.details_content = BoatDetailsView()
        self.reservations_content = UserReservationView()

        self.content_stacked_widget.addWidget(self.scroll_area)
        self.content_stacked_widget.addWidget(self.details_content)
        self.content_stacked_widget.addWidget(self.reservations_content)

    def _show_details(self, boat_id: int):
        self.details_content.load_boat_data(boat_id, self._db)
        self.details_content.set_current_user(self._current_user_id)
        self.content_stacked_widget.setCurrentIndex(self.VIEW_DETAILS)

    def _show_user_reservations(self):
        self.reservations_content.load_reservation_data(self._db, self._current_user_id)
        self.content_stacked_widget.setCurrentIndex(self.VIEW_USER_RESERVATIONS)

    def _clear_scroll_area_boats(self):
        while self.scroll_content_layout.count():
            item = self.scroll_content_layout.takeAt(0)
            if item is not None:
                widget = item.widget()
                if widget is not None:
                    widget.deleteLater()
    
    def set_current_user(self, user_id: int):
        self._current_user_id = user_id
