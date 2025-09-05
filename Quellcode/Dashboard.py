import matplotlib.pyplot as plt
from MYSQL_DB import verbinde

# --- Klassen Definition---

class Student:
    def __init__(self, vorname, nachname):
        self.vorname = vorname
        self.nachname = nachname
        self.id = None

    def get_id(self):
        verbindung = verbinde()
        zeiger = verbindung.cursor()
        zeiger.execute(
            "SELECT id FROM Student WHERE vorname=%s AND nachname=%s",
            (self.vorname, self.nachname)
        )
        ergebnis = zeiger.fetchone()
        verbindung.close()
        if ergebnis:
            self.id = ergebnis[0]
            return self.id
        return None

    def einfuegen(self, vorname, nachname, studiengang, email, matrikelnummer, telefonnummer, geburtsdatum, adresse):
        verbindung = verbinde()
        zeiger = verbindung.cursor()
        zeiger.execute(
            """
            INSERT INTO Student (vorname, nachname, studiengang, email, matrikelnummer, telefonnummer, geburtsdatum, adresse)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
            """,
            (vorname, nachname, studiengang, email, matrikelnummer, telefonnummer, geburtsdatum, adresse)
        )
        verbindung.commit()
        self.id = zeiger.lastrowid
        verbindung.close()

    def berechne_durchschnitt(self):
        if not self.id:
            return None
        verbindung = verbinde()
        zeiger = verbindung.cursor()
        zeiger.execute(
            "SELECT note FROM Noten WHERE student_id=%s",
            (self.id,)
        )
        daten = zeiger.fetchall()
        verbindung.close()
        if not daten:
            return None
        noten_liste = [float(x[0]) for x in daten]
        if not noten_liste:
            return None
        return sum(noten_liste) / len(noten_liste)

    def zeige_dashboard(self):
        if not self.id:
            return

        verbindung = verbinde()
        zeiger = verbindung.cursor()

        zeiger.execute(
            "SELECT note, ects FROM Noten WHERE student_id=%s",
            (self.id,)
        )
        daten = zeiger.fetchall()
        if not daten:
            verbindung.close()
            return

        noten_liste = []
        ects_summe = 0
        for einzel_note, einzel_ects in daten:
            noten_liste.append(float(einzel_note))
            ects_summe += int(einzel_ects)
        gesamtdurchschnitt = sum(noten_liste) / len(noten_liste)

        zeiger.execute("SELECT COUNT(*) FROM Semester WHERE student_id=%s", (self.id,))
        semester_anzahl = zeiger.fetchone()[0] or 0

        zeiger.execute(
            """
            SELECT s.semester, AVG(n.note)
            FROM Semester s
            JOIN Modul m ON m.semester_id = s.id
            JOIN Noten n ON n.modul_id = m.id
            WHERE s.student_id = %s
            GROUP BY s.semester
            ORDER BY s.semester
            """,
            (self.id,)
        )
        verlauf_daten = zeiger.fetchall()
        verbindung.close()

        if gesamtdurchschnitt <= 2.0:
            bewertung_text = "Ziel erreicht! Du bist auf einem guten Weg!"
            farbe_text = "green"
            tipp_1 = "Halte dein Tempo und deine Lernroutine bei."
            tipp_2 = "Nutze freie Zeit für Vertiefung und Wiederholung."
        else:
            bewertung_text = "Du kannst dich noch verbessern."
            farbe_text = "red"
            tipp_1 = "Plane feste Lernzeiten und arbeite mit Altklausuren."
            tipp_2 = "Fokus auf Schwachstellen und regelmäßige Wiederholung."

        dauer_text = f"Aktuelles Semester: {semester_anzahl}. Semester"
        ects_gesamt = 180

        abbildung = plt.figure(figsize=(12, 6))
        raster = plt.GridSpec(2, 2, width_ratios=[1, 1], height_ratios=[1, 1])

        achse_links = plt.subplot(raster[:, 0])
        achse_kreis = plt.subplot(raster[0, 1])
        achse_linie = plt.subplot(raster[1, 1])

        abbildung.suptitle("IU - Internationale Hochschule", fontsize=32, fontweight="bold", fontname="Times New Roman", color="black", y=0.98)

        achse_links.axis("off")
        achse_links.text(0.289, 0.85, f"{self.vorname} {self.nachname}", ha="left", fontsize=20, fontweight="bold", fontname="Times New Roman", transform=achse_links.transAxes)
        achse_links.text(0.5, 0.65, "Durchschnittsnote", ha="center", fontsize=20, fontweight="bold", fontname="Times New Roman", color="black", transform=achse_links.transAxes)
        achse_links.text(0.5, 0.45, f"{gesamtdurchschnitt:.2f}", ha="center", fontsize=60, fontweight="bold", fontname="Times New Roman", transform=achse_links.transAxes)
        achse_links.text(0.5, 0.30, bewertung_text, ha="center", fontsize=18, fontweight="bold", fontname="Times New Roman", color=farbe_text, transform=achse_links.transAxes)
        achse_links.text(0.5, 0.22, tipp_1, ha="center", fontsize=12, fontname="Times New Roman", color="black", transform=achse_links.transAxes)
        achse_links.text(0.54, 0.17, tipp_2, ha="center", fontsize=12, fontname="Times New Roman", color="black", transform=achse_links.transAxes)
        achse_links.text(0.5, 0.76, dauer_text, ha="center", fontsize=18, fontweight="bold", fontname="Times New Roman", color="black", transform=achse_links.transAxes)

        kreis_werte = [ects_summe, max(0, ects_gesamt - ects_summe)]
        kreis_farben = ["#3D3B5E", "#EEEAF7"]
        achse_kreis.pie(kreis_werte, startangle=90, colors=kreis_farben, wedgeprops=dict(width=0.3))
        achse_kreis.text(0, 0, f"{ects_summe} / {ects_gesamt}", ha="center", va="center", fontsize=20, fontweight="bold", fontname="Times New Roman")
        achse_kreis.text(0, -0.2, "ECTS-Punkte", ha="center", va="center", fontsize=10, color="gray", fontname="Times New Roman")

        achse_linie.set_title("Durchschnitt pro Semester", fontname="Times New Roman", fontsize=12)
        if verlauf_daten:
            sem_liste = [int(r[0]) for r in verlauf_daten]
            avg_liste = [float(r[1]) for r in verlauf_daten]
            achse_linie.plot(sem_liste, avg_liste, marker="o")
            achse_linie.set_xticks(sem_liste)
            achse_linie.set_xlabel("Semester", fontname="Times New Roman", fontsize=10)
            achse_linie.set_ylabel("Durchschnitt", fontname="Times New Roman", fontsize=10)
            achse_linie.grid(True, alpha=0.3)
        else:
            achse_linie.text(0.5, 0.5, "Noch keine Verlaufsdaten", ha="center", va="center", transform=achse_linie.transAxes, fontname="Times New Roman")

        plt.tight_layout()
        plt.subplots_adjust(top=0.83)
        plt.show()


class Semester:
    def __init__(self, semester, student_id):
        self.semester = semester
        self.student_id = student_id
        self.id = None

    def get_id(self):
        verbindung = verbinde()
        zeiger = verbindung.cursor()
        zeiger.execute(
            "SELECT id FROM Semester WHERE semester=%s AND student_id=%s",
            (self.semester, self.student_id)
        )
        ergebnis = zeiger.fetchone()
        verbindung.close()
        if ergebnis:
            self.id = ergebnis[0]
            return self.id
        return None

    def einfuegen(self):
        verbindung = verbinde()
        zeiger = verbindung.cursor()
        zeiger.execute(
            "INSERT INTO Semester (semester, student_id) VALUES (%s,%s)",
            (self.semester, self.student_id)
        )
        verbindung.commit()
        self.id = zeiger.lastrowid
        verbindung.close()


class Modul:
    def __init__(self, modulname, pruefungsart, semester_id):
        self.modulname = modulname
        self.pruefungsart = pruefungsart
        self.semester_id = semester_id
        self.id = None

    def get_id(self):
        verbindung = verbinde()
        zeiger = verbindung.cursor()
        zeiger.execute(
            "SELECT id FROM Modul WHERE modulname=%s AND semester_id=%s",
            (self.modulname, self.semester_id)
        )
        ergebnis = zeiger.fetchone()
        verbindung.close()
        if ergebnis:
            self.id = ergebnis[0]
            return self.id
        return None

    def einfuegen(self):
        verbindung = verbinde()
        zeiger = verbindung.cursor()
        zeiger.execute(
            "INSERT INTO Modul (modulname, pruefungsart, semester_id) VALUES (%s,%s,%s)",
            (self.modulname, self.pruefungsart, self.semester_id)
        )
        verbindung.commit()
        self.id = zeiger.lastrowid
        verbindung.close()


class Note:
    def __init__(self, note, ects, modul_id, student_id):
        if note < 1.0 or note > 6.0:
            raise ValueError("Die Note muss zwischen 1.0 und 6.0 liegen.")
        self.note = note
        self.ects = ects
        self.modul_id = modul_id
        self.student_id = student_id

    def einfuegen(self):
        verbindung = verbinde()
        zeiger = verbindung.cursor()
        zeiger.execute(
            "INSERT INTO Noten (note, ects, modul_id, student_id) VALUES (%s,%s,%s,%s)",
            (self.note, self.ects, self.modul_id, self.student_id)
        )
        verbindung.commit()
        verbindung.close()
