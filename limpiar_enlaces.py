import sqlite3

conn = sqlite3.connect("convocatorias.db")

cursor = conn.cursor()

cursor.execute("""

DELETE FROM enlaces_detectados

""")

eliminados = cursor.rowcount

conn.commit()

conn.close()

print(f"Registros eliminados: {eliminados}")
print("Tabla enlaces_detectados vaciada.")