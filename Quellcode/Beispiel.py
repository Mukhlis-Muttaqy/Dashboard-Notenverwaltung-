from MYSQL_DB import verbinde
from Dashboard import Semester, Modul, Note

# --- Testdaten (Beispieldaten) ---
semester_daten = [
    (1, [("Mathematik 5", "Klausur", 2.1, 5), ("Mathematik 4", "Klausur", 1.7, 5), ("Mathematik 1", "Klausur", 1.7, 5), ("Programmieren 1", "Klausur", 2.0, 5)]),
    (2, [("Statistik", "Klausur", 1.3, 5), ("Datenbanken", "Klausur", 2.3, 5), ("Physik", "Klausur", 3.9, 5)]),
    (3, [("Statistik 2", "Klausur", 1.8, 5), ("Datenbanken 2", "Klausur", 2.7, 5), ("Physik 2", "Klausur", 3.0, 5)]),
    (4, [("Statistik 3", "Klausur", 2.4, 5), ("Datenbank 3", "Klausur", 6.0, 5)])
]

def insert_sample_data(student):
    for semesternummer, modul_liste in semester_daten:
        semester_obj = Semester(semesternummer, student.id)
        semester_id = semester_obj.get_id()
        if not semester_id:
            semester_obj.einfuegen()
            semester_id = semester_obj.id

        for modulname, pruefungsart, notenwert, ects_punkte in modul_liste:
            modul_objekt = Modul(modulname, pruefungsart, semester_id)
            modul_id = modul_objekt.get_id()
            if not modul_id:
                modul_objekt.einfuegen()
                modul_id = modul_objekt.id

            verbindung = verbinde()
            zeiger = verbindung.cursor()
            zeiger.execute("SELECT id FROM Noten WHERE student_id=%s AND modul_id=%s", (student.id, modul_id))
            existiert = zeiger.fetchone()
            verbindung.close()

            if not existiert:
                noten_obj = Note(notenwert, ects_punkte, modul_id, student.id)
                noten_obj.einfuegen()
