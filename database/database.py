from datetime import date
from models.boat import Boat
from models.reservation import Reservation
from models.user import User
import logging
import sqlite3
from typing import Any
from werkzeug.security import generate_password_hash


logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

class DataBaseManager:
    # Zarzadzanie baza danych
    def __init__(self, db_name: str = "boat_rental.db"):
        self._db_name = db_name
        self._connection = None

    def connect(self):
        # Nawiazywanie polaczenia bazy danych
        try:
            self._connection = sqlite3.connect(self._db_name)
            # Zezwala na połączenie z obcymi kluczami (domyślnie jest wyłączone)
            self._connection.execute("PRAGMA foreign_keys = 1")
            logging.info(f"Udało się połączyć z bazą {self._db_name}")

        except sqlite3.Error as e:
            logging.error(f"Błąd połączenia z bazą {e}")

    def close(self):
        # Zamyka polaczenie z baza danych
        if self._connection:
            self._connection.close()
            logging.info("Zamknięto połączenie z bazą")

    def create_tables(self):
        # Utworzenie tabel
        if not self._connection:
            logging.warning("Brak połączenia z bazą.")
            return

        cursor = self._connection.cursor()

        query_users_table = """
        CREATE TABLE IF NOT EXISTS Uzytkownicy(
            ID INTEGER PRIMARY KEY AUTOINCREMENT,
            Rola TEXT NOT NULL,
            Email TEXT UNIQUE NOT NULL,
            Zhaszowane_haslo TEXT NOT NULL,
            Data_rejestracji TEXT DEFAULT CURRENT_TIMESTAMP
            );
        """
        cursor.execute(query_users_table)

        query_boats_table = """
        CREATE TABLE IF NOT EXISTS Lodzie(
            ID INTEGER PRIMARY KEY AUTOINCREMENT,
            Nazwa TEXT NOT NULL,
            Typ TEXT NOT NULL,
            Model TEXT NOT NULL,
            Cena_za_dzien REAL NOT NULL,
            Patent INTEGER NOT NULL DEFAULT 1,
            Czy_dostepna INTEGER NOT NULL DEFAULT 1,
            Opis TEXT,
            Obrazek TEXT
        );
        """
        cursor.execute(query_boats_table)

        query_reservations_table = """
        CREATE TABLE IF NOT EXISTS Rezerwacje(
            ID INTEGER PRIMARY KEY AUTOINCREMENT,
            ID_klienta INTEGER NOT NULL,
            ID_lodzi INTEGER NOT NULL,
            Data_od TEXT NOT NULL,
            Data_do TEXT NOT NULL,
            Status TEXT DEFAULT 'active',
            FOREIGN KEY (ID_lodzi) REFERENCES Lodzie(ID),
            FOREIGN KEY (ID_klienta) REFERENCES Uzytkownicy(ID),
            CHECK (Data_do >= Data_od)
        );
        """

        cursor.execute(query_reservations_table)

        self._connection.commit()
        logging.info("Tabele zostały utworzone (albo istniały)")

    def create_user(self, user: User) -> bool:

        if not self._connection:
            logging.error(f"Brak połączenia z bazą {self._db_name}")
            return False

        cursor = self._connection.cursor()

        secured_passowrd = generate_password_hash(user.hashed_password)

        query = """
        INSERT INTO Uzytkownicy (Rola, Email, Zhaszowane_haslo)
        VALUES (?, ?, ?)
        """
        values = (user.role, user.email, secured_passowrd)

        try:
            cursor.execute(query, values)
            self._connection.commit()
            logging.info(f"Użytkownik {user.email} został dodany do tabeli.")
            return True
        except sqlite3.IntegrityError:
            logging.error(f"Użytkownik o emailu {user.email} już istnieje")
            return False

    def get_user_by_email(self, email: str) -> User | None:

        if not self._connection:
            logging.error(f"Brak połączenia z bazą danych {self._db_name}")
            return None

        cursor = self._connection.cursor()

        query = """
        SELECT ID, Rola, Email, Zhaszowane_haslo, Data_rejestracji FROM Uzytkownicy WHERE Email = ?
        """
        cursor.execute(query, (email,))
        row = cursor.fetchone()

        if not row:
            logging.info(f"Brak użytkownika o emailu {email}")
            return None

        return User(
            user_id=row[0], 
            role=row[1], 
            email=row[2], 
            hashed_password=row[3], 
            registration_date=row[4]
            )

    def add_boat(self, boat: Boat) -> bool:

        if not self._connection:
            logging.error("Brak połączenia z bazą danych")
            return False

        cursor = self._connection.cursor()

        query = """
        INSERT INTO Lodzie (Nazwa, Typ, Model, Cena_za_dzien, Patent, Opis, Czy_dostepna, Obrazek)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """

        values = (boat.name, boat.category, boat.model, boat.price_per_day, boat.requires_license, boat.description, boat.is_available, boat.picture)

        try:
            cursor.execute(query, values)
            self._connection.commit()
            logging.info(f"Dodano {boat.name} do bazy danych {self._db_name}")
            return True
        except sqlite3.IntegrityError as e:
            logging.error(f"Błąd SqLite: {e}")
            return False

    def get_all_boats(self) -> list[Boat]:

        if not self._connection:
            logging.error("Brak połączenia z bazą")
            return []

        cursor = self._connection.cursor()
        query = """
        SELECT ID, Nazwa, Typ, Model, Cena_za_dzien, Patent, Opis, Czy_dostepna, Obrazek FROM Lodzie
        """
        cursor.execute(query)
        rows = cursor.fetchall()

        boats_list: list[Boat] = []

        for row in rows:
            boat = Boat(
                boat_id = row[0],
                name = row[1],
                category = row[2],
                model = row[3],
                price_per_day = row[4],
                requires_license = row[5],
                description = row[6],
                is_available = row[7],
                picture = row[8] or ""
            )
            boats_list.append(boat)
        return boats_list


    def get_boat_by_id(self, boat_id: int) -> Boat | None:
        if not self._connection:
            logging.error("Brak połączenia z bazą")
            return None

        cursor = self._connection.cursor()

        query = """
        SELECT ID, Nazwa, Typ, Model, Cena_za_dzien, Patent, Opis, Czy_dostepna, Obrazek FROM lodzie WHERE ID = ?
        """
        cursor.execute(query, (boat_id, ))
        row = cursor.fetchone()

        if not row:
            logging.info("Brak lodzi o takim ID")
            return None

        return Boat(
            boat_id=row[0],
            name=row[1],
            category=row[2],
            model=row[3],
            price_per_day=row[4],
            requires_license=row[5],
            description=row[6],
            is_available=row[7],
            picture=row[8] or ""
        )

    def add_reservation(self, client_id: int, boat_id: int, reservation_date: str):

        if not self._connection:
            logging.warning("Brak połączenia z bazą danych")
            return False

        cursor = self._connection.cursor()

        query = """
        INSERT INTO Rezerwacje (ID_klienta, ID_lodzi, Data_od, Data_do, Status) VALUES (?, ?, ?, ?, ?)
        """

        values = (client_id, boat_id, reservation_date, reservation_date, "active")

        try:
            cursor.execute(query, values)
            self._connection.commit()
            logging.info("Dodano rezerwacje do tabeli")
            return True
        except sqlite3.IntegrityError as e:
            logging.warning(f"Błąd sqLite {e}")
            return False

    def get_booked_dates_for_boat(self, boat_id: int) -> list[tuple[Any, ...]]:

        if not self._connection:
            return []

        cursor = self._connection.cursor()

        query = """
        SELECT Data_od, Data_do FROM Rezerwacje WHERE ID_lodzi = ? AND Status = 'active'
        """

        cursor.execute(query, (boat_id, ))

        rows = cursor.fetchall()

        return rows

    def get_reservations_by_id(self, user_id: int) -> list[Reservation]:

        if not self._connection:
            logging.info("Brak połączenia z bazą danych")
            return []

        cursor = self._connection.cursor()

        query = """
        SELECT b.Nazwa, b.Model, r.Data_od, r.Data_do, r.Status, b.Obrazek FROM Rezerwacje r JOIN Lodzie b ON r.ID_lodzi = b.ID 
        WHERE r.ID_klienta = ? AND Data_do >= ? ORDER BY r.Data_do ASC;
        """
        today_str = date.today().strftime("%Y-%m-%d")

        cursor.execute(query, (user_id, today_str))

        rows = cursor.fetchall()

        reservations_list: list[Reservation] = []

        for row in rows:
            reservation = Reservation(
                boat_name = row[0],
                boat_model = row[1],
                date_from = row[2],
                date_to = row[3],
                status = row[4],
                boat_picture = row[5] or ""
            )
            reservations_list.append(reservation)

        return reservations_list

    def archive_past_reservations(self):

        if not self._connection:
            logging.error("Brak połączenia z bazą")
            return 
        
        today_str = date.today().strftime("%Y-%m-%d")

        query = """
        UPDATE Rezerwacje SET Status = 'completed'
        WHERE Data_do < ? AND Status = 'active';
        """

        cursor = self._connection.cursor()
        cursor.execute(query, (today_str, ))
        logging.info(f"Zakutalizowano {cursor.rowcount} starszych rezerwacji")

        self._connection.commit()
