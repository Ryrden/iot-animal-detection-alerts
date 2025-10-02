-- Drop tables in reverse dependency order
DROP TABLE IF EXISTS detection CASCADE;
DROP TABLE IF EXISTS capture CASCADE;
DROP TABLE IF EXISTS image CASCADE;
DROP TABLE IF EXISTS camera CASCADE;
DROP TABLE IF EXISTS species CASCADE;

-- Camera table
CREATE TABLE camera (
    id   UUID PRIMARY KEY,
    ip   TEXT NOT NULL,
    code TEXT
);

-- Image table 
CREATE TABLE image (
    id                  UUID PRIMARY KEY,
    image_url_raw       TEXT UNIQUE NOT NULL,
    image_url_processed TEXT,
    description         TEXT
);

-- Capture table
CREATE TABLE capture (
    id          UUID PRIMARY KEY,
    camera_id   UUID REFERENCES camera(id) ON DELETE SET NULL,
    image_id    UUID UNIQUE NOT NULL REFERENCES image(id) ON DELETE CASCADE,
    captured_at TIMESTAMPTZ NOT NULL,
    weather     TEXT,
    location    TEXT
);

-- Species table
CREATE TABLE species (
    label TEXT PRIMARY KEY,
    name  TEXT NOT NULL
);

-- Detection table
CREATE TABLE detection (
    id            UUID PRIMARY KEY,
    species_label TEXT REFERENCES species(label) ON DELETE SET NULL,
    capture_id    UUID NOT NULL REFERENCES capture(id) ON DELETE CASCADE,
    image_id      UUID REFERENCES image(id) ON DELETE SET NULL,
    confidence    FLOAT8 NOT NULL,
    bbox          BOX
);
