"""Pruebas de negación e incertidumbre para la fase 3."""

from normalizar import analizar_observaciones, extraer_hechos


def casos_negacion():
    casos = [
        ("no hubo chispazo", "chispazo", "negado", "no"),
        ("no me sale pantalla azul", "pantalla_azul", "negado", "no"),
        ("sin continuidad", "continuidad_cable_red", "negado", "no"),
        ("no hay reinicios", "reinicios", "negado", "no"),
        ("hubo un chispazo", "chispazo", "confirmado", "si"),
        ("me sale pantalla azul", "pantalla_azul", "confirmado", "si"),
    ]
    pruebas = []
    for texto, hecho, estado, hecho_esperado in casos:
        analizado = analizar_observaciones(texto)
        obtenido = extraer_hechos(texto)
        pruebas.append((
            f"{texto}: estado",
            analizado[hecho]["estado"],
            estado,
        ))
        pruebas.append((
            f"{texto}: hecho",
            obtenido.get(hecho),
            hecho_esperado,
        ))
        pruebas.append((
            f"{texto}: tiene evidencia",
            bool(analizado[hecho]["evidencia"]),
            True,
        ))
    return pruebas


def casos_incertidumbre():
    casos = [
        ("creo que hubo chispazo", "chispazo"),
        ("tal vez haya reinicios", "reinicios"),
        ("parece que me sale pantalla azul", "pantalla_azul"),
        ("probablemente no haya continuidad", "continuidad_cable_red"),
    ]
    pruebas = []
    for texto, hecho in casos:
        analizado = analizar_observaciones(texto)
        obtenido = extraer_hechos(texto)
        pruebas.append((f"{texto}: estado dudoso", analizado[hecho]["estado"], "dudoso"))
        pruebas.append((f"{texto}: no se crea hecho", obtenido.get(hecho), None))
        pruebas.append((f"{texto}: confianza reducida", analizado[hecho]["confianza"] < 0.5, True))
    return pruebas


def casos_contradiccion():
    texto = "Hubo un chispazo, pero luego dijeron que no hubo chispazo"
    analizado = analizar_observaciones(texto)
    obtenido = extraer_hechos(texto)
    return [
        ("contradiccion detectada", analizado["chispazo"]["estado"], "contradictorio"),
        ("evidencia preservada", bool(analizado["chispazo"]["evidencias"]), True),
        ("contradiccion no activa positivo", obtenido.get("chispazo"), None),
    ]
