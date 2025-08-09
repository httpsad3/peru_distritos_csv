-- Esquema MySQL para UBIGEOS del Perú
-- Generado automáticamente

CREATE TABLE IF NOT EXISTS departamentos (
    id INT AUTO_INCREMENT PRIMARY KEY,
    codigo_inei VARCHAR(2) UNIQUE NOT NULL,
    nombre VARCHAR(100) UNIQUE NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS ciudades (
    id INT AUTO_INCREMENT PRIMARY KEY,
    codigo_inei VARCHAR(4) UNIQUE NOT NULL,
    nombre VARCHAR(100) NOT NULL,
    departamento_id INT NOT NULL,
    UNIQUE KEY uk_ciudad_dept (departamento_id, nombre),
    FOREIGN KEY (departamento_id) REFERENCES departamentos(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS distritos (
    id INT AUTO_INCREMENT PRIMARY KEY,
    codigo_inei VARCHAR(6) UNIQUE NOT NULL,
    nombre VARCHAR(100) NOT NULL,
    ciudad_id INT NOT NULL,
    UNIQUE KEY uk_distrito_ciudad (ciudad_id, nombre),
    FOREIGN KEY (ciudad_id) REFERENCES ciudades(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Índices para mejorar rendimiento
CREATE INDEX idx_ciudades_departamento_id ON ciudades(departamento_id);
CREATE INDEX idx_distritos_ciudad_id ON distritos(ciudad_id);
CREATE INDEX idx_departamentos_codigo ON departamentos(codigo_inei);
CREATE INDEX idx_ciudades_codigo ON ciudades(codigo_inei);
CREATE INDEX idx_distritos_codigo ON distritos(codigo_inei);
