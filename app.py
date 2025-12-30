from asyncio import events
from flask import Flask, render_template, request
import sqlite3
from pathlib import Path

app = Flask(__name__)

DB_PATH = Path("family.db")
SCHEMA_PATH = Path("schema.sql")

@app.route("/")
def home():
    return render_template("home.html")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

@app.route("/init")
def init_db():
    if not SCHEMA_PATH.exists():
        return "schema.sql not found", 500

    conn = get_db()
    schema = SCHEMA_PATH.read_text(encoding="utf-8")
    conn.executescript(schema)
    conn.commit()
    conn.close()

    return f"Database initialized at {DB_PATH.resolve()}"

@app.route("/tables")
def tables():
    conn = get_db()
    rows = conn.execute("SELECT name FROM sqlite_master WHERE type='table';").fetchall()
    conn.close()
    return ", ".join(r[0] for r in rows)

@app.route("/where")
def where():
    return __file__

@app.route("/people")
def people():
    q = request.args.get("q", "").strip()

    conn = get_db()
    cur = conn.cursor()

    if q:
        like = f"%{q}%"
        cur.execute("""
            SELECT id, side, doc_person_id, first_name, last_name
            FROM people
            WHERE first_name LIKE ? COLLATE NOCASE
               OR last_name  LIKE ? COLLATE NOCASE
            ORDER BY last_name, first_name
            LIMIT 200
        """, (like, like))
    else:
        cur.execute("""
            SELECT id, side, doc_person_id, first_name, last_name
            FROM people
            ORDER BY side, doc_person_id
            LIMIT 200
        """)

    rows = cur.fetchall()
    conn.close()

    return render_template("people.html", rows=rows, q=q, n=len(rows))



@app.route("/person/<int:person_id>")

def person_page(person_id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        SELECT id, side, doc_person_id, first_name, last_name, sex, notes
        FROM people
        WHERE id = ?
    """, (person_id,))
    row = cur.fetchone()
    if not row:
        conn.close()
        return f"Person with ID {person_id} not found", 404
    
    pid, side, doc_id, first, last, sex, notes = row
    name = f"{first} {last}".strip() or "(unknown)"

    cur.execute ("""
    SELECT type, day, month, year, date_precision, details_text
    FROM events
    WHERE person_id = ?
    ORDER BY
        CASE type WHEN 'birth' THEN 0 WHEN 'DEATH' THEN 1 ELSE 2 END,
        year, month, day             
                 """, (person_id,))
    events = cur.fetchall()

    cur.execute("""
        SELECT p.id, p.first_name, p.last_name
        FROM relationships r
        JOIN people p ON p.id = r.parent_id
        WHERE r.child_id = ?
        ORDER BY p.last_name, p.first_name
    """, (person_id,))
    parents = cur.fetchall()

    cur.execute("""
        SELECT c.id, c.first_name, c.last_name
        FROM relationships r
        JOIN people c ON c.id = r.child_id
        WHERE r.parent_id = ?
        ORDER BY c.last_name, c.first_name
    """, (person_id,))
    children = cur.fetchall()

    conn.close()

    def fmt_event(e):
        etype, d, m, y, prec, details = e
        if y is None and details:
            return f"{etype}: {details}"
        if prec == "EXACT" and y and m and d:
            return f"{etype}: {d}.{m}.{y} {details or ''}".strip()
        if y:
            return f"{etype}: {y} {details or ''}".strip()
        return f"{etype}: {details or ''}".strip()

    html = f"<h1>{name}</h1>"
    html += f"<p><small>db id={pid} | {side} #{doc_id}</small></p>"
    if sex:
        html += f"<p>Sex: {sex}</p>"
    if notes:
        html += f"<p>Notes: {notes}</p>"

    html += "<h2>Events</h2><ul>"
    for e in events:
        html += f"<li>{fmt_event(e)}</li>"
    html += "</ul>"

    html += "<h2>Parents</h2><ul>"
    for p_id, pf, pl in parents:
        pname = f"{pf} {pl}".strip() or "(Unknown)"
        html += f"<li><a href='/person/{p_id}'>{pname}</a></li>"
    if not parents:
        html += "<li>(none found)</li>"
    html += "</ul>"

    html += "<h2>Children</h2><ul>"
    for c_id, cf, cl in children:
        cname = f"{cf} {cl}".strip() or "(Unknown)"
        html += f"<li><a href='/person/{c_id}'>{cname}</a></li>"
    if not children:
        html += "<li>(none found)</li>"
    html += "</ul>"

    html += "<p><a href='/people'>← Back to people</a></p>"
    return html

@app.route("/stats")
def stats():
    conn = get_db()
    cur = conn.cursor()
    
    cur.execute("SELECT COUNT(*) FROM people")
    total_people = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM events")
    total_events = cur.fetchone()[0]

    cur.execute(""" SELECT type, COUNT(*) AS c
        FROM events
        GROUP BY type
        ORDER BY c DESC
    """)

    events_by_type = cur.fetchall()

    cur.execute("""
        SELECT (year/10)*10 AS decade, COUNT(*) AS c
        FROM events
        WHERE type = 'BIRTH' AND year IS NOT NULL
        GROUP BY decade
        ORDER BY c DESC
        LIMIT 1
    """)
    top_decade_row = cur.fetchone()
    top_birth_decade = top_decade_row[0] if top_decade_row else None
    top_birth_decade_count = top_decade_row[1] if top_decade_row else None
    conn.close()

    return render_template("stats.html",
        total_people=total_people,
        total_events=total_events,
        events_by_type=events_by_type,
        top_birth_decade=top_birth_decade,
        top_birth_decade_count=top_birth_decade_count
    )

@app.route("/tree")
def tree():
    return render_template("tree.html")

if __name__ == "__main__":
    print("Starting Flask...")
    app.run(debug=True)
