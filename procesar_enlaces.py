from database import obtener_enlaces
from sources.extract_convocation import extraer_convocatoria
estadisticas = {

    "procesadas": 0,

    "apertura_con_fecha": 0,

    "apertura_sin_fecha": 0,

    "sin_apertura": 0,

    "cierre_con_fecha": 0,

    "sin_cierre": 0
}

enlaces = obtener_enlaces()

print(f"Total de enlaces: {len(enlaces)}")

for enlace in enlaces:

    organismo = enlace[0]
    url = enlace[1]

    print("\n--------------------------------")
    print("Organismo:", organismo)
    print("URL:", url)

    extraer_convocatoria(
        organismo,
        url,
        estadisticas
    )

print("\n===================================")
print("   RESUMEN DEL PROCESAMIENTO")
print("===================================\n")

print(f"Convocatorias procesadas      : {estadisticas['procesadas']}")
print()

print(f"Aperturas con fecha           : {estadisticas['apertura_con_fecha']}")
print(f"Aperturas sin fecha           : {estadisticas['apertura_sin_fecha']}")
print(f"Sin apertura detectada        : {estadisticas['sin_apertura']}")
print()

print(f"Cierres con fecha             : {estadisticas['cierre_con_fecha']}")
print(f"Sin cierre detectado          : {estadisticas['sin_cierre']}")

print("\n===================================")
print("Proceso finalizado.")
print("===================================")