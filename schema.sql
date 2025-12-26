PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS people (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    side TEXT NOT NULL,
    doc_person_id INTEGER NOT NULL,
    first_name TEXT,
    last_name TEXT,
    sex TEXT,
    notes TEXT,
    UNIQUE (side, doc_person_id)
);


CREATE TABLE IF NOT EXISTS places (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL,
  region TEXT,
  country TEXT,
  lat REAL,
  lon REAL,
  UNIQUE(name, region, country)
);

CREATE TABLE IF NOT EXISTS events (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  person_id INTEGER NOT NULL,
  type TEXT NOT NULL,
  year INTEGER,
  month INTEGER,
  day INTEGER,
  date_precision TEXT NOT NULL DEFAULT 'UNKNOWN',
  place_id INTEGER,
  details_text TEXT,
  FOREIGN KEY (person_id) REFERENCES people(id) ON DELETE CASCADE,
  FOREIGN KEY (place_id) REFERENCES places(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS relationships (
  parent_id INTEGER NOT NULL,
  child_id INTEGER NOT NULL,
  relationship_type TEXT DEFAULT 'biological',
  PRIMARY KEY (parent_id, child_id),
  FOREIGN KEY (parent_id) REFERENCES people(id) ON DELETE CASCADE,
  FOREIGN KEY (child_id) REFERENCES people(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS marriages (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  spouse1_id INTEGER NOT NULL,
  spouse2_id INTEGER NOT NULL,
  start_year INTEGER,
  start_month INTEGER,
  start_day INTEGER,
  start_place_id INTEGER,
  end_year INTEGER,
  end_month INTEGER,
  end_day INTEGER,
  end_reason TEXT,
  notes TEXT,
  FOREIGN KEY (spouse1_id) REFERENCES people(id) ON DELETE CASCADE,
  FOREIGN KEY (spouse2_id) REFERENCES people(id) ON DELETE CASCADE,
  FOREIGN KEY (start_place_id) REFERENCES places(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS occupations (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  label_normalized TEXT NOT NULL UNIQUE,
  label_original TEXT
);

CREATE TABLE IF NOT EXISTS person_occupations (
  person_id INTEGER NOT NULL,
  occupation_id INTEGER NOT NULL,
  start_year INTEGER,
  end_year INTEGER,
  source_note TEXT,
  PRIMARY KEY (person_id, occupation_id, start_year, end_year),
  FOREIGN KEY (person_id) REFERENCES people(id) ON DELETE CASCADE,
  FOREIGN KEY (occupation_id) REFERENCES occupations(id) ON DELETE CASCADE
);


