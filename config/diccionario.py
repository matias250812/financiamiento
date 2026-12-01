import json
from pathlib import Path

RUTA = Path("config/diccionario_busqueda.json")


def cargar_diccionario():

    with open(RUTA, encoding="utf-8") as f:

        return json.load(f)


DICCIONARIO = cargar_diccionario()


def expandir_busqueda(texto):

    texto = texto.lower().strip()

    palabras = [texto]

    if texto in DICCIONARIO:

        palabras.extend(DICCIONARIO[texto])

    return palabras