from dataclasses import dataclass

@dataclass
class User:
    email: str
    hashed_password: str
    user_id: int | None = None
    role: str = "client"
    registration_date: str | None = None
