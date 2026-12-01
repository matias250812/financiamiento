import requests
import json

def analizar_convocatoria(texto):

    prompt = f"""
    Analiza el siguiente contenido.

    IMPORTANTE:
    - Si NO es claramente una convocatoria científica o financiamiento,
      responde "es_convocatoria":"NO"

    - NO inventes datos.
    - Responde SOLO JSON válido.
    - NO uses markdown.
    - NO uses ```json

    Formato:

    {{
      "es_convocatoria": "SI/NO",
      "titulo": "",
      "organismo": "",
      "deadline": "",
      "pais": "",
      "area": "",
      "elegible_argentina": "SI/NO",
      "resumen": ""
    }}

    CONTENIDO:
    {texto}
    """

    try:

        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "qwen2.5:1.5b",
                "prompt": prompt,
                "stream": False
            },
            # Sin timeout, si Ollama se cuelga el proceso espera para siempre.
            timeout=300
        )

        resultado = response.json()

        texto_respuesta = resultado["response"]

    except Exception as e:

        print("ERROR OLLAMA:", e)

        texto_respuesta = f"ERROR al consultar Ollama: {e}"

    texto_respuesta = texto_respuesta.replace("```json", "")
    texto_respuesta = texto_respuesta.replace("```", "")
    texto_respuesta = texto_respuesta.strip()
    try:
        datos = json.loads(texto_respuesta)

    except:
        datos = {
            "es_convocatoria": "ERROR",
            "titulo": "",
            "organismo": "",
            "deadline": "",
            "pais": "",
            "area": "",
            "elegible_argentina": "",
            "resumen": texto_respuesta
        }

    return datos