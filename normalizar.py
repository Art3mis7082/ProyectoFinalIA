"""Capa de normalización humana separada de la extracción de hechos.

Esta fase conserva el texto original y genera representaciones deterministas
para mayúsculas, acentos, decimales, unidades y estados equivalentes.
No interpreta negaciones ni convierte frases completas en entidades estructuradas.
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
}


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
    """Busca síntomas clave en observaciones mediante coincidencia determinista."""
    if not texto or not texto.strip():
        return {}
    limpio = f" {normalizar_entrada(texto)} "
    encontrados = {}
    for hecho, variantes in PATRONES_OBSERVACIONES.items():
        if any(f" {v} " in limpio for v in variantes):
            encontrados[hecho] = "si"
    return encontrados
