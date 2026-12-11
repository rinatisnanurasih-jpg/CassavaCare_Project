
-- ======================================
-- TABEL INFORMASI PENYAKIT
-- ======================================

CREATE TABLE IF NOT EXISTS diseases (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    class_index INTEGER NOT NULL UNIQUE,
    code TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    description TEXT NOT NULL,
    symptoms TEXT NOT NULL
);


-- ======================================
-- TABEL RIWAYAT DETEKSI
-- ======================================

CREATE TABLE IF NOT EXISTS detection_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    original_filename TEXT NOT NULL,
    stored_filename TEXT NOT NULL UNIQUE,

    disease_id INTEGER,

    confidence REAL,

    status TEXT NOT NULL DEFAULT 'uploaded'
        CHECK (status IN ('uploaded', 'predicted', 'failed')),

    created_at TEXT NOT NULL
        DEFAULT (datetime('now', 'localtime')),

    FOREIGN KEY (disease_id)
        REFERENCES diseases(id)
        ON DELETE SET NULL,

    CHECK (
        confidence IS NULL OR
        (confidence >= 0 AND confidence <= 1)
    )
);


-- ======================================
-- INDEX UNTUK RIWAYAT DETEKSI
-- ======================================

CREATE INDEX IF NOT EXISTS idx_history_created_at
ON detection_history(created_at);

CREATE INDEX IF NOT EXISTS idx_history_disease
ON detection_history(disease_id);
