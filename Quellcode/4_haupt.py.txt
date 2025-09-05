from MYSQL_DB import ensure_database_and_tables
from Dashboard import Student
from Beispiel import insert_sample_data

# ---Beispiel Student---

ensure_database_and_tables()

vorname = "Mukhlis"
nachname = "Muttaqy"
studiengang = "Künstliche Intelligenz"
email = "vorname.nachname@iu-study.org"
matrikelnummer = "123456"
telefonnummer = "015784477888"
geburtsdatum = "1988-08-08"
adresse = "Musterstadt"

# ---Student anlegen---

student = Student(vorname, nachname)
student_id = student.get_id()
if not student_id:
    student.einfuegen(vorname, nachname, studiengang, email, matrikelnummer, telefonnummer, geburtsdatum, adresse)
    student_id = student.id
else:
    student.id = student_id

# ---Testdaten einfügen---

insert_sample_data(student)

# ---Dashboard anzeigen---

student.zeige_dashboard()
