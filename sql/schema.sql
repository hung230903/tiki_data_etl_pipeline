CREATE TABLE IF NOT EXISTS products (
    id BIGINT PRIMARY KEY,
    name TEXT,
    url_key TEXT,
    price BIGINT,
    description TEXT,
    images JSONB,
    created_at TIMESTAMP DEFAULT NOW()
);