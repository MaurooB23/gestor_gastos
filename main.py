
from datetime import date, datetime
import pandas as pd
import os

ARCHIVO_CSV = "gastos.csv"
MONTO_ALTO = 1000000    
MAX_DESCRIPCION = 200




CATEGORIAS = {
    1: "Transporte",
    2: "Cuentas y servicios",
    3: "Alquiler",
    4: "Supermercado",
    5: "Entretenimiento",
    6: "Salidas y compras",
    7: "Otros",
}




def pedir_monto():
    monto = 0
    while monto <= 0:

        try:
            texto_monto = input("Ingrese el monto que gasto: ").strip()
            if texto_monto == "":
                print("Error: Debe ingresar un monto.")
                continue

           
            texto_monto = texto_monto.replace(",", ".")

           
            monto = float(texto_monto)

            if monto < 0:
                print("El monto ingresado no puede ser negativo")

            elif monto == 0:
                print("El monto debe ser mayor a 0")

            elif monto >= MONTO_ALTO:
                print(F"El monto no puede superar los {MONTO_ALTO}")
                monto = 0
            else:
               
                monto = round(monto, 2)

        except ValueError:
            print("Error: Debe ingresar un número, no letras.")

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




def guardar_gasto(gasto):
    df = pd.DataFrame([gasto])
    archivo_existente = os.path.exists(ARCHIVO_CSV)
    try:
        df.to_csv(
            ARCHIVO_CSV,
            mode="a",
            index= False,
            encoding= "utf-8",
            header=not archivo_existente
        )
    except PermissionError:
        print("Cerrá el archivo e intentá de nuevo.")

    else:
       print("Dato guardado correctamente")


gasto_ingresado = cargar_gastos()

if gasto_ingresado is not None:
    guardar_gasto(gasto_ingresado)