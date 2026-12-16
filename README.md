
# Gestor de gastos personales

Aplicación desarrollada en Python para registrar, administrar y analizar gastos personales mediante una interfaz de consola y una interfaz web desarrollada con Streamlit.

El sistema utiliza SQLite para la persistencia de datos y Pandas para el procesamiento, filtrado y análisis de gastos.

Cuenta con un sistema de registro y autenticación que permite a cada usuario administrar sus propios gastos de manera independiente.

Proyecto final de la Tecnicatura en Desarrollo de Software.

## Tecnologías utilizadas

- Python: lenguaje principal del proyecto.
- Pandas: procesamiento y análisis de datos.
- SQLite: base de datos relacional.
- Streamlit: desarrollo de la interfaz web.
- Hashlib: generación de hashes de contraseñas.
- Secrets: generación de valores aleatorios seguros.
- HMAC: comparación segura de hashes.
- DBeaver: administración y visualización de la base de datos.
- Git y GitHub: control de versiones.

## Funcionalidades

### Gestión de usuarios

- Registro de nuevos usuarios.
- Inicio y cierre de sesión.
- Validación de nombres de usuario y contraseñas.
- Protección de contraseñas mediante hash y salt.
- Prevención de nombres de usuario duplicados.
- Separación de gastos por usuario.

### Gestión de gastos

- Cargar gastos personales.
- Almacenar gastos en una base de datos SQLite.
- Validar los datos antes de guardarlos.
- Detectar posibles gastos duplicados.
- Solicitar confirmación para montos elevados.
- Consultar los gastos del usuario autenticado.

### Reportes y análisis

- Consultar el total gastado.
- Consultar la cantidad de gastos registrados desde la interfaz web.
- Consultar el gasto promedio y el gasto más alto desde la interfaz web.
- Consultar gastos por categoría, incluyendo porcentajes.
- Consultar gastos por año y mes.
- Consultar el detalle y total de un mes seleccionado.
- Filtrar gastos por rango de fechas, categorías y montos desde la interfaz web.
- Visualizar gráficos de gastos por categoría y por mes.
- Descargar reportes y gastos filtrados en formato CSV.

### Funcionalidades adicionales

- Inicialización automática de la base de datos.
- Importación de gastos de ejemplo desde un archivo CSV.
- Manejo de errores de base de datos.
- Interfaz de consola e interfaz web conectadas a la misma base de datos local.

## Instalación y ejecución

### Requisitos

- Python 3.13 recomendado.
- Git.
- Pip.

El proyecto fue desarrollado utilizando Python 3.13.3.

No es necesario instalar un servidor de base de datos, ya que SQLite está incluido en la biblioteca estándar de Python.

DBeaver es opcional y puede utilizarse para administrar y visualizar la base de datos.

### 1. Clonar el repositorio

```bash
git clone https://github.com/MaurooB23/gestor_gastos.git
cd gestor_gastos
```

### 2. Crear el entorno virtual

```bash
python -m venv venv
```

### 3. Activar el entorno virtual

Windows utilizando Git Bash:

```bash
source venv/Scripts/activate
```

Windows utilizando PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Linux o macOS:

```bash
source venv/bin/activate
```

### 4. Instalar las dependencias

```bash
pip install -r requirements.txt
```

### 5. Ejecutar la aplicación

#### Versión de consola

```bash
python main.py
```

#### Versión web

```bash
streamlit run app.py
```

La aplicación web se abrirá automáticamente en el navegador.

En caso contrario, ingresar a:

http://localhost:8501

La base de datos y sus tablas se crearán automáticamente durante la primera ejecución.

## Datos de demostración

El proyecto incluye un archivo denominado `gastos_ejemplo.csv`, que permite cargar gastos de prueba sin utilizar información personal.

Para importar los datos de ejemplo, ejecutar:

```bash
python importar_csv.py
```

El programa creará, si no existe, un usuario de demostración y asociará los gastos importados a su cuenta.

Credenciales de demostración:

- Usuario: `demo`
- Contraseña: `DemoPassword123!`

Estas credenciales son públicas y están destinadas exclusivamente a pruebas locales.

El proceso de importación valida los registros y evita volver a guardar posibles gastos duplicados.

## Estructura del proyecto

```text
gestor_gastos/
│
├── app.py               # Interfaz web desarrollada con Streamlit
├── main.py              # Lógica del negocio, reportes y consola
├── auth.py              # Registro y autenticación de usuarios
├── database.py          # Conexión e inicialización de SQLite
├── importar_csv.py      # Importación de gastos de ejemplo
├── gastos_ejemplo.csv   # Datos de demostración
├── gastos.db            # Base de datos local generada automáticamente
├── requirements.txt     # Dependencias del proyecto
├── README.md            # Documentación
├── .gitignore           # Archivos excluidos del control de versiones
└── venv/                # Entorno virtual
```

Los archivos `gastos.db` y `venv/` son locales y no se incluyen en el repositorio.

## Arquitectura del sistema

El proyecto está organizado en módulos con responsabilidades independientes.

| Módulo | Responsabilidad |
|---|---|
| main.py | Lógica del negocio, validaciones, reportes, filtros y menús de consola |
| app.py | Interfaz web, formularios, gráficos y manejo de sesiones |
| auth.py | Registro de usuarios, validación de credenciales y seguridad de contraseñas |
| database.py | Conexión, creación de tablas e inicialización de SQLite |
| importar_csv.py | Validación e importación de gastos de ejemplo |

Tanto la interfaz de consola como la interfaz web utilizan las funciones del backend y comparten la misma base de datos local.

## Diseño de la base de datos

El sistema utiliza una base de datos relacional SQLite denominada `gastos.db`.

La base de datos está compuesta por dos tablas: `usuarios` y `gastos`.

### Tabla usuarios

| Campo | Tipo | Restricción | Descripción |
|---|---|---|---|
| id | INTEGER | PRIMARY KEY | Identificador único del usuario |
| nombre_usuario | TEXT | NOT NULL, UNIQUE | Nombre de usuario |
| password_hash | TEXT | NOT NULL | Hash de la contraseña |
| salt | TEXT | NOT NULL | Valor aleatorio utilizado para generar el hash |

### Tabla gastos

| Campo | Tipo | Restricción | Descripción |
|---|---|---|---|
| id | INTEGER | PRIMARY KEY | Identificador único del gasto |
| fecha | TEXT | NOT NULL | Fecha en formato AAAA-MM-DD |
| monto | REAL | NOT NULL, CHECK (monto > 0) | Importe del gasto |
| categoria | TEXT | NOT NULL | Categoría del gasto |
| descripcion | TEXT | NOT NULL | Descripción del gasto |
| usuario_id | INTEGER | NOT NULL, FOREIGN KEY | Identificador del usuario propietario |

### Relación entre tablas

Existe una relación de uno a muchos (1:N) entre las tablas `usuarios` y `gastos`.

- Un usuario puede tener cero, uno o varios gastos.
- Cada gasto pertenece a un único usuario.
- La clave foránea `usuario_id` referencia al campo `id` de la tabla `usuarios`.

```mermaid
erDiagram
    USUARIOS ||--o{ GASTOS : registra

    USUARIOS {
        INTEGER id PK
        TEXT nombre_usuario UK
        TEXT password_hash
        TEXT salt
    }

    GASTOS {
        INTEGER id PK
        TEXT fecha
        REAL monto
        TEXT categoria
        TEXT descripcion
        INTEGER usuario_id FK
    }
```

La integridad referencial se habilita mediante `PRAGMA foreign_keys = ON` en cada conexión realizada desde la aplicación.

## Categorías disponibles

1. Transporte.
2. Cuentas y servicios.
3. Alquiler.
4. Supermercado.
5. Entretenimiento.
6. Salidas y compras.
7. Otros.

## Seguridad y autenticación

El sistema implementa un mecanismo de autenticación basado en nombres de usuario y contraseñas.

Las contraseñas no se almacenan en texto plano.

Para protegerlas se utilizan:

- PBKDF2-HMAC-SHA256 como algoritmo de derivación de claves.
- 600.000 iteraciones para incrementar el costo computacional de los intentos de descifrado por fuerza bruta.
- Salt aleatorio de 16 bytes generado mediante la biblioteca Secrets.
- Comparación segura de hashes mediante `hmac.compare_digest()`.

Las consultas SQL utilizan parámetros para prevenir la inyección SQL a través de los valores ingresados.

Cada consulta y operación de guardado de gastos se realiza utilizando el identificador del usuario autenticado.

En la interfaz web, el estado de autenticación se administra mediante `st.session_state`.

Al cerrar sesión, se limpia el estado de la sesión y se regresa a la pantalla de autenticación.

El sistema está diseñado para un entorno académico y de ejecución local.

## Validaciones

### Registro de usuarios

- [x] Nombre de usuario obligatorio.
- [x] Nombre de usuario de entre 3 y 30 caracteres.
- [x] Permitir caracteres alfanuméricos y guiones bajos, con al menos un carácter alfanumérico.
- [x] Eliminar espacios sobrantes del nombre de usuario.
- [x] Evitar nombres de usuario duplicados.
- [x] Contraseña obligatoria.
- [x] Contraseña de entre 15 y 128 caracteres.
- [x] Confirmación de contraseña durante el registro web.

### Inicio de sesión

- [x] Verificar la existencia del usuario.
- [x] Verificar la contraseña mediante su hash y salt.
- [x] Rechazar credenciales incorrectas.
- [x] Permitir el cierre de sesión.
- [x] Restringir la visualización y carga de gastos al usuario autenticado.

### Carga de gastos

- [x] Fecha existente, en formato AAAA-MM-DD y no futura.
- [x] Utilizar la fecha actual por defecto.
- [x] Monto numérico, finito y mayor a cero.
- [x] Redondear montos a dos decimales.
- [x] Convertir coma decimal a punto en la consola.
- [x] Solicitar confirmación para montos iguales o superiores a 1.000.000.
- [x] Validar categorías mediante una lista fija.
- [x] Eliminar espacios sobrantes de la descripción.
- [x] Limitar la descripción a 200 caracteres.
- [x] Guardar "Sin Descripcion" cuando la descripción está vacía.
- [x] Detectar posibles duplicados por usuario, considerando fecha, monto y categoría.
- [x] Permitir cancelar la carga mediante confirmación en la consola.

### Persistencia de datos

- [x] Crear automáticamente la base de datos y sus tablas.
- [x] Habilitar las claves foráneas.
- [x] Utilizar consultas SQL parametrizadas.
- [x] Asociar cada gasto a un usuario existente.
- [x] Validar restricciones de integridad.
- [x] Manejar errores de conexión, lectura y escritura.
- [x] Confirmar transacciones mediante commit.
- [x] Revertir transacciones fallidas mediante rollback cuando corresponde.
- [x] Cerrar las conexiones después de utilizarlas.
- [x] Convertir fechas y montos al leer los gastos con Pandas.
- [x] Descartar registros con fechas o montos inválidos.

### Reportes y filtros

- [x] Controlar la ausencia de gastos registrados.
- [x] Calcular totales y porcentajes por categoría.
- [x] Agrupar gastos por año y mes.
- [x] Validar el año y mes seleccionados desde la consola.
- [x] Filtrar gastos por rango de fechas.
- [x] Filtrar gastos por categorías.
- [x] Filtrar gastos por montos mínimos y máximos.
- [x] Validar rangos de montos en la interfaz web.
- [x] Informar cuando no existen resultados para los filtros seleccionados.

## Control de versiones

El proyecto utiliza Git y GitHub para administrar el código fuente y registrar los cambios realizados durante el desarrollo.

La base de datos local, el entorno virtual y los archivos de gastos personales se excluyen del repositorio mediante `.gitignore`.

Esto permite compartir el código sin publicar información personal ni credenciales almacenadas.

Cada instalación genera su propia base de datos local.

## Evolución del proyecto

### Versión 1.0

- Aplicación de consola.
- Registro y almacenamiento de gastos en CSV.
- Validaciones de datos.
- Reportes mediante Pandas.

### Versión 2.0

- Migración de la persistencia de CSV a SQLite.
- Base de datos relacional.
- Registro y autenticación de usuarios.
- Protección de contraseñas mediante hash y salt.
- Gestión independiente de gastos por usuario.
- Interfaz web mediante Streamlit.
- Gráficos, filtros y descarga de reportes.
- Importación de datos de demostración.
- Adaptación de la consola al sistema de autenticación.

## Mejoras futuras

- Edición y eliminación de gastos.
- Presupuestos mensuales por categoría.
- Alertas al superar presupuestos establecidos.
- Comparación de gastos entre diferentes períodos.
- Incorporación de ingresos y cálculo del balance mensual.
- Exportación de reportes en Excel y PDF.
- Recuperación y cambio de contraseñas.
- Limitación de intentos de inicio de sesión.
- Automatización de pruebas unitarias y de integración.
- Despliegue de la aplicación en un entorno web de producción.

## Contexto académico

Proyecto final de la Tecnicatura en Desarrollo de Software.

El objetivo del proyecto es aplicar conocimientos de programación, bases de datos relacionales, seguridad, procesamiento de datos, desarrollo de interfaces y control de versiones mediante la construcción de una aplicación funcional de gestión de gastos personales.
