from datetime import date, datetime
import pandas as pd
import os
import math
import sqlite3
from database import obtener_conexion
from auth import registrar_usuario, verificar_login
from database import inicializar_db
from getpass import getpass

ARCHIVO_CSV = "gastos.csv"
MONTO_ALTO = 1000000    
MAX_DESCRIPCION = 200

COLUMNAS_ESPERADAS = ["fecha", "monto", "categoria", "descripcion"]


CATEGORIAS = {
    1: "Transporte",
    2: "Cuentas y servicios",
    3: "Alquiler",
    4: "Supermercado",
    5: "Entretenimiento",
    6: "Salidas y compras",
    7: "Otros",
}

OPCIONES_MENU = {
    1: "Cargar gasto",
    2: "Total gastado",
    3: "Gastos por categoría",
    4: "Gastos por mes",
    5: "Detalle de un mes",
    6: "Cerrar sesión"
}


def pedir_monto():
    while True:
        texto_monto = input("Ingrese el monto que gastó: ").strip()
        if not texto_monto:
            print("Error: Debe ingresar un monto.")
            continue
        try:
            monto = float(texto_monto.replace(",", "."))
        except ValueError:
            print("Error: Debe ingresar un número válido.")
            continue
        if not math.isfinite(monto):
            print("Error: El monto debe ser finito.")
            continue
        monto = round(monto, 2)
        if monto <= 0:
            print("El monto debe ser mayor a 0.")
            continue
        if monto >= MONTO_ALTO:
            if not pedir_confirmacion(f"Monto alto (${monto:.2f}). ¿Es correcto? (S/N): "):
                continue
        return monto


def pedir_categoria():

    for numero, nombre in CATEGORIAS.items():
                print(f"{numero} - {nombre}")

    while True:


        texto_cat = input("Seleccione una categoría: ").strip()

        if texto_cat == "":
            print("Error: La categoría no puede estar vacía")
            continue

        try:
            cat = int(texto_cat)

            if cat not in CATEGORIAS:
                print("Error: La categoría seleccionada no existe")
                continue

            return CATEGORIAS[cat]

        except ValueError:
            print("Error: Debe ingresar un número válido.")


def pedir_descripcion():

    while True:
        descrip = input("Ingrese una descripción de su gasto: ").strip()

        if descrip == "":
            return "Sin Descripcion"

        if len(descrip) > MAX_DESCRIPCION:
            print(f"La descripción no puede superar los {MAX_DESCRIPCION} caracteres")
            continue

        return descrip


def pedir_fecha():

    while True:

        texto_fecha = input("Ingrese la fecha (AAAA-MM-DD), Enter = hoy: ").strip()

        if texto_fecha == "":
            return date.today()

        try:
            fecha = datetime.strptime(texto_fecha, "%Y-%m-%d").date()
            if fecha.isoformat() != texto_fecha:
                raise ValueError("Formato incorrecto")

            if fecha > date.today():
                print("Error: La fecha no puede ser futura.")
                continue

            return fecha

        except ValueError:
            print("Error: Ingrese una fecha válida con el formato AAAA-MM-DD.")


def pedir_confirmacion(mensaje):

    while True:
        respuesta = input(mensaje).strip().lower()

        if respuesta == "s":
            return True

        elif respuesta == "n":
            return False

        else:
            print("Respuesta inválida. Ingrese S o N.")


def cargar_gastos():

   
   fecha_ingresada = pedir_fecha()
   monto_ingresado = pedir_monto()
   categoria_ingresada = pedir_categoria()
   descripcion_ingresada = pedir_descripcion()
        
   GASTO = {
       "fecha": fecha_ingresada,
       "monto": monto_ingresado,
       "categoria": categoria_ingresada,
       "descripcion": descripcion_ingresada
   }

   print("\n--- RESUMEN DEL GASTO ---")
   print(f"Fecha: {GASTO['fecha']}")
   print(f"Monto: ${GASTO['monto']:.2f}")
   print(f"Categoría: {GASTO['categoria']}")
   print(f"Descripción: {GASTO['descripcion']}")

   if pedir_confirmacion("¿El gasto es correcto? (S/N): "):
        print("Gasto confirmado correctamente.")
        return GASTO

   else:
        print("Carga del gasto cancelada.")
        return None


def es_duplicado(gasto, existentes):

    if existentes.empty:
        return False

    condicion = (
                    (existentes["fecha"].dt.date == gasto["fecha"])
                    & (existentes["monto"] == gasto["monto"])
                    & (existentes["categoria"] == gasto["categoria"])
                )

    
    return condicion.any()


def escribir_gasto(gasto):

    
    try:
        tiene_datos = os.path.exists(ARCHIVO_CSV) and os.path.getsize(ARCHIVO_CSV) > 0

        if tiene_datos:
            try:
                columnas = pd.read_csv(
                    ARCHIVO_CSV,
                    nrows=0,
                    encoding="utf-8"
                ).columns.tolist()

            except pd.errors.EmptyDataError:
                tiene_datos = False

            else:
                if columnas != COLUMNAS_ESPERADAS:
                    return False, "CSV con columnas incorrectas. Revisá el archivo antes de guardar."

        df = pd.DataFrame([gasto], columns=COLUMNAS_ESPERADAS)

        df.to_csv(
            ARCHIVO_CSV,
            mode="a" if tiene_datos else "w",
            index=False,
            encoding="utf-8",
            header=not tiene_datos
        )

    except PermissionError:
                return False, "No se pudo guardar: cerrá gastos.csv si lo tenés abierto en otro programa."

    except (pd.errors.ParserError, UnicodeError, OSError) as error:
                return False, f"No se pudo guardar el gasto: {error}"

    else:
                return True, "Dato guardado correctamente"







def escribir_gasto_sqlite(gasto, usuario_id):

    conexion = None

    try:

        conexion = obtener_conexion()

        conexion.execute("""
            INSERT INTO gastos (
                fecha,
                monto,
                categoria,
                descripcion,
                usuario_id
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            gasto["fecha"].isoformat(),
            gasto["monto"],
            gasto["categoria"],
            gasto["descripcion"],
            usuario_id
        ))

        conexion.commit()

        return True, "Gasto guardado correctamente."

    except sqlite3.IntegrityError:

        if conexion is not None:
            conexion.rollback()

        return False, "El gasto incumple una restricción de la base de datos."

    except sqlite3.Error:

        if conexion is not None:
            conexion.rollback()

        return False, "Ocurrió un error al guardar el gasto."

    finally:

        if conexion is not None:
            conexion.close()



                    

def guardar_gasto(gasto):
    try:

        existentes = leer_gastos()

        if es_duplicado(gasto,existentes):
            print("Aviso: Se encontró un posible gasto duplicado.")

            if not pedir_confirmacion("¿Deseás guardarlo igualmente? (S/N): "):
                print("Carga cancelada.")
                return

        ok, mensaje = escribir_gasto(gasto)

        print(mensaje)
        
    except PermissionError:
        print("Cerrá el archivo e intentá de nuevo.")
    except (pd.errors.ParserError, UnicodeError, OSError) as error:
        print(f"No se pudo guardar el gasto: {error}")



def guardar_gasto_sqlite(gasto, usuario_id):

    try:

        existentes = leer_gastos_sqlite(usuario_id)

        if es_duplicado(gasto, existentes):

            print("Aviso: Se encontró un posible gasto duplicado.")

            if not pedir_confirmacion("¿Deseás guardarlo igualmente? (S/N): "):

                print("Carga cancelada.")
                return

        ok, mensaje = escribir_gasto_sqlite(gasto, usuario_id)

        print(mensaje)

    except RuntimeError as error:

        print(f"No se pudo guardar el gasto: {error}")
    


def crear_dataframe_vacio():
    df = pd.DataFrame(columns=COLUMNAS_ESPERADAS)

    df = df.astype({
    "fecha": "datetime64[us]",
    "monto": "float64",
    "categoria": "str",
    "descripcion": "str"
    })


    return df


def leer_gastos():
    archivo_existente = os.path.exists(ARCHIVO_CSV)


    if not archivo_existente:
        return crear_dataframe_vacio()
    try:

        df = pd.read_csv(ARCHIVO_CSV, encoding="utf-8")
    

    except pd.errors.EmptyDataError:
        print("El archivo CSV está vacío.")
        return crear_dataframe_vacio()

    for columna in COLUMNAS_ESPERADAS:

        if columna not in df.columns:
            print(f"Falta la columna: {columna}")
            return crear_dataframe_vacio()

    df["fecha"] = pd.to_datetime(df["fecha"], errors="coerce")
    df["monto"] = pd.to_numeric(df["monto"], errors="coerce")
    df["monto"] = df["monto"].astype("float64")

    fechas_invalidas = df["fecha"].isna().sum()
    montos_validos = df["monto"].map(math.isfinite) & (df["monto"] > 0)
    montos_invalidos = (~montos_validos).sum()

    if fechas_invalidas > 0 or montos_invalidos > 0:
        print("Se han encontrado datos inválidos.")
        df = df.dropna(subset=["fecha"])
        df = df.loc[montos_validos.reindex(df.index)]

    return df


def leer_gastos_sqlite(usuario_id):

    conexion = None

    try:

        conexion = obtener_conexion()

        consulta = """
            SELECT fecha, monto, categoria, descripcion
            FROM gastos
            WHERE usuario_id = ?
        """

        df = pd.read_sql_query(
            consulta,
            conexion,
            params=(usuario_id,)
        )

        if df.empty:
            return crear_dataframe_vacio()

        df["fecha"] = pd.to_datetime(df["fecha"], errors="coerce")

        df["monto"] = pd.to_numeric(df["monto"], errors="coerce")
        df["monto"] = df["monto"].astype("float64")

        fechas_invalidas = df["fecha"].isna().sum()

        montos_validos = (
            df["monto"].map(math.isfinite)
            & (df["monto"] > 0)
        )

        montos_invalidos = (~montos_validos).sum()

        if fechas_invalidas > 0 or montos_invalidos > 0:

            print("Se han encontrado datos inválidos.")

            df = df.dropna(subset=["fecha"])
            df = df.loc[montos_validos.reindex(df.index)]

        return df

    except (sqlite3.Error, pd.errors.DatabaseError) as error:

        raise RuntimeError(
            "No se pudieron recuperar los gastos."
        ) from error

    finally:

        if conexion is not None:
            conexion.close()


def filtrar_gastos(df, desde, hasta, categorias, monto_min, monto_max):

    condicion_fecha = (

        (df["fecha"].dt.date >= desde)
        &
        (df["fecha"].dt.date <= hasta)
    )

    condicion_categoria = df["categoria"].isin(categorias)

    condicion_monto = (

        (df["monto"] >= monto_min)
        &
        (df["monto"] <= monto_max)
    )

    return df[condicion_fecha & condicion_categoria & condicion_monto]


def sumar_montos(df):

    if df.empty:
        print("Todavia no hay gastos cargados")
        return

    total = df["monto"].sum()

    print(f"El monto total es: ${total:.2f}")


def gastos_por_categoria(df):

    if df.empty:
        print("Todavia no hay gastos cargados")
        return

    total = df.groupby("categoria")["monto"].sum()

    total = total.sort_values(ascending = False)

    total_general = df["monto"].sum()

    if total_general == 0:
        print("El total gastado es cero.")
        return

    porcentajes = total / total_general * 100

    porcentajes = porcentajes.round(2)

    reporte = pd.DataFrame({
        "Monto": total,
        "Porcentaje": porcentajes

    })

    print("\n--- GASTOS POR CATEGORÍA ---")
    print(reporte)


def gastos_por_mes(df):

    if df.empty:
        print("Todavia no hay gastos cargados")
        return

    periodos = df["fecha"].dt.to_period("M")

    total_mensual = df.groupby(periodos)["monto"].sum()

    total_mensual = total_mensual.sort_index(ascending=True)

    print("\n--- GASTOS POR MES ---")

    print(total_mensual)
    


def pedir_anio():

   while True:
       anio = input(" Ingrese el año (AAAA), Enter = actual:  ").strip()

       if anio == "":
         return date.today().year

       try:
         
         anio = int(anio)
         if anio > date.today().year:
            print("Error: El año no puede ser futuro.")
            continue

         elif anio < 1:
             print("Error, el año no puede ser 0 o menor a 0")
             continue

         return anio

       except ValueError:
           print("ERROR: ingrese un año valido AAAA")


def pedir_mes():

    while True:

        mes = input(" Ingrese el mes (mm), Enter = actual: ").strip()

        if mes == "":
            return date.today().month

        try:
            mes = int(mes)
            if mes > 12 or mes < 1:
                print(" ERROR: El Mes no puede ser menor a 1 y tampoco mayor a 12 ")
                continue
                

            return mes 

        except ValueError:
            print("ERROR: Ingrese un número entero entre 1 y 12.")

           

def detalles_por_mes(df):

    if df.empty:
        print("Todavia no hay gastos cargados")
        return

    anio = pedir_anio()
    mes = pedir_mes()

    condicion = (df["fecha"].dt.year == anio) & (df["fecha"].dt.month == mes)
    gastos_filtrados = df[condicion]

    if gastos_filtrados.empty:
        print("No hay gastos")
        return

    total = gastos_filtrados["monto"].sum()
    
    print(f"\n--- DETALLE DE GASTOS {anio}-{mes:02d} ---")

    print(gastos_filtrados)

    print(f"El monto total del mes es: ${total:.2f}")
       


def mostrar_menu():

    print("--- GESTOR DE GASTOS ---")

    print("\n--- Bienvenido al sistema de gestion de gastos ---")

    for numero, nombre in OPCIONES_MENU.items():
        print(f"{numero} - {nombre}")


def menu_gastos(usuario_id):


    while True:
        mostrar_menu()

        texto_menu = input("Seleccione una opción del menú: ").strip()

        if texto_menu == "":
            print("Error: No se ha ingresado ninguna opción.")
            continue

        try:
            opcion = int(texto_menu)

        except ValueError:
            print("Error: Debe ingresar un número válido.")
            continue

        try:


            if opcion not in OPCIONES_MENU:
                print("Error: La opción seleccionada no existe.")
                continue

            if opcion == 1:
                gasto_ingresado = cargar_gastos()

                if gasto_ingresado is not None:
                    guardar_gasto_sqlite(gasto_ingresado, usuario_id)

            elif opcion == 2:
                df = leer_gastos_sqlite(usuario_id)
                sumar_montos(df)

            elif opcion == 3:
                df = leer_gastos_sqlite(usuario_id)
                gastos_por_categoria(df)

            elif opcion == 4:
                df = leer_gastos_sqlite(usuario_id)
                gastos_por_mes(df)

            elif opcion == 5:
                df = leer_gastos_sqlite(usuario_id)
                detalles_por_mes(df)

            elif opcion == 6:
                print("La sesion ha sido cerrada correctamente")
                return

        except RuntimeError as error:
            print(f"Error: {error}")


        input("\nPresioná Enter para volver al menú...")



def menu_autenticacion():

    while True:

        print("--- GESTOR DE GASTOS ---")

        print("1 Iniciar Sesion")
        print("2 Registrarse")
        print("3 Salir")


        texto_menu = input("Seleccione una opción del menú: ").strip()

        if texto_menu == "":
            print("Error: No se ha ingresado ninguna opción.")
            continue

        try:
            opcion = int(texto_menu)

        except ValueError:
            print("Error: Debe ingresar un número válido.")
            continue

        if opcion == 1:

            nombre_usuario = input("Ingrese su usuario: ").strip()
            password = getpass("Ingrese su contraseña: ")
            ok, mensaje, usuario_id = verificar_login(nombre_usuario, password)
            print(mensaje)
            if ok:
                return usuario_id

        elif opcion == 2:

            usuario_nuevo = input("Ingrese un nombre de usuario para registrarse: ").strip()
            password_nueva = getpass("Coloque una contraseña valida: ")

            ok, mensaje = registrar_usuario(usuario_nuevo, password_nueva)

            print(mensaje)

        elif opcion == 3:
            return None

        else:
            print("La opcion ingresada no es valida")
            continue



def main():

    inicializar_db()

    while True:

        usuario_id = menu_autenticacion()

        if usuario_id is None:

            print("Gracias por utilizar el gestor de gastos.")
            break

        menu_gastos(usuario_id)

if __name__ == "__main__":
    main()
