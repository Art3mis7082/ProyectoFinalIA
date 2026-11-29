"""Capa de normalización humana separada de la extracción de hechos.

Esta capa conserva el texto original y genera representaciones deterministas
para mayúsculas, acentos, decimales, unidades y estados equivalentes.
La fase 3 añade alcance de negación e incertidumbre sin extraer entidades completas.
"""
import re
import unicodedata


TABLA_SINONIMOS = {
    "si": (
        "si", "sip", "sí", "claro", "afirmativo", "correcto", "positivo",
        "enciende", "encendido", "prendido", "activo", "gira", "girando",
        "responde", "detecta", "detectado", "habilitado", "por supuesto",
    ),
    "no": (
        "no", "nop", "negativo", "falso", "apagado", "apaga", "apaga solo",
        "desconectado", "detenido", "no gira", "sin giro", "sin respuesta",
        "no detecta", "sin deteccion",
    ),
    "encendido": (
        "encendido", "encendida", "prendido", "prendida", "en marcha",
        "activo", "funcionando",
    ),
    "apagado": (
        "apagado", "apagada", "no enciende", "no prende", "sin actividad",
        "detenido",
    ),
    "detectado": (
        "detectado", "detectada", "detecta", "encontrado", "con conexion",
        "con red",
    ),
    "no_detectado": (
        "no detectado", "no detectada", "no detecta", "sin detectar",
        "sin conexion", "sin red",
    ),
}

ABREVIATURAS_MEDIDA = {
    r"\bv\.\b": "volt",
    r"\bv\b": "volt",
    r"\bvolts?\b": "volt",
    r"\bvoltios?\b": "volt",
    r"\bcentigrados?\b": "grados_celsius",
    r"\bcelsius\b": "grados_celsius",
    r"\bc\b": "grados_celsius",
}

PATRONES_OBSERVACIONES = {
    "chispazo": ["CHISPA", "CHISPAZO", "CHISPAZOS", "CORTO"],
    "reinicios": ["REINICIA", "REINICIOS", "REINICIANDO", "SE REINICIA"],
    "apagado_solo": ["APAGA SOLO", "SE APAGA", "APAGADO REPENTINO"],
    "pantalla_azul": ["PANTALLA AZUL", "BSOD", "PANTALLAZO AZUL"],
    "ram_instalada": ["TIENE RAM", "TIENE TODAS LAS RAMS", "RAM INSTALADA", "MEMORIA INSTALADA"],
    "pila_bios_ok": ["PILA DE LA BIOS", "PILA NUEVA", "BATERIA CMOS OK"],
    "continuidad_cable_red": ["CONTINUIDAD", "CONTINUIDAD DEL CABLE", "CONTINUIDAD EN EL CABLE"],
}

ESTADOS_OBSERVACION = (
    "confirmado",
    "negado",
    "desconocido",
    "dudoso",
    "contradictorio",
)

NEGACIONES_EXPLICITAS = (
    "NO", "NUNCA", "SIN", "NINGUN", "NINGUNA", "NI SIQUIERA",
)

NEGACIONES_IMPLICITAS = (
    "NO HUBO", "NO HAY", "NO SE VE", "NO ME SALE", "NO ARRANCA",
    "NO PRENDE", "NO ENCIENDE", "NO GIRA", "NO RESPONDE",
    "DESCARTADO", "DESCARTADA", "AUSENTE",
)

INCERTIDUMBRES = (
    "CREO", "PARECE", "TAL VEZ", "QUIZA", "QUIZAS", "POSIBLEMENTE",
    "PROBABLEMENTE", "NO ESTOY SEGURO", "NO SE SI", "PODRIA",
)


def _texto_base(texto):
    if not isinstance(texto, str):
        raise TypeError("El texto a normalizar debe ser una cadena.")
    nfkd = unicodedata.normalize("NFD", texto)
    sin_acentos = "".join(c for c in nfkd if unicodedata.category(c) != "Mn")
    return sin_acentos


def normalizar_texto(texto):
    """Devuelve el texto original junto con su representación normalizada."""
    if not isinstance(texto, str):
        raise TypeError("El texto a normalizar debe ser una cadena.")

    sin_acentos = _texto_base(texto)
    minusculas = normalizar_decimal(
        " ".join(re.sub(r"[^A-Za-z0-9,.\s]", " ", sin_acentos).lower().split())
    )
    mayusculas = normalizar_decimal(
        " ".join(re.sub(r"[^A-Za-z0-9,.\s]", " ", sin_acentos).upper().split())
    )
    return {
        "original": texto,
        "minusculas": minusculas,
        "mayusculas": mayusculas,
        "decimal": normalizar_decimal(minusculas),
    }


def normalizar_entrada(texto):
    """Mantiene compatibilidad y devuelve la representación mayúscula existente."""
    return normalizar_texto(texto)["mayusculas"]


def normalizar_decimal(texto):
    """Convierte separadores decimales españoles a punto sin extraer entidades."""
    sin_acentos = _texto_base(texto)
    convertido = sin_acentos
    convertido = re.sub(
        r"(?<!\d)(\d+),(\d{1,2})(?!\d)",
        r"\1.\2",
        convertido,
    )
    return " ".join(convertido.split())


def expandir_abreviaturas(texto):
    """Expande unidades y abreviaturas habituales de medición."""
    resultado = normalizar_decimal(_texto_base(texto)).lower()
    resultado = re.sub(r"°\s*", " ", resultado)
    for patron, reemplazo in sorted(ABREVIATURAS_MEDIDA.items(), key=lambda item: -len(item[0])):
        resultado = re.sub(patron, reemplazo, resultado)
    resultado = re.sub(r"[.,;:!?]+$", "", resultado)
    resultado = re.sub(r"\s+", " ", resultado).strip()
    return resultado


def normalizar_estado(texto):
    """Convierte estados positivos, negativos y de detección a valores estándar."""
    limpio = normalizar_decimal(_texto_base(texto)).lower()
    limpio = " ".join(re.sub(r"[^a-z0-9\s]", " ", limpio).split())

    for canonico in ("no_detectado", "apagado", "detectado", "encendido", "no", "si"):
        variantes = TABLA_SINONIMOS[canonico]
        if any(re.search(r"(^| )" + re.escape(_texto_base(v).lower()) + r"( |$)", limpio)
               for v in variantes):
            if canonico == "no":
                return "no"
            if canonico == "si":
                return "si"
            return canonico
    return "desconocido"


def extraer_hechos(texto):
    """Busca hechos confirmados o negados conocidos en las observaciones."""
    observaciones = analizar_observaciones(texto)
    encontrados = {}
    for hecho, dato in observaciones.items():
        if dato["estado"] == "confirmado":
            encontrados[hecho] = "si"
        elif dato["estado"] == "negado":
            encontrados[hecho] = "no"
    return encontrados


def _fragmentos_evidencia(texto_normalizado):
    """Separa el texto en fragmentos pequeños sin cambiar el texto original."""
    fragmentado = re.split(r"[,;.?!]+|\b(?:PERO|Y|ADEMAS|TAMBIEN)\b", texto_normalizado)
    return [fragmento.strip() for fragmento in fragmentado if fragmento.strip()]


def _coincide_variante(fragmento, variante):
    variante = variante.strip()
    if not variante:
        return False
    return re.search(r"(^| )" + re.escape(variante) + r"( |$)", f" {fragmento} ") is not None


def _estado_fragmento(fragmento):
    """Clasifica uno o varios fragmentos con alcance local a una coincidencia."""
    tiene_incertidumbre = any(
        re.search(r"(^| )" + re.escape(marca) + r"( |$)", f" {fragmento} ")
        for marca in INCERTIDUMBRES
    )
    if tiene_incertidumbre:
        return "dudoso"

    tiene_negacion = any(
        re.search(r"(^| )" + re.escape(marca) + r"( |$)", f" {fragmento} ")
        for marca in NEGACIONES_EXPLICITAS + NEGACIONES_IMPLICITAS
    )
    if tiene_negacion:
        return "negado"

    return "confirmado"


def analizar_observaciones(texto):
    """Asocia cada síntoma conocido con estado, evidencia y confianza.

    Los hechos dudosos o contradictorios no se aceptan como hechos positivos.
    Esta función no extrae mediciones ni nuevos campos del texto.
    """
    if not texto or not texto.strip():
        return {}

    limpio = normalizar_entrada(texto)
    fragmentos = _fragmentos_evidencia(limpio)
    resultado = {}

    for hecho, variantes in PATRONES_OBSERVACIONES.items():
        coincidencias = []
        for fragmento in fragmentos:
            if any(_coincide_variante(fragmento, variante) for variante in variantes):
                coincidencias.append((fragmento, _estado_fragmento(fragmento)))

        if not coincidencias:
            continue

        estados = {estado for _, estado in coincidencias}
        if len(estados) > 1:
            estado = "contradictorio"
            confianza = 0.0
        elif "dudoso" in estados:
            estado = "dudoso"
            confianza = 0.35
        elif "negado" in estados:
            estado = "negado"
            confianza = 0.9
        else:
            estado = "confirmado"
            confianza = 0.95

        evidencias = [fragmento for fragmento, _ in coincidencias]
        resultado[hecho] = {
            "estado": estado,
            "polaridad": "negativa" if estado == "negado" else (
                "positiva" if estado == "confirmado" else "indeterminada"
            ),
            "confianza": confianza,
            "evidencia": evidencias[0],
            "evidencias": evidencias,
        }

    return resultado
