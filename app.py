from flask import send_file
from openpyxl import Workbook
from flask import Flask, render_template
from config.diccionario import expandir_busqueda
from flask import jsonify
from config.diccionario import DICCIONARIO



from database import (
    init_db,
    obtener_resultados,
    obtener_enlaces,
    obtener_convocatorias,
    obtener_analisis_ia
)
from sources.organismos import ORGANISMOS
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer
)

from reportlab.lib.styles import getSampleStyleSheet



app = Flask(__name__)



@app.route("/diccionario")
def diccionario():

    return jsonify(DICCIONARIO)
init_db()



@app.route("/")
def home():

    # Sólo lee lo ya analizado. El análisis con IA lo hace
    # capturar_rss.py (timer diario), no la petición web.
    convocatorias = obtener_analisis_ia()

    total_organismos = len(ORGANISMOS)

    total_enlaces = len(obtener_enlaces())

    total_convocatorias = len(obtener_convocatorias())

    return render_template(

        "index.html",

        convocatorias=convocatorias,

        total_organismos=total_organismos,

        total_enlaces=total_enlaces,

        total_convocatorias=total_convocatorias

    )

@app.route("/organismos")
def organismos():

    return render_template(
        "organismos.html",
        organismos=ORGANISMOS
    )
@app.route("/resultados")
def resultados():

    resultados = obtener_resultados()

    return render_template(
        "resultados.html",
        resultados=resultados
    )
@app.route("/enlaces")
def enlaces():

    enlaces = obtener_enlaces()

    return render_template(
        "enlaces.html",
        enlaces=enlaces
    )
@app.route("/convocatorias")
def convocatorias():

    convocatorias = obtener_convocatorias()

    return render_template(
        "convocatorias.html",
        convocatorias=convocatorias
    )
@app.route("/exportar_excel")
def exportar_excel():

    convocatorias = obtener_convocatorias()

    wb = Workbook()
    ws = wb.active

    ws.title = "Convocatorias"

    ws.append([
        "Organismo",
        "Título",
        "Área",
        "Estado",
        "URL",
        "Fecha detectada",
        "Fecha inicio",
        "Fecha cierre"
    ])

    for c in convocatorias:

        ws.append([
            c[0],
            c[1],
            c[2],
            c[3],
            c[4],
            c[5],
            c[6],
            c[7]
        ])

    archivo = "convocatorias.xlsx"

    wb.save(archivo)

    return send_file(
        archivo,
        as_attachment=True
    )
@app.route("/exportar_pdf")
def exportar_pdf():

    convocatorias = obtener_convocatorias()

    archivo = "convocatorias.pdf"

    doc = SimpleDocTemplate(archivo)

    estilos = getSampleStyleSheet()

    contenido = []

    contenido.append(
        Paragraph(
            "Convocatorias Científicas Detectadas",
            estilos["Title"]
        )
    )

    contenido.append(
        Spacer(1, 12)
    )

    for c in convocatorias:

        texto = f"""
        <b>Organismo:</b> {c[0]}<br/>
        <b>Título:</b> {c[1]}<br/>
        <b>Área:</b> {c[2]}<br/>
        <b>Estado:</b> {c[3]}<br/>
        <b>Fecha inicio:</b> {c[6]}<br/>
        <b>Fecha cierre:</b> {c[7]}<br/>
        <b>URL:</b> {c[4]}
        """

        contenido.append(
            Paragraph(
                texto,
                estilos["BodyText"]
            )
        )

        contenido.append(
            Spacer(1, 10)
        )

    doc.build(contenido)

    return send_file(
        archivo,
        as_attachment=True
    )
print("RUTA EXPORTAR REGISTRADA")
if __name__ == "__main__":
    app.run(debug=True)
