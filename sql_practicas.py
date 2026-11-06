import sqlite3
import os

# 1. Ruta al archivo de la base de datos
# Asegúrate de que 'chinook.db' está en la misma carpeta que este script
db_path = "chinook.db"

# Comprobación rápida de que el archivo existe
if not os.path.exists(db_path):
    print(f"Error: No se encuentra el archivo '{db_path}'.")
    print("Descárgalo de https://www.sqlitetutorial.net/sqlite-sample-database/ y guárdalo en esta carpeta.")
else:
    # 2. Conectar a la base de datos
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        print("Conexión exitosa a la base de datos Chinook.")

        # 3. Definir la consulta SQL (la que estábamos practicando)
        # Contar cuántas canciones tiene el artista 'AC/DC'
        sql_query = """
        SELECT COUNT(*) AS num_canciones_ACDC
        FROM tracks t
        JOIN albums  al ON al.AlbumId  = t.AlbumId
        JOIN artists ar ON ar.ArtistId = al.ArtistId
        WHERE ar.Name = 'AC/DC';
        """

        # 4. Ejecutar la consulta y obtener el resultado
        cursor.execute(sql_query)
        resultado = cursor.fetchone() # fetchone() porque esperamos una sola fila

        # 5. Mostrar el resultado
        if resultado:
            print(f"AC/DC tiene {resultado[0]} canciones en la base de datos.")
        else:
            print("No se encontraron resultados.")

    except sqlite3.Error as e:
        print(f"Error de SQLite: {e}")

    finally:
        # 6. Cerrar la conexión (buena práctica)
        if 'conn' in locals():
            conn.close()
            print("Conexión cerrada.")