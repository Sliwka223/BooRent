from dataclasses import dataclass

@dataclass
class Boat:
    name: str
    category: str
    model: str
    price_per_day: float
    requires_license: int
    description: str = ""
    picture: str = "obrazek1.png"
    is_available: int = 1
    boat_id: int | None = None

