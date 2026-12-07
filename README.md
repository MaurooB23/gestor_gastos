# Gestor de gastos personales

Programa de consola en Python y Pandas para registrar y analizar gastos personales. Proyecto final de la Tecnicatura en Desarrollo de Software.

## Funcionalidades

- Cargar gastos y guardarlos en CSV.
- Consultar el total gastado.
- Consultar gastos por categoría, con porcentajes.
- Consultar gastos por año y mes.
- Consultar el detalle y total de un mes seleccionado.

## Instalación y ejecución

Requisitos: Python 3.10 o superior y Git.

```bash
git clone URL_DEL_REPOSITORIO
cd NOMBRE_DEL_REPOSITORIO
python -m venv .venv
```

Activar el entorno virtual en Windows (PowerShell):

```powershell
.venv\Scripts\Activate.ps1
```

En Linux o macOS:

```bash
source .venv/bin/activate
```

Instalar dependencias y ejecutar:

```bash
pip install -r requirements.txt
python main.py
```

Reemplazar URL_DEL_REPOSITORIO y NOMBRE_DEL_REPOSITORIO por los valores reales.

## Estructura del proyecto

```text
main.py           # Funciones, reportes y menú principal
requirements.txt  # Dependencias
README.md         # Documentación
.gitignore        # Archivos excluidos de Git
gastos.csv        # Datos locales, generado al guardar
```

## Diseño de datos

| Campo | Tipo | Descripción |
|---|---|---|
| fecha | date | Texto ISO en CSV; fecha de Pandas al leer |
| monto | float | Importe redondeado a dos decimales |
| categoria | str | Categoría de la lista fija |
| descripcion | str | Descripción de hasta 200 caracteres |

Categorías: Transporte, Cuentas y servicios, Alquiler, Supermercado, Entretenimiento, Salidas y compras, Otros.

## Validaciones

- [x] Fecha en formato AAAA-MM-DD, existente y no futura; Enter usa hoy.
- [x] Monto numérico, no vacío, finito y mayor a cero después de redondear a dos decimales.
- [x] Convertir coma decimal a punto.
- [x] Confirmar montos iguales o superiores a 1.000.000; si se rechazan, pedir otro monto.
- [x] Categorías fijas numeradas; rechazar entradas vacías o inválidas.
- [x] Quitar espacios sobrantes y limitar descripción a 200 caracteres; si está vacía, guardar Sin Descripcion.
- [x] Crear CSV con encabezados si no existe o está vacío.
- [x] Avisar si el CSV está vacío o faltan columnas.
- [x] Convertir fecha y monto al leer y descartar registros con fechas o montos inválidos.
- [x] Usar UTF-8 y manejar errores de permisos al guardar.
- [x] Validar opciones del menú y volver a mostrarlo ante entradas inválidas.
- [x] Mostrar resumen y permitir cancelar sin guardar respondiendo N en la confirmación final.
- [x] Advertir y pedir confirmación ante posibles duplicados (misma fecha, monto y categoría).

## Mejoras futuras

- Interfaz gráfica o web.
- Edición y eliminación de gastos.
- Gráficos y presupuestos por categoría.
