-- Hourly task tracking schema
CREATE TABLE IF NOT EXISTS hourly_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    hour_number INTEGER NOT NULL,
    direction TEXT NOT NULL,
    task TEXT NOT NULL,
    description TEXT,
    evidence TEXT,
    timestamp_utc TEXT NOT NULL,
    timestamp_pt TEXT NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_hour_number ON hourly_records(hour_number);
CREATE INDEX IF NOT EXISTS idx_direction ON hourly_records(direction);
CREATE INDEX IF NOT EXISTS idx_timestamp ON hourly_records(timestamp_utc);

INSERT INTO hourly_records (hour_number, direction, task, description, evidence, timestamp_utc, timestamp_pt)
VALUES (151, '信頼', 'SQLite Migration', 
        'Migrated from JSON Lines to SQLite per 大佬 preference',
        'Schema: hourly_records(id, hour, direction, task, description, evidence, timestamps)',
        '2026-03-17T04:08:00Z', '2026-03-16T21:08:00 PDT');
