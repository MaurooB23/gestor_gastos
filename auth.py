import hashlib
import secrets
import hmac
import sqlite3


ITERACIONES = 600000
MIN_USUARIO = 3
MAX_USUARIO = 30
MIN_PASSWORD = 15
MAX_PASSWORD = 128

from database import obtener_conexion

def generar_salt():

    salt = secrets.token_hex(16)

    return salt


def generar_hash(password, salt):

    password_bytes = password.encode("utf-8")
    salt_bytes = bytes.fromhex(salt)

    resultado = hashlib.pbkdf2_hmac(
        "sha256",
        password_bytes,
        salt_bytes,
        ITERACIONES
    )

    return resultado.hex()


def validar_usuario(nombre_usuario):

    usuario = nombre_usuario.strip()

    if usuario == "":
        return False, "El nombre de usuario no puede estar vacío."

    if len(usuario) > MAX_USUARIO:
        return False, "El nombre de usuario no puede superar los 30 caracteres"

    if len(usuario) < MIN_USUARIO:
        return False, "El nombre de usuario no puede ser menos a 3 caracteres"

    if not usuario.replace("_", "").isalnum():
        return False, "El nombre de usario contiene caracteres no permitidos"

    return True, "Nombre de usuario válido."


def validar_password(password):

    if password.strip() == "":
        return False, "La contraseña no puede estar vacia"

    if len(password) < MIN_PASSWORD:
        return False, f"La contraseña no puede tener menos de {MIN_PASSWORD} caracteres"

    if len(password) > MAX_PASSWORD:
        return False, f"La contraseña no puede tener mas de {MAX_PASSWORD} caracteres"

    return True, "La contraseña es valida"



def registrar_usuario(nombre_usuario, password):

    usuario = nombre_usuario.strip()

    valido, mensaje = validar_usuario(usuario)

    if not valido:
        return False, mensaje

    

    valido, mensaje = validar_password(password)

    if not valido:
        return False, mensaje


    conexion = None

    try:

        conexion = obtener_conexion()

        cursor = conexion.execute(

            "SELECT id FROM usuarios WHERE nombre_usuario = ?",
            (usuario,)

        )

        usuario_existente = cursor.fetchone()

        if usuario_existente is not None:
            return False, "El nombre de usuario ya está registrado."

        salt = generar_salt()
        password_hash = generar_hash(password, salt)

        conexion.execute("""
                INSERT INTO usuarios (nombre_usuario, password_hash, salt)
                VALUES (?, ?, ?)
            """, (usuario, password_hash, salt))

        conexion.commit()

        return True, "El usuario se ha registrado correctamente."


    except sqlite3.IntegrityError:

        if conexion is not None:
            conexion.rollback()

        return False, "No se pudo registrar el usuario. Posible usuario duplicado."

    except sqlite3.Error:

        if conexion is not None:
            conexion.rollback()

        return False, "Ocurrió un error en la base de datos."


    finally:
        if conexion is not None:
            conexion.close()



def verificar_login(nombre_usuario, password):

    usuario = nombre_usuario.strip()

    conexion = None

    try:

        conexion = obtener_conexion()

        cursor = conexion.execute("""
            SELECT id, password_hash, salt
            FROM usuarios
            WHERE nombre_usuario = ?
        """, (usuario,))

        resultado = cursor.fetchone()

        if resultado is None:
            return False, "Usuario o contraseña incorrectos.", None

        usuario_id, hash_guardado, salt_guardado = resultado

        hash_ingresado = generar_hash(password, salt_guardado)

        if hmac.compare_digest(hash_ingresado, hash_guardado):
            return True, "Inicio de sesión correcto.", usuario_id

        return False, "Usuario o contraseña incorrectos.", None

    except sqlite3.Error:

        return False, "Ocurrió un error en la base de datos.", None

    finally:

        if conexion is not None:
            conexion.close()
     



    