CREATE TABLE tags (
    id         BIGSERIAL PRIMARY KEY,
    name       TEXT        NOT NULL UNIQUE CHECK (btrim(name) <> ''),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
