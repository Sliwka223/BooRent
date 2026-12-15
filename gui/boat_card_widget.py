from gui.image_utils import set_label_image
from models.boat import Boat
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton
from PyQt6.QtCore import pyqtSignal

class BoatCardWidget(QWidget):

    details_clicked = pyqtSignal(int)

    def __init__(self, boat: Boat):
        super().__init__()

        self._boat = boat

        self.card_layout = QHBoxLayout()
        self.setLayout(self.card_layout)

        self._setup_ui()

    def _setup_ui(self):
        self.card_layout.setSpacing(12)

        # Obrazek lodzi
        self.label_image = QLabel()
        self.label_image.setFixedSize(120, 80)
        set_label_image(self.label_image, self._boat.picture, 120, 80)

        # Czesc tekstowa
        text_layout = QVBoxLayout()

        label_name = QLabel(f"<b>{self._boat.name}</b> ({self._boat.model})")
        label_price = QLabel(f"Cena za dzień: {self._boat.price_per_day} PLN")

        text_layout.addWidget(label_name)
        text_layout.addWidget(label_price)

        #Guzik
        self.btn_details = QPushButton("Szczegóły")
        self.btn_details.clicked.connect(lambda: self.details_clicked.emit(self._boat.boat_id)) # type: ignore


        # Skladanie i oddzielenie tekstu od guziku
        self.card_layout.addWidget(self.label_image)
        self.card_layout.addLayout(text_layout)
        self.card_layout.addStretch()
        self.card_layout.addWidget(self.btn_details)

        self.setStyleSheet("""
            BoatCardWidget {
                background-color: #313244;
                border-radius: 8px;
                border: 1px solid #45475a;
                margin-bottom: 5px;
                }
            QLabel { color: #cdd6f4; }
        """)
