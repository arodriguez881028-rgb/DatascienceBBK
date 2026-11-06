import sqlite3
import os

DB_PATH = "cervezas.db"

def crear_bbdd():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    # Crear tablas
    cur.executescript("""
    CREATE TABLE cervezas (
        CodC TEXT PRIMARY KEY, Envase TEXT, Capacidad REAL, Stock INTEGER
    );
    CREATE TABLE bares (
        CodB TEXT PRIMARY KEY, Cif TEXT, Nombre TEXT, Localidad TEXT
    );
    CREATE TABLE empleados (
        CodE INTEGER PRIMARY KEY, Nombre TEXT, Sueldo INTEGER
    );
    CREATE TABLE reparto (
        CodE INTEGER, CodB TEXT, CodC TEXT, Fecha TEXT, Cantidad INTEGER,
        PRIMARY KEY (CodE, CodB, CodC, Fecha)
    );
    """)

    # Insertar datos (extraídos de tu archivo .md)
    cur.executemany("INSERT INTO cervezas VALUES (?,?,?,?)", [
        ("01", "Botella", 0.2, 3600), ("02", "Botella", 0.33, 1200),
        ("03", "Lata", 0.33, 2400), ("04", "Botella", 1.0, 288),
        ("05", "Barril", 60.0, 30),
    ])
    cur.executemany("INSERT INTO bares VALUES (?,?,?,?)", [
        ("001", "11111111X", "Stop", "Villa Botijo"),
        ("002", "22222222Y", "Las Vegas", "Villa Botijo"),
        ("003", None, "Club Social", "Las Ranas"),
        ("004", "33333333Z", "Otra Ronda", "La Esponja"),
    ])
    cur.executemany("INSERT INTO empleados VALUES (?,?,?)", [
        (1, "Prudencio Caminero", 120000), (2, "Vicente Merario", 110000),
        (3, "Valentin Siempre", 100000),
    ])
    # Fechas convertidas a formato YYYY-MM-DD para comparaciones
    cur.executemany("INSERT INTO reparto VALUES (?,?,?,?,?)", [
        (1, "001", "01", "2005-10-21", 240), (1, "001", "02", "2005-10-21", 48),
        (1, "002", "03", "2005-10-22", 60), (1, "004", "05", "2005-10-22", 4),
        (2, "002", "03", "2005-10-22", 48), (2, "002", "05", "2005-10-23", 2),
        (2, "004", "01", "2005-10-23", 480), (2, "004", "02", "2005-10-24", 72),
        (3, "003", "03", "2005-10-24", 48), (3, "003", "04", "2005-10-25", 20),
    ])

    conn.commit()
    conn.close()
    print(f"✅ Base de datos '{DB_PATH}' creada correctamente.")

if __name__ == "__main__":
    crear_bbdd()