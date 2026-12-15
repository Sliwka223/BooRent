1. Nazwa i cel aplikacji
Aplikacja BooRent s³u¿y do rezerwowania dostêpnych ³ódek w bazie danych dla poszczególnego klienta.
2. Opis najwa¿niejszych funkcjonalnoœci
Aplikacja daje mo¿liwoœæ zarejestrowania w³asnego konta (baza danych jest lokalna postawiona na sqlite3, has³a s¹ szyfrowane za pomoc¹ biblioteki werkzeug), zalogowania siê (o ile wczeœniej za³o¿ono swoje w³asne konto i znajduje siê w bazie danych), przegl¹dania dostêpnych ³odzi w bazie danych, sprawdzenia dostêpnoœci wybranej ³odzi, przegl¹dania oraz dokonywania w³asnych rezerwacji. Aplikacja tworzy równie¿ logi (nie zapisuje ich do pliku, ale wyœwietla w konsoli) oraz archiwuje dane starsze od dzisiejszej daty.
3. Wymagania niezbêdne do uruchomienia programu
- Python 3.12.11
-PyQt6
-Werkzeug
4. Sposób instalacji wymaganych pakietów
python -m pip install PySide6 werkzeug
5. Sposób uruchomienia programu
Program w³¹czamy wciskaj¹c F5 (Visual Studio Code) lub wpisuj¹c komendê w terminalu python main.py

6. Krótki opis przyk³adowego sposobu u¿ycia
Aktualny stan aplikacji ma bardziej formê przedstawiaj¹c¹ sam zamys³ na aplikacjê. Aby mia³a ona wiêkszy sens, nale¿a³oby j¹ przerobiæ na aplikacjê webow¹ lub na androida. Przerobienie aplikacji na webow¹, dawa³oby nam mo¿liwoœæ zrobienia czegoœ na wzór Airbnb, ale dla ³odzi, pozwalaj¹c w³aœcicielom na wystawianie swoich w³asnych ³ódek, a klientom na ich wynajem.
Mo¿na równie¿ wejœæ we wspó³pracê z mniejsz¹ lokaln¹ firm¹ oraz dostosowaæ aplikacjê pod jej wymagania (wizualne oraz funkcje).
Sama aplikacja w aktualnej postaci nie ma wiêkszej u¿ytecznoœci, ma ona postaæ reprezentatywn¹. 
