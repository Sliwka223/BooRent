from dataclasses import dataclass

@dataclass
class Reservation:
    boat_name: str
    boat_model: str
    date_from: str
    date_to: str
    status: str
    boat_picture: str = ""

