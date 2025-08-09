#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para procesar archivo CSV de UBIGEOS del Perú y generar:
- Esquemas SQL para 4 motores de base de datos
- Datos SQL con inserts idempotentes
- JSON jerárquico estructurado
"""

import argparse
import csv
import json
import logging
import os
import sys
from pathlib import Path
from typing import Dict, List, Tuple, Set

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class UbigeoProcessor:
    """Procesador principal para archivos UBIGEOS del Perú"""
    
    def __init__(self):
        self.departamentos: Dict[str, str] = {}  # codigo2 -> nombre
        self.ciudades: Dict[str, Tuple[str, str]] = {}  # codigo4 -> (nombre, codigo2)
        self.distritos: Dict[str, Tuple[str, str]] = {}  # codigo6 -> (nombre, codigo4)
        
        # Contadores para logging
        self.total_rows = 0
        self.skipped_rows = 0
        
    def normalize_code(self, code: str, expected_length: int) -> str:
        """Normaliza código INEI rellenando con ceros a la izquierda"""
        if not code or not code.strip():
            return "0" * expected_length
        return code.strip().zfill(expected_length)
    
    def process_csv(self, csv_path: str) -> None:
        """Procesa el archivo CSV y construye las estructuras de datos"""
        logger.info(f"Procesando archivo: {csv_path}")
        
        try:
            with open(csv_path, 'r', encoding='utf-8-sig', newline='') as file:
                reader = csv.DictReader(file, delimiter=';')
                
                for line_num, row in enumerate(reader, start=2):  # Empezar en 2 (línea 1 es header)
                    self.total_rows += 1
                    
                    try:
                        # Extraer y normalizar códigos
                        dept_code = self.normalize_code(row.get('departamento_inei', ''), 2)
                        city_code = self.normalize_code(row.get('provincia_inei', ''), 4)
                        dist_code = self.normalize_code(row.get('ubigeo_inei', ''), 6)
                        
                        # Extraer nombres
                        dept_name = row.get('departamento', '').strip()
                        city_name = row.get('provincia', '').strip()
                        dist_name = row.get('distrito', '').strip()
                        
                        # Validar que tengamos datos mínimos
                        if not all([dept_code, city_code, dist_code, dept_name, city_name, dist_name]):
                            logger.warning(f"Línea {line_num}: Datos incompletos, saltando")
                            self.skipped_rows += 1
                            continue
                        
                        # Construir estructuras
                        self.departamentos[dept_code] = dept_name
                        self.ciudades[city_code] = (city_name, dept_code)
                        self.distritos[dist_code] = (dist_name, city_code)
                        
                    except Exception as e:
                        logger.warning(f"Línea {line_num}: Error procesando fila: {e}")
                        self.skipped_rows += 1
                        continue
                        
        except Exception as e:
            logger.error(f"Error leyendo archivo CSV: {e}")
            sys.exit(1)
    
    def generate_postgres_schema(self) -> str:
        """Genera esquema PostgreSQL"""
        return """-- Esquema PostgreSQL para UBIGEOS del Perú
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
"""
    
    def generate_mysql_schema(self) -> str:
        """Genera esquema MySQL"""
        return """-- Esquema MySQL para UBIGEOS del Perú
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
"""
    
    def generate_sqlserver_schema(self) -> str:
        """Genera esquema SQL Server"""
        return """-- Esquema SQL Server para UBIGEOS del Perú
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
"""
    
    def generate_sqlite_schema(self) -> str:
        """Genera esquema SQLite"""
        return """-- Esquema SQLite para UBIGEOS del Perú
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
"""
    
    def generate_postgres_data(self) -> str:
        """Genera datos PostgreSQL con ON CONFLICT DO NOTHING"""
        return self._generate_data_sql("postgres")
    
    def generate_mysql_data(self) -> str:
        """Genera datos MySQL con ON DUPLICATE KEY UPDATE"""
        return self._generate_data_sql("mysql")
    
    def generate_sqlserver_data(self) -> str:
        """Genera datos SQL Server con IF NOT EXISTS"""
        return self._generate_data_sql("sqlserver")
    
    def generate_sqlite_data(self) -> str:
        """Genera datos SQLite con INSERT OR IGNORE"""
        return self._generate_data_sql("sqlite")
    
    def _generate_data_sql(self, db_type: str) -> str:
        """Genera datos SQL según el tipo de base de datos"""
        sql_lines = [f"-- Datos {db_type.upper()} para UBIGEOS del Perú", "-- Generado automáticamente", ""]
        
        # Insertar departamentos
        sql_lines.append("-- Insertar departamentos")
        for codigo, nombre in sorted(self.departamentos.items()):
            if db_type == "postgres":
                sql_lines.append(f"INSERT INTO departamentos (codigo_inei, nombre) VALUES ('{codigo}', '{nombre}') ON CONFLICT DO NOTHING;")
            elif db_type == "mysql":
                sql_lines.append(f"INSERT INTO departamentos (codigo_inei, nombre) VALUES ('{codigo}', '{nombre}') ON DUPLICATE KEY UPDATE codigo_inei=codigo_inei;")
            elif db_type == "sqlserver":
                sql_lines.append(f"IF NOT EXISTS (SELECT 1 FROM departamentos WHERE codigo_inei = '{codigo}') INSERT INTO departamentos (codigo_inei, nombre) VALUES ('{codigo}', '{nombre}');")
            elif db_type == "sqlite":
                sql_lines.append(f"INSERT OR IGNORE INTO departamentos (codigo_inei, nombre) VALUES ('{codigo}', '{nombre}');")
        
        sql_lines.append("")
        
        # Insertar ciudades
        sql_lines.append("-- Insertar ciudades")
        for codigo, (nombre, dept_code) in sorted(self.ciudades.items()):
            if db_type == "postgres":
                sql_lines.append(f"INSERT INTO ciudades (codigo_inei, nombre, departamento_id) SELECT '{codigo}', '{nombre}', id FROM departamentos WHERE codigo_inei = '{dept_code}' ON CONFLICT DO NOTHING;")
            elif db_type == "mysql":
                sql_lines.append(f"INSERT INTO ciudades (codigo_inei, nombre, departamento_id) SELECT '{codigo}', '{nombre}', id FROM departamentos WHERE codigo_inei = '{dept_code}' ON DUPLICATE KEY UPDATE codigo_inei=codigo_inei;")
            elif db_type == "sqlserver":
                sql_lines.append(f"IF NOT EXISTS (SELECT 1 FROM ciudades WHERE codigo_inei = '{codigo}') INSERT INTO ciudades (codigo_inei, nombre, departamento_id) SELECT '{codigo}', '{nombre}', id FROM departamentos WHERE codigo_inei = '{dept_code}';")
            elif db_type == "sqlite":
                sql_lines.append(f"INSERT OR IGNORE INTO ciudades (codigo_inei, nombre, departamento_id) SELECT '{codigo}', '{nombre}', id FROM departamentos WHERE codigo_inei = '{dept_code}';")
        
        sql_lines.append("")
        
        # Insertar distritos
        sql_lines.append("-- Insertar distritos")
        for codigo, (nombre, city_code) in sorted(self.distritos.items()):
            if db_type == "postgres":
                sql_lines.append(f"INSERT INTO distritos (codigo_inei, nombre, ciudad_id) SELECT '{codigo}', '{nombre}', id FROM ciudades WHERE codigo_inei = '{city_code}' ON CONFLICT DO NOTHING;")
            elif db_type == "mysql":
                sql_lines.append(f"INSERT INTO distritos (codigo_inei, nombre, ciudad_id) SELECT '{codigo}', '{nombre}', id FROM ciudades WHERE codigo_inei = '{city_code}' ON DUPLICATE KEY UPDATE codigo_inei=codigo_inei;")
            elif db_type == "sqlserver":
                sql_lines.append(f"IF NOT EXISTS (SELECT 1 FROM distritos WHERE codigo_inei = '{codigo}') INSERT INTO distritos (codigo_inei, nombre, ciudad_id) SELECT '{codigo}', '{nombre}', id FROM ciudades WHERE codigo_inei = '{city_code}';")
            elif db_type == "sqlite":
                sql_lines.append(f"INSERT OR IGNORE INTO distritos (codigo_inei, nombre, ciudad_id) SELECT '{codigo}', '{nombre}', id FROM ciudades WHERE codigo_inei = '{city_code}';")
        
        return "\n".join(sql_lines)
    
    def generate_json(self) -> str:
        """Genera JSON jerárquico estructurado"""
        # Construir estructura jerárquica
        estructura = []
        
        # Agrupar por departamento
        for dept_code, dept_name in sorted(self.departamentos.items()):
            dept_data = {
                "codigo_inei": dept_code,
                "nombre": dept_name,
                "ciudades": []
            }
            
            # Agrupar ciudades por departamento
            for city_code, (city_name, city_dept_code) in self.ciudades.items():
                if city_dept_code == dept_code:
                    city_data = {
                        "codigo_inei": city_code,
                        "nombre": city_name,
                        "distritos": []
                    }
                    
                    # Agrupar distritos por ciudad
                    for dist_code, (dist_name, dist_city_code) in self.distritos.items():
                        if dist_city_code == city_code:
                            dist_data = {
                                "codigo_inei": dist_code,
                                "nombre": dist_name
                            }
                            city_data["distritos"].append(dist_data)
                    
                    # Ordenar distritos por código
                    city_data["distritos"].sort(key=lambda x: x["codigo_inei"])
                    dept_data["ciudades"].append(city_data)
            
            # Ordenar ciudades por código
            dept_data["ciudades"].sort(key=lambda x: x["codigo_inei"])
            estructura.append(dept_data)
        
        return json.dumps(estructura, ensure_ascii=False, indent=2)
    
    def print_summary(self) -> None:
        """Imprime resumen de procesamiento"""
        logger.info("=" * 50)
        logger.info("RESUMEN DE PROCESAMIENTO")
        logger.info("=" * 50)
        logger.info(f"Total de filas procesadas: {self.total_rows}")
        logger.info(f"Filas omitidas: {self.skipped_rows}")
        logger.info(f"Departamentos únicos: {len(self.departamentos)}")
        logger.info(f"Ciudades únicas: {len(self.ciudades)}")
        logger.info(f"Distritos únicos: {len(self.distritos)}")
        logger.info("=" * 50)


def main():
    """Función principal"""
    parser = argparse.ArgumentParser(
        description="Procesador de UBIGEOS del Perú - Genera SQL y JSON",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos de uso:
  python main.py --input TB_UBIGEOS.csv
  python main.py --input TB_UBIGEOS.csv --out-dir ./salida
        """
    )
    
    parser.add_argument(
        '--input', '-i',
        required=True,
        help='Ruta al archivo CSV de entrada'
    )
    
    parser.add_argument(
        '--out-dir', '-o',
        default='./',
        help='Directorio de salida (por defecto: ./)'
    )
    
    args = parser.parse_args()
    
    # Validar archivo de entrada
    if not os.path.exists(args.input):
        logger.error(f"Archivo no encontrado: {args.input}")
        sys.exit(1)
    
    # Crear directorio de salida si no existe
    output_dir = Path(args.out_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Procesar archivo
    processor = UbigeoProcessor()
    processor.process_csv(args.input)
    
    # Generar archivos de salida
    logger.info("Generando archivos de salida...")
    
    # Esquemas SQL
    with open(output_dir / "schema_postgres.sql", "w", encoding="utf-8") as f:
        f.write(processor.generate_postgres_schema())
    
    with open(output_dir / "schema_mysql.sql", "w", encoding="utf-8") as f:
        f.write(processor.generate_mysql_schema())
    
    with open(output_dir / "schema_sqlserver.sql", "w", encoding="utf-8") as f:
        f.write(processor.generate_sqlserver_schema())
    
    with open(output_dir / "schema_sqlite.sql", "w", encoding="utf-8") as f:
        f.write(processor.generate_sqlite_schema())
    
    # Datos SQL
    with open(output_dir / "data_postgres.sql", "w", encoding="utf-8") as f:
        f.write(processor.generate_postgres_data())
    
    with open(output_dir / "data_mysql.sql", "w", encoding="utf-8") as f:
        f.write(processor.generate_mysql_data())
    
    with open(output_dir / "data_sqlserver.sql", "w", encoding="utf-8") as f:
        f.write(processor.generate_sqlserver_data())
    
    with open(output_dir / "data_sqlite.sql", "w", encoding="utf-8") as f:
        f.write(processor.generate_sqlite_data())
    
    # JSON jerárquico
    with open(output_dir / "peru_ubigeo.json", "w", encoding="utf-8") as f:
        f.write(processor.generate_json())
    
    # Imprimir resumen
    processor.print_summary()
    
    logger.info(f"Archivos generados en: {output_dir.absolute()}")


if __name__ == "__main__":
    main()
