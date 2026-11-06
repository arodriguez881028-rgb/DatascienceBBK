import sqlite3
import os

# Archivo donde se guarda la base de datos
basedatos = "cervezas.db"


# ------------------------------------------------------------
# Crear la base de datos y meter los datos iniciales
# ------------------------------------------------------------
def crear_basedatos():
    # Si ya existe el archivo, lo borramos para empezar limpio
    if os.path.exists(basedatos):
        os.remove(basedatos)

    conexion = sqlite3.connect(basedatos)
    cursor = conexion.cursor()

    # Creamos las 4 tablas
    cursor.executescript("""
    CREATE TABLE cervezas (
        codigo     TEXT PRIMARY KEY,
        envase     TEXT NOT NULL,
        capacidad  REAL NOT NULL,
        stock      INTEGER NOT NULL
    );

    CREATE TABLE bares (
        codigo     TEXT PRIMARY KEY,
        cif        TEXT,
        nombre     TEXT NOT NULL,
        localidad  TEXT NOT NULL
    );

    CREATE TABLE empleados (
        codigo     INTEGER PRIMARY KEY,
        nombre     TEXT NOT NULL,
        sueldo     INTEGER NOT NULL
    );

    CREATE TABLE reparto (
        cod_empleado  INTEGER NOT NULL,
        cod_bar       TEXT NOT NULL,
        cod_cerveza   TEXT NOT NULL,
        fecha         TEXT NOT NULL,
        cantidad      INTEGER NOT NULL,
        PRIMARY KEY (cod_empleado, cod_bar, cod_cerveza, fecha)
    );
    """)

    # Metemos las cervezas
    cursor.executemany("INSERT INTO cervezas VALUES (?,?,?,?)", [
        ("01", "Botella", 0.2,  3600),
        ("02", "Botella", 0.33, 1200),
        ("03", "Lata",    0.33, 2400),
        ("04", "Botella", 1.0,  288),
        ("05", "Barril",  60.0, 30),
    ])

    # Metemos los bares
    cursor.executemany("INSERT INTO bares VALUES (?,?,?,?)", [
        ("001", "11111111X", "Stop",        "Villa Botijo"),
        ("002", "22222222Y", "Las Vegas",   "Villa Botijo"),
        ("003", None,        "Club Social", "Las Ranas"),
        ("004", "33333333Z", "Otra Ronda",  "La Esponja"),
    ])

    # Metemos los empleados
    cursor.executemany("INSERT INTO empleados VALUES (?,?,?)", [
        (1, "Prudencio Caminero", 120000),
        (2, "Vicente Merario",    110000),
        (3, "Valentin Siempre",   100000),
    ])

    # Metemos los repartos (fechas en formato YYYY-MM-DD)
    cursor.executemany("INSERT INTO reparto VALUES (?,?,?,?,?)", [
        (1, "001", "01", "2005-10-21", 240),
        (1, "001", "02", "2005-10-21", 48),
        (1, "002", "03", "2005-10-22", 60),
        (1, "004", "05", "2005-10-22", 4),
        (2, "002", "03", "2005-10-22", 48),
        (2, "002", "05", "2005-10-23", 2),
        (2, "004", "01", "2005-10-23", 480),
        (2, "004", "02", "2005-10-24", 72),
        (3, "003", "03", "2005-10-24", 48),
        (3, "003", "04", "2005-10-25", 20),
    ])

    conexion.commit()
    conexion.close()
    print("Base de datos creada correctamente.")


# ------------------------------------------------------------
# Función para lanzar una consulta y devolver los resultados
# ------------------------------------------------------------
def lanzar_consulta(sql, parametros=()):
    conexion = sqlite3.connect(basedatos)
    cursor = conexion.cursor()
    cursor.execute(sql, parametros)
    resultados = cursor.fetchall()
    nombres_columnas = [col[0] for col in cursor.description] if cursor.description else []
    conexion.close()
    return nombres_columnas, resultados


# ------------------------------------------------------------
# Función para imprimir el resultado de una consulta
# ------------------------------------------------------------
def mostrar_resultado(titulo, sql, parametros=()):
    print("\n" + "=" * 70)
    print(titulo)
    print("=" * 70)
    columnas, filas = lanzar_consulta(sql, parametros)
    print(" | ".join(columnas))
    print("-" * 70)
    for fila in filas:
        print(" | ".join(str(valor) for valor in fila))
    print(f"({len(filas)} fila(s))")


# ------------------------------------------------------------
# Los 10 ejercicios
# ------------------------------------------------------------
def ejercicios():

    # 1. Empleados que repartieron al bar Stop entre el 17 y el 23 de octubre
    mostrar_resultado("1. Empleados que repartieron al bar Stop (17-23 oct 2005)", """
        SELECT DISTINCT e.nombre
        FROM empleados e
        JOIN reparto r ON r.cod_empleado = e.codigo
        JOIN bares   b ON b.codigo = r.cod_bar
        WHERE b.nombre = 'Stop'
          AND r.fecha BETWEEN '2005-10-17' AND '2005-10-23'
        ORDER BY e.nombre;
    """)

    # 2. Bares que han recibido botella de menos de 1 litro
    mostrar_resultado("2. Bares con cerveza botella < 1L (ordenados por localidad)", """
        SELECT DISTINCT b.cif, b.nombre, b.localidad
        FROM bares b
        JOIN reparto  r ON r.cod_bar = b.codigo
        JOIN cervezas c ON c.codigo = r.cod_cerveza
        WHERE c.envase = 'Botella'
          AND c.capacidad < 1
        ORDER BY b.localidad;
    """)

    # 3. Repartos hechos por Prudencio Caminero
    mostrar_resultado("3. Repartos de Prudencio Caminero", """
        SELECT b.nombre AS bar, c.envase, c.capacidad, r.fecha, r.cantidad
        FROM reparto r
        JOIN empleados e ON e.codigo = r.cod_empleado
        JOIN bares     b ON b.codigo = r.cod_bar
        JOIN cervezas  c ON c.codigo = r.cod_cerveza
        WHERE e.nombre = 'Prudencio Caminero'
        ORDER BY r.fecha;
    """)

    # 4. Bares a los que se les ha repartido botella de 0.2 o 0.33
    mostrar_resultado("4. Bares con botella de 0.2 o 0.33", """
        SELECT DISTINCT b.codigo, b.nombre
        FROM bares b
        JOIN reparto  r ON r.cod_bar = b.codigo
        JOIN cervezas c ON c.codigo = r.cod_cerveza
        WHERE c.envase = 'Botella'
          AND c.capacidad IN (0.2, 0.33)
        ORDER BY b.nombre;
    """)

    # 5. Empleados que han repartido botella tanto a Stop como a Las Vegas
    mostrar_resultado("5. Empleados que repartieron botella a Stop y Las Vegas", """
        SELECT e.nombre
        FROM empleados e
        WHERE EXISTS (
            SELECT 1
            FROM reparto r
            JOIN bares    b ON b.codigo = r.cod_bar
            JOIN cervezas c ON c.codigo = r.cod_cerveza
            WHERE r.cod_empleado = e.codigo
              AND b.nombre = 'Stop'
              AND c.envase = 'Botella'
        )
        AND EXISTS (
            SELECT 1
            FROM reparto r
            JOIN bares    b ON b.codigo = r.cod_bar
            JOIN cervezas c ON c.codigo = r.cod_cerveza
            WHERE r.cod_empleado = e.codigo
              AND b.nombre = 'Las Vegas'
              AND c.envase = 'Botella'
        )
        ORDER BY e.nombre;
    """)

    # 6. Número de viajes de cada empleado fuera de Villa Botijo
    mostrar_resultado("6. Viajes por empleado fuera de Villa Botijo", """
        SELECT e.nombre, COUNT(*) AS num_viajes
        FROM empleados e
        JOIN reparto r ON r.cod_empleado = e.codigo
        JOIN bares   b ON b.codigo = r.cod_bar
        WHERE b.localidad <> 'Villa Botijo'
        GROUP BY e.codigo, e.nombre
        ORDER BY num_viajes DESC;
    """)

    # 7. Bar que más litros ha comprado
    mostrar_resultado("7. Bar que más litros ha comprado", """
        SELECT b.nombre, b.localidad,
               ROUND(SUM(c.capacidad * r.cantidad), 2) AS litros
        FROM bares b
        JOIN reparto  r ON r.cod_bar = b.codigo
        JOIN cervezas c ON c.codigo = r.cod_cerveza
        GROUP BY b.codigo, b.nombre, b.localidad
        ORDER BY litros DESC
        LIMIT 1;
    """)

    # 8. Bares que han comprado todos los tipos de botella de menos de 1 litro
    mostrar_resultado("8. Bares que han comprado todos los tipos de botella < 1L", """
        SELECT b.nombre
        FROM bares b
        JOIN reparto  r ON r.cod_bar = b.codigo
        JOIN cervezas c ON c.codigo = r.cod_cerveza
        WHERE c.envase = 'Botella' AND c.capacidad < 1
        GROUP BY b.codigo, b.nombre
        HAVING COUNT(DISTINCT c.codigo) = (
            SELECT COUNT(*) FROM cervezas
            WHERE envase = 'Botella' AND capacidad < 1
        )
        ORDER BY b.nombre;
    """)

    # 9. Subir un 5% al empleado que más días ha trabajado
    mostrar_resultado("9. Empleado con más días trabajados (antes del UPDATE)", """
        SELECT e.codigo, e.nombre, COUNT(DISTINCT r.fecha) AS dias
        FROM empleados e
        JOIN reparto r ON r.cod_empleado = e.codigo
        GROUP BY e.codigo, e.nombre
        ORDER BY dias DESC
        LIMIT 1;
    """)

    conexion = sqlite3.connect(basedatos)
    cursor = conexion.cursor()
    cursor.execute("""
        UPDATE empleados
        SET sueldo = sueldo * 1.05
        WHERE codigo = (
            SELECT codigo FROM (
                SELECT e.codigo, COUNT(DISTINCT r.fecha) AS dias
                FROM empleados e
                JOIN reparto r ON r.cod_empleado = e.codigo
                GROUP BY e.codigo
                ORDER BY dias DESC
                LIMIT 1
            )
        );
    """)
    conexion.commit()
    conexion.close()
    mostrar_resultado("9b. Sueldos después del UPDATE", "SELECT * FROM empleados ORDER BY codigo;")

    # 10. Insertar un reparto nuevo de Vicente Merario al bar Stop
    conexion = sqlite3.connect(basedatos)
    cursor = conexion.cursor()
    cursor.execute("""
        INSERT INTO reparto (cod_empleado, cod_bar, cod_cerveza, fecha, cantidad)
        VALUES (
            (SELECT codigo FROM empleados WHERE nombre = 'Vicente Merario'),
            (SELECT codigo FROM bares     WHERE nombre = 'Stop'),
            (SELECT codigo FROM cervezas  WHERE envase = 'Lata' AND capacidad = 0.33),
            '2005-10-26',
            48
        );
    """)
    conexion.commit()
    conexion.close()
    mostrar_resultado("10. Repartos de Vicente Merario después del INSERT", """
        SELECT r.* FROM reparto r
        JOIN empleados e ON e.codigo = r.cod_empleado
        WHERE e.nombre = 'Vicente Merario'
        ORDER BY r.fecha;
    """)


# ------------------------------------------------------------
# Programa principal
# ------------------------------------------------------------
if __name__ == "__main__":
    crear_basedatos()
    ejercicios()