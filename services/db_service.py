import sqlite3


def existe_convocatoria(titulo):

    # Permite saltear el análisis con IA de lo que ya está guardado.

    conn = sqlite3.connect("convocatorias.db")

    cursor = conn.cursor()

    cursor.execute(
        "SELECT 1 FROM convocatorias WHERE titulo = ? LIMIT 1",
        (titulo,)
    )

    existe = cursor.fetchone() is not None

    conn.close()

    return existe


def guardar_convocatoria(c):

    conn = sqlite3.connect("convocatorias.db")

    cursor = conn.cursor()

    # verificar duplicado por título

    cursor.execute("""

    SELECT id FROM convocatorias
    WHERE titulo = ?

    """, (c["titulo"],))

    existe = cursor.fetchone()

    # si NO existe → guardar

    if not existe:

        cursor.execute("""

        INSERT INTO convocatorias (

            titulo,
            fecha,
            organismo,
            area,
            resumen,
            link,
            es_convocatoria

        )

        VALUES (?, ?, ?, ?, ?, ?, ?)

        """, (

            c["titulo"],
            c["fecha"],
            c["organismo"],
            c["area"],
            c["analisis"].get("resumen"),
            c["link"],
            c["es_convocatoria"]

        ))

        conn.commit()

        print("GUARDADO:", c["titulo"])

    else:

        print("DUPLICADO:", c["titulo"])

    conn.close()