from datetime import date
from database.database import DataBaseManager
from gui.boat_details_ui import Ui_Form
from gui.image_utils import set_label_image
from PyQt6.QtWidgets import QWidget, QCalendarWidget
from PyQt6.QtCore import pyqtSignal, QDate, Qt, QRect
from PyQt6.QtGui import QColor, QPainter, QPen, QBrush


class StyledCalendarWidget(QCalendarWidget):

    def __init__(self, parent=None):
        super().__init__(parent)
        self._booked_dates: set[date] = set()
        self.selectionChanged.connect(self.updateCells)  # type: ignore

    def set_booked_dates(self, booked_dates: set[date]):
        self._booked_dates = booked_dates
        self.updateCells()

    def paintCell(self, painter: QPainter, rect: QRect, cell_date: QDate):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        today = QDate.currentDate()
        is_past = cell_date < today
        is_selected = cell_date == self.selectedDate()
        is_booked = cell_date.toPyDate() in self._booked_dates
        is_current_month = cell_date.month() == self.monthShown()

        painter.fillRect(rect, QColor("#181a29"))
        cell_rect = rect.adjusted(3, 3, -3, -3)

        if is_past:
            painter.setPen(QColor("#43465c"))
        elif is_booked and is_selected:
            painter.setBrush(QBrush(QColor("#b52a2a")))
            painter.setPen(QPen(QColor("#89b4fa"), 2))
            painter.drawRoundedRect(cell_rect, 6, 6)
            font = painter.font()
            font.setBold(True)
            painter.setFont(font)
            painter.setPen(QColor("#ffffff"))
        elif is_selected:
            painter.setBrush(QBrush(QColor("#89b4fa")))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawRoundedRect(cell_rect, 6, 6)
            font = painter.font()
            font.setBold(True)
            painter.setFont(font)
            painter.setPen(QColor("#11111b"))
        elif is_booked:
            painter.setBrush(QBrush(QColor("#b52a2a")))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawRoundedRect(cell_rect, 6, 6)
            painter.setPen(QColor("#ffffff"))
        else:
            if cell_date == today:
                painter.setBrush(Qt.BrushStyle.NoBrush)
                painter.setPen(QPen(QColor("#89b4fa"), 1))
                painter.drawRoundedRect(cell_rect, 6, 6)
            painter.setPen(QColor("#e6e9ef") if is_current_month else QColor("#6c7086"))

        painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, str(cell_date.day()))
        painter.restore()



class BoatDetailsView(QWidget):

    go_back = pyqtSignal()

    def __init__(self):
        super().__init__()

        self.ui = Ui_Form()
        self.ui.setupUi(self)
        self._customize_ui()

        self._boat = None
        self._db = None
        self._user_id = None
        self._connect_signals()

    def _connect_signals(self):
        self.ui.btn_return.clicked.connect(self.go_back.emit) #type: ignore
        self.ui.reservations_calendar.selectionChanged.connect(self._update_selected_date_label) #type: ignore
        self.ui.btn_book_boat.clicked.connect(self._handle_reservation) #type: ignore

    def load_boat_data(self, boat_id: int, db : DataBaseManager):
        self._boat = db.get_boat_by_id(boat_id)
        self._db = db

        if not self._boat:
            return

        set_label_image(self.ui.boat_image_label, self._boat.picture, 280, 160)
        self.ui.boat_name_and_model.setText(f"{self._boat.name} ({self._boat.model})")
        self.ui.boat_price.setText(f"Cena: {self._boat.price_per_day} PLN / dzień")
        self.ui.label.setText(self._boat.description)
        self.ui.label.setWordWrap(True)

        self._update_selected_date_label()

        booked_dates = self._db.get_booked_dates_for_boat(self._boat.boat_id)
        self._mark_booked_dates(booked_dates)

    def _update_selected_date_label(self):
        selected_date = self.ui.reservations_calendar.selectedDate()

        formatted_date = selected_date.toString("dd.MM.yyyy")
        self.ui.lbl_selected_date.setText(f"Wybrany termin: {formatted_date}")

    def _handle_reservation(self):
        if not self._boat:
            return

        booked_dates = self._db.get_booked_dates_for_boat(self._boat.boat_id)
        selected_date = self.ui.reservations_calendar.selectedDate()
        formatted_selected_date = selected_date.toString('yyyy-MM-dd')

        booked_dates_list = [date_tuple[0] for date_tuple in booked_dates]

        if formatted_selected_date in booked_dates_list:
            print("Błąd: ten termin jest już zarezerwowany")
            return

        if not None:
            self._db.add_reservation(self._user_id, self._boat.boat_id, formatted_selected_date)
        else:
            return
        """ MIEJSCE NA BŁĄD KRYTYCZNY """
        self._mark_booked_dates(booked_dates)

    def set_current_user(self, user_id):
        self._user_id = user_id

    def _mark_booked_dates(self, booked_dates):
        booked_pydates: set[date] = set()

        for data_from, data_to in booked_dates:
            current = QDate.fromString(data_from, "yyyy-MM-dd")
            end = QDate.fromString(data_to, "yyyy-MM-dd")
            if not current.isValid():
                continue
            if not end.isValid() or end < current:
                end = current
            while current <= end:
                booked_pydates.add(current.toPyDate())
                current = current.addDays(1)

        self.ui.reservations_calendar.set_booked_dates(booked_pydates)

    def _customize_ui(self):
        old_calendar = self.ui.reservations_calendar
        styled_calendar = StyledCalendarWidget(parent=self)
        styled_calendar.setObjectName("reservations_calendar")
        self.ui.verticalLayout_4.replaceWidget(old_calendar, styled_calendar)
        old_calendar.setParent(None)
        old_calendar.deleteLater()
        self.ui.reservations_calendar = styled_calendar

        self.ui.reservations_calendar.setVerticalHeaderFormat(
            QCalendarWidget.VerticalHeaderFormat.NoVerticalHeader
        )
        self.ui.reservations_calendar.setMinimumDate(QDate.currentDate())
        self.ui.boat_price.setMinimumSize(0, 0)
        calendar_qss = """
            QCalendarWidget QWidget {
                alternate-background-color: #1e1f38;
                background-color: #181a29;
                color: #ffffff;
            }
            #qt_calendar_navigationbar {
                background-color: #252846;
                border-bottom: 1px solid #3d426b;
            }
            #qt_calendar_monthbutton, #qt_calendar_yearbutton {
                color: #ffffff;
                font-weight: bold;
                background-color: transparent;
                padding: 4px;
            }
            #qt_calendar_prevmonth, #qt_calendar_nextmonth {
                qproperty-icon: none;
                background-color: #79a9f5;
                color: #000000;
                min-width: 20px;
                max-height: 20px;
                border-radius: 4px;
            }
            QCalendarWidget QTableView {
                background-color: #181a29;
                gridline-color: transparent;
                outline: 0;
            }
        """
        self.ui.reservations_calendar.setStyleSheet(calendar_qss)
