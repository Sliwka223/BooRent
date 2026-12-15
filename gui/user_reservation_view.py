from database.database import DataBaseManager
from PyQt6.QtWidgets import QWidget, QScrollArea, QVBoxLayout
from PyQt6.QtCore import Qt
from gui.reservation_card_widget import ReservationCardWidget

class UserReservationView(QWidget):
    def __init__(self):
        super().__init__()

        self._db = None
        self._user = None

        self._setup_ui()

    def _setup_ui(self):
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setStyleSheet("border: none")

        self.scroll_content = QWidget()

        self.scroll_content_layout = QVBoxLayout(self.scroll_content)
        self.scroll_content_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        self.scroll_area.setWidget(self.scroll_content)

        self.main_layout = QVBoxLayout()
        self.main_layout.addWidget(self.scroll_area)
        self.setLayout(self.main_layout)

    def load_reservation_data(self, db: DataBaseManager, user_id: int):
        self.clear_scroll_area_boats()

        self._reservations = db.get_reservations_by_id(user_id)
        self._db = db

        if not self._reservations:
            return

        for reservation in self._reservations:
            single_reservation = ReservationCardWidget(reservation)
            self.scroll_content_layout.addWidget(single_reservation)

    def clear_scroll_area_boats(self):
        while self.scroll_content_layout.count():
            item = self.scroll_content_layout.takeAt(0)
            if item is not None:
                widget = item.widget()
                if widget is not None:
                    widget.deleteLater()



