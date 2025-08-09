-- Esquema PostgreSQL para UBIGEOS del Perú
-- Generado automáticamente

CREATE TABLE IF NOT EXISTS departamentos (
    id SERIAL PRIMARY KEY,
    codigo_inei VARCHAR(2) UNIQUE NOT NULL,
    nombre VARCHAR(100) UNIQUE NOT NULL
);

CREATE TABLE IF NOT EXISTS ciudades (
    id SERIAL PRIMARY KEY,
    codigo_inei VARCHAR(4) UNIQUE NOT NULL,
    nombre VARCHAR(100) NOT NULL,
    departamento_id INTEGER NOT NULL REFERENCES departamentos(id),
    UNIQUE(departamento_id, nombre)
);

CREATE TABLE IF NOT EXISTS distritos (
    id SERIAL PRIMARY KEY,
    codigo_inei VARCHAR(6) UNIQUE NOT NULL,
    nombre VARCHAR(100) NOT NULL,
    ciudad_id INTEGER NOT NULL REFERENCES ciudades(id),
    UNIQUE(ciudad_id, nombre)
);

-- Índices para mejorar rendimiento
CREATE INDEX IF NOT EXISTS idx_ciudades_departamento_id ON ciudades(departamento_id);
CREATE INDEX IF NOT EXISTS idx_distritos_ciudad_id ON distritos(ciudad_id);
CREATE INDEX IF NOT EXISTS idx_departamentos_codigo ON departamentos(codigo_inei);
CREATE INDEX IF NOT EXISTS idx_ciudades_codigo ON ciudades(codigo_inei);
CREATE INDEX IF NOT EXISTS idx_distritos_codigo ON distritos(codigo_inei);
