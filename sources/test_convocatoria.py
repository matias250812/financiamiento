import sys
import os

sys.path.append(
    os.path.dirname(
        os.path.dirname(__file__)
    )
)

from database import guardar_convocatoria
from database import guardar_convocatoria

guardar_convocatoria(
    "Templeton Foundation",
    "Apply for Grant",
    "Funding opportunities for research projects",
    "https://www.templeton.org/grants/apply-for-grant",
    "Multidisciplinario"
)

print("Convocatoria cargada.")