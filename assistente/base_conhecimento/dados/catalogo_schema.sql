PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS categories (
    id TEXT PRIMARY KEY,
    section TEXT NOT NULL,
    label TEXT NOT NULL,
    UNIQUE(section, label)
);

CREATE TABLE IF NOT EXISTS sources (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    url TEXT,
    source_type TEXT NOT NULL,
    accessed_on TEXT,
    notes TEXT,
    status TEXT NOT NULL CHECK (status IN ('validada', 'pendente'))
);

CREATE TABLE IF NOT EXISTS establishments (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    category_id TEXT NOT NULL REFERENCES categories(id),
    section TEXT NOT NULL,
    description TEXT,
    address TEXT,
    neighborhood TEXT,
    phone TEXT,
    whatsapp TEXT,
    email TEXT,
    hours TEXT,
    latitude REAL,
    longitude REAL,
    image_url TEXT,
    social_url TEXT,
    source_id TEXT REFERENCES sources(id),
    verified_at TEXT,
    status TEXT NOT NULL CHECK (status IN ('confirmado', 'pendente')),
    operating_status TEXT,
    status_note TEXT,
    CHECK ((latitude IS NULL AND longitude IS NULL) OR (latitude IS NOT NULL AND longitude IS NOT NULL))
);

CREATE TABLE IF NOT EXISTS tourist_places (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    category_id TEXT NOT NULL REFERENCES categories(id),
    description TEXT,
    address TEXT,
    neighborhood TEXT,
    phone TEXT,
    hours TEXT,
    latitude REAL,
    longitude REAL,
    image_url TEXT,
    source_id TEXT REFERENCES sources(id),
    verified_at TEXT,
    status TEXT NOT NULL CHECK (status IN ('confirmado', 'pendente')),
    status_note TEXT,
    CHECK ((latitude IS NULL AND longitude IS NULL) OR (latitude IS NOT NULL AND longitude IS NOT NULL))
);

CREATE TABLE IF NOT EXISTS public_services (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    category_id TEXT NOT NULL REFERENCES categories(id),
    description TEXT,
    address TEXT,
    neighborhood TEXT,
    phone TEXT,
    email TEXT,
    hours TEXT,
    website TEXT,
    latitude REAL,
    longitude REAL,
    source_id TEXT REFERENCES sources(id),
    verified_at TEXT,
    status TEXT NOT NULL CHECK (status IN ('confirmado', 'pendente')),
    status_note TEXT,
    CHECK ((latitude IS NULL AND longitude IS NULL) OR (latitude IS NOT NULL AND longitude IS NOT NULL))
);

CREATE TABLE IF NOT EXISTS events (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    category_id TEXT NOT NULL REFERENCES categories(id),
    description TEXT,
    event_date TEXT,
    edition_year INTEGER,
    location TEXT,
    latitude REAL,
    longitude REAL,
    source_id TEXT REFERENCES sources(id),
    verified_at TEXT,
    status TEXT NOT NULL CHECK (status IN ('confirmado', 'pendente')),
    status_note TEXT,
    CHECK ((latitude IS NULL AND longitude IS NULL) OR (latitude IS NOT NULL AND longitude IS NOT NULL))
);

CREATE TABLE IF NOT EXISTS municipal_facts (
    id TEXT PRIMARY KEY,
    topic TEXT NOT NULL,
    label TEXT NOT NULL,
    value TEXT NOT NULL,
    reference_year TEXT,
    source_id TEXT NOT NULL REFERENCES sources(id),
    verified_at TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('confirmado', 'pendente'))
);

CREATE TABLE IF NOT EXISTS update_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    entity_type TEXT NOT NULL,
    entity_id TEXT NOT NULL,
    action TEXT NOT NULL,
    changed_at TEXT NOT NULL,
    source_id TEXT REFERENCES sources(id),
    notes TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_establishments_section_status ON establishments(section, status);
CREATE INDEX IF NOT EXISTS idx_tourist_places_status ON tourist_places(status);
CREATE INDEX IF NOT EXISTS idx_public_services_status ON public_services(status);
CREATE INDEX IF NOT EXISTS idx_events_status_year ON events(status, edition_year);
CREATE INDEX IF NOT EXISTS idx_facts_topic_status ON municipal_facts(topic, status);
