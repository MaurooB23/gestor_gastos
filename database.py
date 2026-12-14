import sqlite3
from pathlib import Path

ARCHIVO_DB = Path(__file__).resolve().parent / "gastos.db"

def obtener_conexion():

    conexion = sqlite3.connect(ARCHIVO_DB)

    conexion.execute("PRAGMA foreign_keys = ON")

    return conexion


def inicializar_db():

    conexion = obtener_conexion()

    try:
        conexion.execute("""

            CREATE TABLE IF NOT EXISTS usuarios(
	        id INTEGER PRIMARY KEY,
	        nombre_usuario TEXT NOT NULL UNIQUE,
	        password_hash TEXT NOT NULL,
	        salt TEXT NOT NULL
	
            );

       """)

        conexion.execute("""

            CREATE TABLE IF NOT EXISTS gastos(
            id INTEGER PRIMARY  KEY,
            fecha TEXT NOT NULL,
            monto REAL NOT NULL CHECK (monto > 0),
            categoria TEXT NOT NULL,
            descripcion TEXT NOT NULL,
            usuario_id INTEGER NOT NULL,
            FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
            
            );

        """)

        conexion.commit()

    finally:

        conexion.close()