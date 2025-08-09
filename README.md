# Procesador de UBIGEOS del Perú

Este proyecto procesa el archivo CSV de UBIGEOS del Perú y genera esquemas SQL para 4 motores de base de datos diferentes, junto con un archivo JSON jerárquico estructurado.

## 🚀 Características

- **Procesamiento de CSV**: Lee archivos CSV con encoding UTF-8 y separador `;`
- **Normalización de datos**: Rellena códigos INEI con ceros a la izquierda
- **Generación de esquemas SQL**: Para PostgreSQL, MySQL, SQL Server y SQLite
- **Inserts idempotentes**: Compatibles con cada motor de base de datos
- **JSON jerárquico**: Estructura anidada para interfaces de usuario
- **Logging detallado**: Seguimiento del proceso y manejo de errores

## 📋 Requisitos

- **Python 3.11** o superior
- **Solo librerías estándar** (no requiere dependencias externas)

## 🛠️ Instalación

1. **Clonar o descargar** el proyecto
2. **Verificar Python 3.11+**:
   ```bash
   python --version
   ```
3. **No se requieren dependencias adicionales** - solo Python estándar

## 📁 Estructura del Proyecto

```
peru_distritos_csv/
├── TB_UBIGEOS.csv          # Archivo CSV de entrada
├── main.py                  # Script principal
├── requirements.txt         # Dependencias (vacío - solo Python estándar)
├── README.md               # Este archivo
├── schema_postgres.sql     # Esquema PostgreSQL
├── data_postgres.sql       # Datos PostgreSQL
├── schema_mysql.sql        # Esquema MySQL
├── data_mysql.sql          # Datos MySQL
├── schema_sqlserver.sql    # Esquema SQL Server
├── data_sqlserver.sql      # Datos SQL Server
├── schema_sqlite.sql       # Esquema SQLite
├── data_sqlite.sql         # Datos SQLite
└── peru_ubigeo.json       # JSON jerárquico
```

## 🚀 Uso

### Comando Básico

```bash
python main.py --input TB_UBIGEOS.csv
```

### Con Directorio de Salida Personalizado

```bash
python main.py --input TB_UBIGEOS.csv --out-dir ./salida
```

### Parámetros Disponibles

- `--input` o `-i`: **Obligatorio**. Ruta al archivo CSV de entrada
- `--out-dir` o `-o`: **Opcional**. Directorio de salida (por defecto: `./`)

## 📊 Formato del CSV de Entrada

El archivo debe tener el siguiente encabezado:

```csv
id_ubigeo;ubigeo_reniec;ubigeo_inei;departamento_inei;departamento;provincia_inei;provincia;distrito;region;macroregion_inei;macroregion_minsa;iso_3166_2;fips;superficie;altitud;latitud;longitud;Frontera
```

**Campos clave utilizados:**
- `departamento_inei`: Código de 2 dígitos del departamento
- `provincia_inei`: Código de 4 dígitos de la provincia/ciudad
- `ubigeo_inei`: Código de 6 dígitos del distrito
- `departamento`: Nombre del departamento
- `provincia`: Nombre de la provincia/ciudad
- `distrito`: Nombre del distrito

## 🗄️ Estructura de Base de Datos

### Tabla `departamentos`
- `id`: Clave primaria autoincremental
- `codigo_inei`: Código INEI de 2 dígitos (UNIQUE)
- `nombre`: Nombre del departamento (UNIQUE)

### Tabla `ciudades` (provincias)
- `id`: Clave primaria autoincremental
- `codigo_inei`: Código INEI de 4 dígitos (UNIQUE)
- `nombre`: Nombre de la ciudad
- `departamento_id`: Clave foránea a `departamentos.id`
- **UNIQUE**(`departamento_id`, `nombre`)

### Tabla `distritos`
- `id`: Clave primaria autoincremental
- `codigo_inei`: Código INEI de 6 dígitos (UNIQUE)
- `nombre`: Nombre del distrito
- `ciudad_id`: Clave foránea a `ciudades.id`
- **UNIQUE**(`ciudad_id`, `nombre`)

## 🔧 Carga de Datos por Motor

### PostgreSQL
```bash
psql -U usuario -d base_datos -f schema_postgres.sql
psql -U usuario -d base_datos -f data_postgres.sql
```

### MySQL
```bash
mysql -u usuario -p base_datos < schema_mysql.sql
mysql -u usuario -p base_datos < data_mysql.sql
```

### SQL Server
```bash
sqlcmd -S servidor -U usuario -P password -d base_datos -i schema_sqlserver.sql
sqlcmd -S servidor -U usuario -P password -d base_datos -i data_sqlserver.sql
```

### SQLite
```bash
sqlite3 peru_ubigeo.db < schema_sqlite.sql
sqlite3 peru_ubigeo.db < data_sqlite.sql
```

## 📱 Uso del JSON Jerárquico

El archivo `peru_ubigeo.json` contiene una estructura anidada perfecta para crear desplegables dependientes en interfaces web:

```javascript
// Ejemplo de uso en JavaScript
fetch('peru_ubigeo.json')
  .then(response => response.json())
  .then(data => {
    // Llenar select de departamentos
    const deptSelect = document.getElementById('departamento');
    data.forEach(dept => {
      const option = document.createElement('option');
      option.value = dept.codigo_inei;
      option.textContent = dept.nombre;
      deptSelect.appendChild(option);
    });
  });

// Al cambiar departamento, llenar ciudades
function onDepartamentoChange(deptCode) {
  const dept = data.find(d => d.codigo_inei === deptCode);
  // Llenar select de ciudades con dept.ciudades
}

// Al cambiar ciudad, llenar distritos
function onCiudadChange(cityCode) {
  const city = dept.ciudades.find(c => c.codigo_inei === cityCode);
  // Llenar select de distritos con city.distritos
}
```

## 📋 Ejemplo de Salida

### JSON Jerárquico (peru_ubigeo.json)

Para las filas de ejemplo del CSV:

```json
[
  {
    "codigo_inei": "01",
    "nombre": "AMAZONAS",
    "ciudades": [
      {
        "codigo_inei": "0101",
        "nombre": "CHACHAPOYAS",
        "distritos": [
          {
            "codigo_inei": "010101",
            "nombre": "CHACHAPOYAS"
          },
          {
            "codigo_inei": "010102",
            "nombre": "ASUNCION"
          }
        ]
      }
    ]
  }
]
```

### Conteos Esperados

Con las 2 filas de ejemplo del CSV:
- **1 departamento** (AMAZONAS)
- **1 ciudad** (CHACHAPOYAS)
- **2 distritos** (CHACHAPOYAS, ASUNCION)

## 🔍 Características del Procesamiento

### Normalización de Códigos
- **departamento_inei**: Se rellena a 2 dígitos (ej: `1` → `01`)
- **provincia_inei**: Se rellena a 4 dígitos (ej: `101` → `0101`)
- **ubigeo_inei**: Se rellena a 6 dígitos (ej: `10101` → `010101`)

### Deduplicación
- Se deduplica por **código INEI**, no por nombre
- Se mantienen mayúsculas originales
- Se hace `strip()` de espacios en blanco

### Manejo de Errores
- **Logging WARNING** para filas mal formadas
- Conteo de filas omitidas
- Continuación del procesamiento

### Ordenamiento
- Todas las salidas se ordenan por código INEI ascendente
- Garantiza salida estable y reproducible

## 📝 Logs y Monitoreo

El script genera logs detallados:

```
2024-01-XX XX:XX:XX,XXX - INFO - Procesando archivo: TB_UBIGEOS.csv
2024-01-XX XX:XX:XX,XXX - INFO - Generando archivos de salida...
2024-01-XX XX:XX:XX,XXX - INFO - ==================================================
2024-01-XX XX:XX:XX,XXX - INFO - RESUMEN DE PROCESAMIENTO
2024-01-XX XX:XX:XX,XXX - INFO - ==================================================
2024-01-XX XX:XX:XX,XXX - INFO - Total de filas procesadas: 1894
2024-01-XX XX:XX:XX,XXX - INFO - Filas omitidas: 0
2024-01-XX XX:XX:XX,XXX - INFO - Departamentos únicos: 25
2024-01-XX XX:XX:XX,XXX - INFO - Ciudades únicas: 196
2024-01-XX XX:XX:XX,XXX - INFO - Distritos únicos: 1894
```

## 🚨 Solución de Problemas

### Error de Encoding
Si hay problemas con caracteres especiales:
```bash
# Verificar encoding del archivo
file -i TB_UBIGEOS.csv
```

### Error de Permisos
```bash
# En Windows, ejecutar PowerShell como administrador
# En Linux/Mac, verificar permisos de escritura
chmod +w directorio_salida
```

### Archivo CSV Corrupto
- Verificar que el delimitador sea `;`
- Confirmar que no haya líneas vacías al final
- Validar que el encoding sea UTF-8

## 🤝 Contribuciones

Este proyecto está diseñado para ser simple y eficiente. Si encuentras algún problema o tienes sugerencias:

1. Verifica que estés usando Python 3.11+
2. Revisa los logs para identificar errores específicos
3. Valida el formato del CSV de entrada

## 📄 Licencia

Este proyecto es de código abierto y está disponible bajo la licencia MIT.

---

**Desarrollado para el procesamiento eficiente de datos geográficos del Perú** 🇵🇪
