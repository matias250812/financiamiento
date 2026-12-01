import sqlite3

def init_db():

    conn = sqlite3.connect("convocatorias.db")

    cursor = conn.cursor()

    cursor.execute("""

    CREATE TABLE IF NOT EXISTS convocatorias_reales (

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        organismo TEXT,

        titulo TEXT,

        descripcion TEXT,

        url TEXT UNIQUE,

        area TEXT,

        fecha_detectada TEXT,

        estado TEXT

    )

    """)

    cursor.execute("""

    CREATE TABLE IF NOT EXISTS convocatorias (

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        titulo TEXT,
        fecha TEXT,
        organismo TEXT,
        area TEXT,
        resumen TEXT,
        link TEXT,
        es_convocatoria TEXT

    )

    """)

    cursor.execute("""

    CREATE TABLE IF NOT EXISTS convocatorias_detectadas (

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        organismo TEXT,
        url TEXT,
        status INTEGER,
        palabras_clave INTEGER,
        parece_convocatoria TEXT,
        fecha TEXT

    )

    """)

    cursor.execute("""

    CREATE TABLE IF NOT EXISTS enlaces_detectados (

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        organismo TEXT,
        url TEXT,
        fecha TEXT

    )

    """)

    conn.commit()
    conn.close()
def guardar_resultado(resultado):

    conn = sqlite3.connect("convocatorias.db")

    cursor = conn.cursor()

    cursor.execute("""

    SELECT COUNT(*)

    FROM convocatorias_detectadas

    WHERE organismo = ?
    AND url = ?
    AND status = ?

    """, (

        resultado["organismo"],
        resultado["url"],
        resultado["status"]

    ))

    existe = cursor.fetchone()[0]

    if existe == 0:

        cursor.execute("""

        INSERT INTO convocatorias_detectadas (

            organismo,
            url,
            status,
            palabras_clave,
            parece_convocatoria,
            fecha

        )

        VALUES (?, ?, ?, ?, ?, datetime('now'))

        """, (

            resultado["organismo"],
            resultado["url"],
            resultado["status"],
            resultado["palabras_clave"],
            str(resultado["parece_convocatoria"])

        ))

        conn.commit()

        print("Nuevo registro guardado.")

    else:

        print("Registro duplicado. No se guarda.")

    conn.close()
def obtener_resultados():

    conn = sqlite3.connect("convocatorias.db")

    cursor = conn.cursor()

    cursor.execute("""

    SELECT
        organismo,
        status,
        palabras_clave,
        parece_convocatoria,
        fecha
    FROM convocatorias_detectadas

    ORDER BY id DESC

    """)

    resultados = cursor.fetchall()

    conn.close()

    return resultados

def guardar_enlace(organismo, url):

    conn = sqlite3.connect("convocatorias.db")

    cursor = conn.cursor()

    cursor.execute("""

    SELECT COUNT(*)

    FROM enlaces_detectados

    WHERE url = ?

    """, (url,))

    existe = cursor.fetchone()[0]

    if existe == 0:

        cursor.execute("""

        INSERT INTO enlaces_detectados (

            organismo,
            url,
            fecha

        )

        VALUES (?, ?, datetime('now'))

        """, (

            organismo,
            url

        ))

        conn.commit()

        print("Enlace guardado.")

    else:

        print("Enlace duplicado.")

    conn.close()
def obtener_enlaces():

    conn = sqlite3.connect("convocatorias.db")

    cursor = conn.cursor()

    cursor.execute("""

    SELECT
        organismo,
        url,
        fecha

    FROM enlaces_detectados

    ORDER BY id DESC

    """)

    enlaces = cursor.fetchall()

    conn.close()

    return enlaces
def guardar_convocatoria(
    organismo,
    titulo,
    descripcion,
    url,
    area,
    estado="Pendiente",
    fecha_inicio=None,
    fecha_cierre=None
):

    conn = sqlite3.connect("convocatorias.db")

    cursor = conn.cursor()

    try:

        cursor.execute("""

        INSERT INTO convocatorias_reales (

            organismo,
            titulo,
            descripcion,
            url,
            area,
            fecha_detectada,
            estado,
            fecha_inicio,
            fecha_cierre

        )

        VALUES (

            ?, ?, ?, ?, ?,
            datetime('now'),
            ?,?,?

        )

        """, (

            organismo,
            titulo,
            descripcion,
            url,
            area,
            estado,
            fecha_inicio,
            fecha_cierre

        ))

        conn.commit()

        print("Convocatoria guardada.")

    except sqlite3.IntegrityError:

        print("Convocatoria duplicada.")

    conn.close()
def obtener_analisis_ia(limite=100):

    # Noticias RSS/web analizadas por la IA (tabla "convocatorias"),
    # para la página de inicio.

    conn = sqlite3.connect("convocatorias.db")

    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    cursor.execute("""

    SELECT
        titulo,
        fecha,
        es_convocatoria,
        organismo,
        area,
        link,
        resumen

    FROM convocatorias

    ORDER BY id DESC

    LIMIT ?

    """, (limite,))

    resultados = [dict(fila) for fila in cursor.fetchall()]

    conn.close()

    return resultados
def obtener_convocatorias():

    conn = sqlite3.connect("convocatorias.db")

    cursor = conn.cursor()

    cursor.execute("""

    SELECT
        organismo,
        titulo,
        area,
        estado,
        url,
        fecha_detectada,
        fecha_inicio,
        fecha_cierre

    FROM convocatorias_reales

    ORDER BY id DESC

    """)

    resultados = cursor.fetchall()

    conn.close()

    return resultados
