CREATE TABLE cicluri (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    start_time TEXT,
    end_time TEXT,
    nivel_max REAL DEFAULT 0,
    temp_max REAL DEFAULT 0,
    durata_fill INTEGER DEFAULT 0,
    durata_heat INTEGER DEFAULT 0,
    durata_hold INTEGER DEFAULT 0,
    durata_drain INTEGER DEFAULT 0,
    finalizat INTEGER DEFAULT 0
);
CREATE TABLE sqlite_sequence(name,seq);
CREATE TABLE masuratori (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TEXT,
    nivel REAL,
    temperatura REAL,
    stare TEXT
);
