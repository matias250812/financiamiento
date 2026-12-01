import sqlite3

conn = sqlite3.connect("convocatorias.db")

cursor = conn.cursor()

cursor.execute("""

DELETE FROM convocatorias_reales

""")

conn.commit()

print(
    f"Registros eliminados: {cursor.rowcount}"
)

conn.close()

print(
    "Tabla convocatorias_reales vaciada."
)