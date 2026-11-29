"""Pruebas de normalización humana para la fase 2."""

from normalizar import (
    TABLA_SINONIMOS,
    expandir_abreviaturas,
    normalizar_decimal,
    normalizar_estado,
    normalizar_texto,
)


def casos_texto():
    resultado = normalizar_texto("  Ventiladores sí giran, mide 127,5 V.  ")
    return [
        ("texto original conservado", resultado["original"], "  Ventiladores sí giran, mide 127,5 V.  "),
        ("acentos eliminados", resultado["minusculas"], "ventiladores si giran, mide 127.5 v."),
        ("mayusculas", resultado["mayusculas"], "VENTILADORES SI GIRAN, MIDE 127.5 V."),
    ]


def casos_decimales():
    return [
        ("coma decimal", normalizar_decimal("127,5"), "127.5"),
        ("punto decimal", normalizar_decimal("127.5"), "127.5"),
        ("miles sin cambio", normalizar_decimal("1,200 V"), "1,200 V"),
    ]


def casos_abreviaturas():
    return [
        ("voltios", expandir_abreviaturas("127 voltios"), "127 volt"),
        ("volts", expandir_abreviaturas("127 volts"), "127 volt"),
        ("V con punto", expandir_abreviaturas("127 V."), "127 volt"),
        ("Celsius", expandir_abreviaturas("95 °C"), "95 grados_celsius"),
    ]


def casos_estados():
    pruebas = []
    variantes_si = (
        "si", "sí", "sip", "claro", "afirmativo", "correcto", "positivo",
        "si, claro", "afirmativo", "por supuesto",
    )
    variantes_no = (
        "no", "nop", "negativo", "falso", "desconectado",
        "no gira", "sin giro", "sin respuesta",
    )

    for variante in variantes_si:
        for sufijo in range(5):
            texto = variante if sufijo == 0 else f"{variante}."
            obtenido = normalizar_estado(texto)
            pruebas.append((f"estado positivo {texto}", obtenido, "si"))

    for variante in variantes_no:
        for sufijo in range(5):
            texto = variante if sufijo == 0 else f"{variante}."
            obtenido = normalizar_estado(texto)
            pruebas.append((f"estado negativo {texto}", obtenido, "no"))

    for variante in TABLA_SINONIMOS["encendido"]:
        pruebas.append((f"estado encendido {variante}", normalizar_estado(variante), "encendido"))
    for variante in TABLA_SINONIMOS["apagado"]:
        pruebas.append((f"estado apagado {variante}", normalizar_estado(variante), "apagado"))
    for variante in TABLA_SINONIMOS["detectado"]:
        pruebas.append((f"estado detectado {variante}", normalizar_estado(variante), "detectado"))
    for variante in TABLA_SINONIMOS["no_detectado"]:
        pruebas.append((f"estado no detectado {variante}", normalizar_estado(variante), "no_detectado"))
    return pruebas
