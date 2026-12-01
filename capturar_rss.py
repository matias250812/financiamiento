# Lee las fuentes RSS/web, analiza con IA (Ollama) las entradas nuevas
# y las guarda en la tabla "convocatorias". Lo que muestra la página de inicio.
#
# Uso (desde la carpeta del proyecto):  python capturar_rss.py
# En el servidor lo ejecuta radar-captura.service todos los días.

import time

from database import init_db
from services.rss_reader import get_rss_entries


inicio = time.time()

init_db()

nuevas = get_rss_entries()

print("\n===================================")
print(f"Entradas nuevas analizadas : {len(nuevas)}")
print(f"Tiempo total               : {time.time() - inicio:.0f} s")
print("===================================")
