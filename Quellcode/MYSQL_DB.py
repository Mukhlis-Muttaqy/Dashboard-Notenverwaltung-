import mysql.connector

DATENBANK_NAME = "mein_noten_durchschnitt"

# ---Verbindung zum Server und zur Datenbank herstellen---

def verbinde_server():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="MukhlisMuttaqy1234!"
    )

def verbinde_datenbank():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="MukhlisMuttaqy1234!",
        database=DATENBANK_NAME
    )

# ---Datenbank und Tabellen erstellen---

def erstelle_datenbank_und_tabellen():
    verbindung = verbinde_server()
    zeiger = verbindung.cursor()
    zeiger.execute(f"CREATE DATABASE IF NOT EXISTS {DATENBANK_NAME} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
    verbindung.commit()
    zeiger.close()
    verbindung.close()

    verbindung = verbinde_datenbank()
    zeiger = verbindung.cursor()

    # --Tabelle Student erstellen--
    zeiger.execute("""
        CREATE TABLE IF NOT EXISTS Student (
            id INT AUTO_INCREMENT PRIMARY KEY,
            vorname VARCHAR(100) NOT NULL,
            nachname VARCHAR(100) NOT NULL,
            studiengang VARCHAR(150),
            email VARCHAR(150),
            matrikelnummer VARCHAR(50),
            telefonnummer VARCHAR(50),
            geburtsdatum DATE,
            adresse VARCHAR(255)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """)

    # --Tabelle Semester erstellen--
    zeiger.execute("""
        CREATE TABLE IF NOT EXISTS Semester (
            id INT AUTO_INCREMENT PRIMARY KEY,
            semester INT NOT NULL,
            student_id INT NOT NULL,
            CONSTRAINT fk_semester_student
              FOREIGN KEY (student_id) REFERENCES Student(id)
              ON DELETE CASCADE ON UPDATE CASCADE,
            UNIQUE KEY uniq_student_sem (student_id, semester)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """)

    # --Tabelle Modul erstellen--
    zeiger.execute("""
        CREATE TABLE IF NOT EXISTS Modul (
            id INT AUTO_INCREMENT PRIMARY KEY,
            modulname VARCHAR(150) NOT NULL,
            pruefungsart VARCHAR(100) NOT NULL,
            semester_id INT NOT NULL,
            CONSTRAINT fk_modul_semester
              FOREIGN KEY (semester_id) REFERENCES Semester(id)
              ON DELETE CASCADE ON UPDATE CASCADE,
            UNIQUE KEY uniq_sem_modul (semester_id, modulname)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """)

    # --Tabelle Noten erstellen--
    zeiger.execute("""
        CREATE TABLE IF NOT EXISTS Noten (
            id INT AUTO_INCREMENT PRIMARY KEY,
            note DECIMAL(3,1) NOT NULL,
            ects INT NOT NULL,
            modul_id INT NOT NULL,
            student_id INT NOT NULL,
            CONSTRAINT chk_note_range CHECK (note >= 1.0 AND note <= 6.0),
            CONSTRAINT fk_noten_modul   FOREIGN KEY (modul_id)  REFERENCES Modul(id)
              ON DELETE CASCADE ON UPDATE CASCADE,
            CONSTRAINT fk_noten_student FOREIGN KEY (student_id) REFERENCES Student(id)
              ON DELETE CASCADE ON UPDATE CASCADE,
            UNIQUE KEY uniq_student_modul (student_id, modul_id)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """)

    verbindung.commit()
    zeiger.close()
    verbindung.close()

def verbinde():
    return verbinde_datenbank()

def ensure_database_and_tables():
    erstelle_datenbank_und_tabellen()
