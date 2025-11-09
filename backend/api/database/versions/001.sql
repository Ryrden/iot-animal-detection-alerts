-- Drop tables in reverse dependency order
DROP TABLE IF EXISTS detection CASCADE;
DROP TABLE IF EXISTS capture CASCADE;
DROP TABLE IF EXISTS image CASCADE;
DROP TABLE IF EXISTS camera CASCADE;
DROP TABLE IF EXISTS species CASCADE;

-- Camera table
CREATE TABLE IF NOT EXISTS camera (
    id   UUID PRIMARY KEY,
    ip   TEXT NOT NULL,
    code TEXT
);

-- Image table 
CREATE TABLE IF NOT EXISTS image (
    id                  TEXT PRIMARY KEY,  -- filename from MinIO (e.g., "20241007T120315Z_a1b2c3d4.jpg")
    image_url_raw       TEXT UNIQUE NOT NULL,
    image_url_processed TEXT,
    description         TEXT
);

-- Capture table
CREATE TABLE IF NOT EXISTS capture (
    id          UUID PRIMARY KEY,
    camera_id   UUID REFERENCES camera(id) ON DELETE SET NULL,
    image_id    TEXT UNIQUE NOT NULL REFERENCES image(id) ON DELETE CASCADE,
    captured_at TIMESTAMPTZ NOT NULL,
    weather     TEXT,
    location    TEXT
);

-- Species table
CREATE TABLE IF NOT EXISTS species (
    label TEXT PRIMARY KEY
);

-- Detection table
CREATE TABLE IF NOT EXISTS detection (
    id            UUID PRIMARY KEY,
    species_label TEXT REFERENCES species(label) ON DELETE SET NULL,
    capture_id    UUID NOT NULL REFERENCES capture(id) ON DELETE CASCADE,
    confidence    FLOAT8 NOT NULL,
    bbox          TEXT
);
