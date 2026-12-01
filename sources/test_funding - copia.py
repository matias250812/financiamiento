from funding_search import analizar_pagina

organismos = [

    (
        "Wellcome Trust",
        "https://wellcome.org/grant-funding"
    ),

    (
        "HFSP",
        "https://www.hfsp.org/funding"
    )

]

for nombre, url in organismos:

    print("\n----------------------")

    resultado = analizar_pagina(nombre, url)

    print(resultado)

input("\nPresione ENTER para finalizar...")