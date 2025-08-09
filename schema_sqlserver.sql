-- Esquema SQL Server para UBIGEOS del Perú
-- Generado automáticamente

IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='departamentos' AND xtype='U')
CREATE TABLE departamentos (
    id INT IDENTITY(1,1) PRIMARY KEY,
    codigo_inei VARCHAR(2) NOT NULL,
    nombre VARCHAR(100) NOT NULL,
    CONSTRAINT uk_departamentos_codigo UNIQUE (codigo_inei),
    CONSTRAINT uk_departamentos_nombre UNIQUE (nombre)
);

IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='ciudades' AND xtype='U')
CREATE TABLE ciudades (
    id INT IDENTITY(1,1) PRIMARY KEY,
    codigo_inei VARCHAR(4) NOT NULL,
    nombre VARCHAR(100) NOT NULL,
    departamento_id INT NOT NULL,
    CONSTRAINT uk_ciudades_codigo UNIQUE (codigo_inei),
    CONSTRAINT uk_ciudades_dept_nombre UNIQUE (departamento_id, nombre),
    CONSTRAINT fk_ciudades_departamento FOREIGN KEY (departamento_id) REFERENCES departamentos(id)
);

IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='distritos' AND xtype='U')
CREATE TABLE distritos (
    id INT IDENTITY(1,1) PRIMARY KEY,
    codigo_inei VARCHAR(6) NOT NULL,
    nombre VARCHAR(100) NOT NULL,
    ciudad_id INT NOT NULL,
    CONSTRAINT uk_distritos_codigo UNIQUE (codigo_inei),
    CONSTRAINT uk_distritos_ciudad_nombre UNIQUE (ciudad_id, nombre),
    CONSTRAINT fk_distritos_ciudad FOREIGN KEY (ciudad_id) REFERENCES ciudades(id)
);

-- Índices para mejorar rendimiento
IF NOT EXISTS (SELECT * FROM sys.indexes WHERE name = 'idx_ciudades_departamento_id')
CREATE INDEX idx_ciudades_departamento_id ON ciudades(departamento_id);

IF NOT EXISTS (SELECT * FROM sys.indexes WHERE name = 'idx_distritos_ciudad_id')
CREATE INDEX idx_distritos_ciudad_id ON distritos(ciudad_id);

IF NOT EXISTS (SELECT * FROM sys.indexes WHERE name = 'idx_departamentos_codigo')
CREATE INDEX idx_departamentos_codigo ON departamentos(codigo_inei);

IF NOT EXISTS (SELECT * FROM sys.indexes WHERE name = 'idx_ciudades_codigo')
CREATE INDEX idx_ciudades_codigo ON ciudades(codigo_inei);

IF NOT EXISTS (SELECT * FROM sys.indexes WHERE name = 'idx_distritos_codigo')
CREATE INDEX idx_distritos_codigo ON distritos(codigo_inei);
