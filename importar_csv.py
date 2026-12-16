import pandas as pd
from pathlib import Path
import math
from datetime import date
from main import CATEGORIAS, MAX_DESCRIPCION

from database import inicializar_db
from auth import registrar_usuario, verificar_login
from main import escribir_gasto_sqlite, leer_gastos_sqlite, es_duplicado

ARCHIVO_EJEMPLO = Path(__file__).resolve().parent / "gastos_ejemplo.csv"

def importar_gastos_csv(usuario_id):
    importados = 0
    duplicados = 0
    invalidos = 0
    errores = 0

    try:
        df = pd.read_csv(ARCHIVO_EJEMPLO, encoding="utf-8")

        columnas = ["fecha", "monto", "categoria", "descripcion"]

        if not all(columna in df.columns for columna in columnas):
            print("El CSV no contiene las columnas necesarias.")
            return

        df["fecha"] = pd.to_datetime(df["fecha"], errors="coerce")
        df["monto"] = pd.to_numeric(df["monto"], errors="coerce")

        existentes = leer_gastos_sqlite(usuario_id)

        for _, fila in df.iterrows():

            if (
                pd.isna(fila["fecha"])
                or pd.isna(fila["monto"])
                or not math.isfinite(fila["monto"])
                or fila["monto"] <= 0
                or fila["fecha"].date() > date.today()
                or pd.isna(fila["categoria"])
                or fila["categoria"].strip() not in CATEGORIAS.values()
            ):
                invalidos += 1
                continue

            gasto = {
                "fecha": fila["fecha"].date(),
                "monto": round(float(fila["monto"]), 2),
                "categoria": fila["categoria"].strip(),
                "descripcion": (
                    "Sin Descripcion"
                    if pd.isna(fila["descripcion"])
                    else str(fila["descripcion"]).strip() or "Sin Descripcion"
                )
            }

            if gasto["monto"] <= 0 or len(gasto["descripcion"]) > MAX_DESCRIPCION:
                invalidos += 1
                continue

            if es_duplicado(gasto, existentes):
                duplicados += 1
                continue

            ok, mensaje = escribir_gasto_sqlite(gasto, usuario_id)

            if ok:
                importados += 1
                existentes = leer_gastos_sqlite(usuario_id)
            else:
                errores += 1
                print(mensaje)

        print("\n--- RESULTADO DE LA IMPORTACIÓN ---")
        print(f"Gastos importados: {importados}")
        print(f"Gastos duplicados: {duplicados}")
        print(f"Gastos inválidos: {invalidos}")
        print(f"Errores de guardado: {errores}")

    except FileNotFoundError:
        print("No se encontró el archivo CSV.")

    except pd.errors.EmptyDataError:
        print("El archivo CSV está vacío.")

    except (pd.errors.ParserError, OSError, UnicodeError, RuntimeError) as error:
        print(f"Error durante la importación: {error}")


def main():
    inicializar_db()

    nombre_usuario = "demo"
    password = "DemoPassword123!"

    ok, mensaje, usuario_id = verificar_login(
        nombre_usuario,
        password
    )

    if not ok:
        ok, mensaje = registrar_usuario(
            nombre_usuario,
            password
        )

        if not ok:
            print(mensaje)
            return

        ok, mensaje, usuario_id = verificar_login(
            nombre_usuario,
            password
        )

    if not ok:
        print(mensaje)
        return

    importar_gastos_csv(usuario_id)


if __name__ == "__main__":
    main()