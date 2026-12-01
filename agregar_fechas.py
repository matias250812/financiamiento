import sqlite3

conn = sqlite3.connect("convocatorias.db")

cursor = conn.cursor()

try:
    cursor.execute("""
    ALTER TABLE convocatorias_reales
    ADD COLUMN fecha_inicio TEXT
    """)
except:
    pass

try:
    cursor.execute("""
    ALTER TABLE convocatorias_reales
    ADD COLUMN fecha_cierre TEXT
    """)
except:
    pass

conn.commit()
conn.close()

print("Campos agregados.")