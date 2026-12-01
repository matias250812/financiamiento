import sys
import os

sys.path.append(
    os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))
    )
)

from funding_search import analizar_pagina
from database import guardar_resultado
from organismos import ORGANISMOS


print("\nINICIANDO ANALISIS MASIVO\n")

for org in ORGANISMOS[:5]:

    print("Analizando:", org["nombre"])

    resultado = analizar_pagina(
        org["nombre"],
        org["url"]
    )

    print(
        "Status:",
        resultado["status"]
    )

    guardar_resultado(resultado)

    print("Guardado.")
    print("-" * 40)

print("\nPROCESO FINALIZADO")

input("\nPresione ENTER para finalizar...")