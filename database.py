import sqlite3

def get_connection():
    return sqlite3.connect("simulaciones.db", check_same_thread=False)

def crear_tabla():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS simulaciones (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        usuario TEXT,
        fecha TEXT,
        tipo_mercancia TEXT,
        valor_cif REAL,
        impuestos REAL,
        costo_total REAL
    )
    """)

    conn.commit()
    conn.close()
