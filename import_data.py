import csv
import sqlite3
from pathlib import Path

DB_PATH = Path("family.db")

PEOPLE_CSV = Path("data/people.csv")
EVENTS_CSV = Path("data/events.csv")
REL_CSV = Path("data/relationships.csv")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def main():
    conn = get_db()
    cur = conn.cursor()

    person_id_map = {}


    with PEOPLE_CSV.open(encoding="utf-8", newline="") as f:
        r = csv.DictReader(f)
        for row in r:
            cur.execute(
                """
                INSERT OR IGNORE INTO people
                (side, doc_person_id, first_name, last_name, sex, notes)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    row["side"],
                    int(row["doc_person_id"]),
                    row["first_name"],
                    row["last_name"],
                    row["sex"],
                    row["notes"],
                ),
            )

    
    cur.execute("SELECT id, side, doc_person_id FROM people")
    for pid, side, doc_id in cur.fetchall():
        person_id_map[f"{side}:{doc_id}"] = pid

    with EVENTS_CSV.open(encoding="utf-8", newline="") as f:
        r = csv.DictReader(f)
        for row in r:
            pid = person_id_map[row["person_key"]]

            cur.execute(
                """
                INSERT INTO events
                (person_id, type, day, month, year, details_text, date_precision)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    pid,
                    row["type"],
                    int(row["day"]) if row["day"] else None,
                    int(row["month"]) if row["month"] else None,
                    int(row["year"]) if row["year"] else None,
                    row["details"],
                    row["date_precision"],
                ),
            )

    with REL_CSV.open(encoding="utf-8", newline="") as f:
        r = csv.DictReader(f)
        for row in r:
            pid1 = person_id_map[row["parent_key"]]
            pid2 = person_id_map[row["child_key"]]

            cur.execute(
                """
                INSERT OR IGNORE INTO relationships
                (parent_id, child_id, relationship_type)
                VALUES (?, ?, ?)
                """,
                (pid1, pid2, row["relationship_type"]),
            )

    conn.commit()
    conn.close()

    print("Data import complete.")
    print("People:", len(person_id_map))

if __name__ == "__main__":
    main()