CREATE TABLE camera (
    id   UUID PRIMARY KEY,
    ip   TEXT NOT NULL,
    code TEXT NOT NULL
);

CREATE TABLE image (
    id                  UUID PRIMARY KEY,
    image_url_raw       TEXT NOT NULL,
    image_url_processed TEXT,
    description         TEXT
);

CREATE TABLE capture (
    id          UUID PRIMARY KEY,
    camera_id   UUID REFERENCES camera(id) ON DELETE SET NULL,
    image_id    UUID NOT NULL REFERENCES image(id) ON DELETE CASCADE,
    captured_at TIMESTAMPTZ NOT NULL,
    weather     TEXT,
    location    TEXT
);

CREATE TABLE species (
    label TEXT PRIMARY KEY,
    name  TEXT NOT NULL
);

CREATE TABLE detection (
    id            UUID PRIMARY KEY,
    species_label TEXT REFERENCES species(label) ON DELETE SET NULL,
    capture_id    UUID NOT NULL REFERENCES capture(id) ON DELETE CASCADE,
    image_id      UUID REFERENCES image(id) ON DELETE SET NULL,
    confidence    FLOAT8 NOT NULL,
    bbox          BOX
);
