from gui.image_utils import set_label_image
from gui.reservation_card_ui import Ui_Reservation_widget
from models.reservation import Reservation
from PyQt6.QtWidgets import QWidget



class ReservationCardWidget(QWidget):
    def __init__(self, reservation: Reservation):
        super().__init__()

        self.ui = Ui_Reservation_widget()
        self.ui.setupUi(self)
        self.ui.horizontalLayout.setSpacing(12)
        self.ui.horizontalLayout.addStretch()

        self.ui.picture_label.setFixedSize(120, 80)
        set_label_image(self.ui.picture_label, reservation.boat_picture, 120, 80)
        self.ui.boat_name_lbl.setText(f"{reservation.boat_name} ({reservation.boat_model})")

        if reservation.date_from == reservation.date_to:
            date_text = f"📅 Termin: {reservation.date_from}"
        else:
            date_text = f"📅 Termin: {reservation.date_from} do {reservation.date_to}"
        self.ui.reservation_date_lbl.setText(date_text)

        if reservation.status == 'active':
            self.ui.status_lbl.setText("Status: Aktywna")
            self.ui.status_lbl.setStyleSheet("color: #4CAF50; font-weight: bold;") # Zielony
        elif reservation.status == 'cancelled':
            self.ui.status_lbl.setText("Status: Anulowana")
            self.ui.status_lbl.setStyleSheet("color: #F44336; font-weight: bold;") # Czerwony
        elif reservation.status == 'pending':
            self.ui.status_lbl.setText("Status: Oczekująca")
            self.ui.status_lbl.setStyleSheet("color: #FFC107; font-weight: bold;") # Żółty
        else:
            self.ui.status_lbl.setText(f"Status: {reservation.status}")

        self.setStyleSheet("""
            ReservationCardWidget {
                background-color: #1e1f38;
                border-radius: 8px;
                border: 1px solid #3d426b;
            }
        """)

