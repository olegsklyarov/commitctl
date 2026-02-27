CREATE TABLE IF NOT EXISTS commitments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    title TEXT NOT NULL,
    deliverable TEXT NOT NULL,

    estimate_hours REAL NOT NULL,
    type TEXT NOT NULL DEFAULT 'work',

    taken_at TEXT NOT NULL,
    deadline TEXT NOT NULL,

    started_at TEXT,
    completed_at TEXT,

    status TEXT NOT NULL CHECK (
        status IN ('planned', 'started', 'done', 'expired')
    )
);

CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    commitment_id INTEGER,
    event_type TEXT,
    created_at TEXT,
    metadata TEXT
);

CREATE TABLE IF NOT EXISTS xp_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    commitment_id INTEGER,
    event_type TEXT NOT NULL,
    xp INTEGER NOT NULL,
    created_at TEXT NOT NULL
);
