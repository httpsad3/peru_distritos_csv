-- Esquema SQLite para UBIGEOS del Perú
-- Generado automáticamente

CREATE TABLE IF NOT EXISTS departamentos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    codigo_inei TEXT UNIQUE NOT NULL,
    nombre TEXT UNIQUE NOT NULL
);

CREATE TABLE IF NOT EXISTS ciudades (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    codigo_inei TEXT UNIQUE NOT NULL,
    nombre TEXT NOT NULL,
    departamento_id INTEGER NOT NULL,
    UNIQUE(departamento_id, nombre),
    FOREIGN KEY (departamento_id) REFERENCES departamentos(id)
);

CREATE TABLE IF NOT EXISTS distritos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    codigo_inei TEXT UNIQUE NOT NULL,
    nombre TEXT NOT NULL,
    ciudad_id INTEGER NOT NULL,
    UNIQUE(ciudad_id, nombre),
    FOREIGN KEY (ciudad_id) REFERENCES ciudades(id)
);

-- Índices para mejorar rendimiento
CREATE INDEX IF NOT EXISTS idx_ciudades_departamento_id ON ciudades(departamento_id);
CREATE INDEX IF NOT EXISTS idx_distritos_ciudad_id ON distritos(ciudad_id);
CREATE INDEX IF NOT EXISTS idx_departamentos_codigo ON departamentos(codigo_inei);
CREATE INDEX IF NOT EXISTS idx_ciudades_codigo ON ciudades(codigo_inei);
CREATE INDEX IF NOT EXISTS idx_distritos_codigo ON distritos(codigo_inei);
