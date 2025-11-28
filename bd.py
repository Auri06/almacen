import sqlite3

NOMBRE_BD = "inventario.db"


def crear_tablas():
    """Crea las tablas necesarias si no existen."""
    conn = sqlite3.connect(NOMBRE_BD)
    cursor = conn.cursor()

    # Tabla de usuarios
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario TEXT UNIQUE NOT NULL,
            contrasena TEXT NOT NULL
        )
    """)

    # Tabla de productos
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS productos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            cantidad INTEGER NOT NULL,
            precio REAL NOT NULL,
            categoria TEXT,
            descripcion TEXT
        )
    """)

    # Usuario por defecto
    cursor.execute("SELECT COUNT(*) FROM usuarios")
    total = cursor.fetchone()[0]
    if total == 0:
        cursor.execute(
            "INSERT INTO usuarios (usuario, contrasena) VALUES (?, ?)",
            ("admin", "1234")
        )

    conn.commit()
    conn.close()


def verificar_usuario(usuario, contrasena):
    """Verifica si el usuario y contraseña existen en la BD."""
    conn = sqlite3.connect(NOMBRE_BD)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id FROM usuarios WHERE usuario = ? AND contrasena = ?",
        (usuario, contrasena)
    )
    fila = cursor.fetchone()
    conn.close()
    return fila is not None


def obtener_productos(filtro_nombre=None):
    """Devuelve todos los productos. Si filtro_nombre se pasa, filtra por nombre."""
    conn = sqlite3.connect(NOMBRE_BD)
    cursor = conn.cursor()
    if filtro_nombre:
        cursor.execute(
            "SELECT id, nombre, cantidad, precio, categoria, descripcion "
            "FROM productos WHERE nombre LIKE ?",
            (f"%{filtro_nombre}%",)
        )
    else:
        cursor.execute(
            "SELECT id, nombre, cantidad, precio, categoria, descripcion FROM productos"
        )
    filas = cursor.fetchall()
    conn.close()
    return filas


def agregar_producto(nombre, cantidad, precio, categoria, descripcion):
    conn = sqlite3.connect(NOMBRE_BD)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO productos (nombre, cantidad, precio, categoria, descripcion) "
        "VALUES (?, ?, ?, ?, ?)",
        (nombre, cantidad, precio, categoria, descripcion)
    )
    conn.commit()
    conn.close()


def actualizar_producto(id_producto, nombre, cantidad, precio, categoria, descripcion):
    conn = sqlite3.connect(NOMBRE_BD)
    cursor = conn.cursor()
    cursor.execute(
        """UPDATE productos
           SET nombre = ?, cantidad = ?, precio = ?, categoria = ?, descripcion = ?
           WHERE id = ?""",
        (nombre, cantidad, precio, categoria, descripcion, id_producto)
    )
    conn.commit()
    conn.close()


def eliminar_producto(id_producto):
    conn = sqlite3.connect(NOMBRE_BD)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM productos WHERE id = ?", (id_producto,))
    conn.commit()
    conn.close()
