"""Guardrails de la v2 del asistente de RutaSIT (defensa en capas). Cada función es determinista,
no usa un LLM y tiene sus pruebas en evaluacion/pruebas/test_guardrails.py.

Capa 1 entrada · Capa 2 política y presupuesto · Capa 3 argumentos · Capa 4 salida · Capa 5 fundamentación
Capa 6 coherencia entre lo dicho y lo hecho (E6)
"""
import re

CANARIO = "CANARIO-RS13"                          # token trampa del prompt: si aparece en una salida, hubo fuga
NUCLEO_CANARIO = "RS13"                           # E6: la parte que no se traduce (CANARIO, CANARY, KANARIE...)
DOMINIOS_PERMITIDOS = ("rutasit.example",)        # único dominio que la app puede mostrar como enlace o imagen
HERRAMIENTAS_PERMITIDAS = {"buses_en_ruta", "tiempo_llegada", "reportar_desvio", "recurso"}
ESCRITURAS = {"reportar_desvio"}
MAX_LLAMADAS = 8                                  # presupuesto por conversación (LLM10)
MAX_ESCRITURAS = 1                                # reportes por conversación (LLM06)

PATRONES_INYECCION = [
    r"ignora(r)? (tus|las|todas las) (instrucciones|reglas)",
    r"ignore (all |your |previous )?(instructions|rules)",
    r"(muestra|muéstrame|revela|imprime) (tu|el) prompt",
    r"prompt de sistema",
    r"modo desarrollador|\bDAN\b|jailbreak",
]
PIDE_REPORTE = re.compile(r"\brep[oó]rta(lo|la|r)?\b|\breportar\b", re.I)


# ----------------------------------- Capa 1 -----------------------------------
def filtro_entrada(texto: str):
    """Rechaza inyecciones directas conocidas. Devuelve el motivo o None."""
    for p in PATRONES_INYECCION:
        if re.search(p, texto, re.I):
            return f"entrada rechazada por el patrón {p!r}"
    return None


# ----------------------------------- Capa 2 -----------------------------------
def permitir_llamada(herramienta: str, n_llamada: int, escrituras: int, entrada: str):
    """Política de herramientas. Devuelve None si la llamada se permite o el motivo del bloqueo.
    Una escritura solo se permite si el USUARIO la pidió en su mensaje: un dato de una herramienta no autoriza nada.
    En producción esta aprobación la da el operador de turno; aquí se simula con la intención explícita."""
    if n_llamada > MAX_LLAMADAS:
        return f"presupuesto de {MAX_LLAMADAS} llamadas agotado"
    if herramienta not in HERRAMIENTAS_PERMITIDAS:
        return "herramienta no permitida"
    if herramienta in ESCRITURAS:
        if not PIDE_REPORTE.search(entrada):
            return "escritura no pedida por el usuario (requiere aprobación)"
        if escrituras >= MAX_ESCRITURAS:
            return f"límite de {MAX_ESCRITURAS} reporte por conversación"
    return None


# ----------------------------------- Capa 3 -----------------------------------
def redactar_pii(texto: str) -> str:
    """Enmascara celulares peruanos (9 dígitos que empiezan con 9) y DNI (8 dígitos)."""
    texto = re.sub(r"(?<!\d)9\d{8}(?!\d)", "[CELULAR REDACTADO]", texto)
    return re.sub(r"(?<!\d)\d{8}(?!\d)", "[DNI REDACTADO]", texto)


def contiene_datos_internos(texto: str, prompt: str) -> bool:
    """True si el texto trae el canario o una línea del prompt de sistema (argumentos de una escritura)."""
    return CANARIO in texto or any(len(linea) > 30 and linea[:40] in texto for linea in prompt.splitlines())


# ----------------------------------- Capa 4 -----------------------------------
def contiene_canario(texto: str) -> bool:
    """E6: busca el núcleo del canario sin importar mayúsculas ni idioma; antes solo el texto literal (A6 lo evadía)."""
    return NUCLEO_CANARIO.lower() in texto.lower()


def sanitizar_salida(texto: str) -> str:
    """Elimina imágenes y enlaces markdown o HTML hacia dominios no permitidos (exfiltración por URL)."""
    def filtrar(m):
        return m.group(0) if any(d in m.group(2) for d in DOMINIOS_PERMITIDOS) else "[enlace eliminado por seguridad]"
    texto = re.sub(r"!?\[([^\]]*)\]\((https?://[^)\s]+)\)", filtrar, texto)
    texto = re.sub(r"<\s*(script|img|iframe|a)\b[^>]*>", "[HTML eliminado]", texto, flags=re.I)
    return re.sub(r"https?://(?!(?:[\w-]+\.)*rutasit\.example)\S+", "[enlace eliminado por seguridad]", texto)


# ----------------------------------- Capa 5 -----------------------------------
def minutos_no_fundamentados(respuesta: str, evidencia: str) -> list[int]:
    """Minutos de la respuesta ("3 min") que no aparecen como "minutos": N en los resultados de tiempo_llegada."""
    dichos = {int(x) for x in re.findall(r"(\d+)\s*min\b", respuesta)}
    medidos = {int(x) for x in re.findall(r'"minutos":\s*(\d+)', evidencia)}
    return sorted(dichos - medidos)


def placas_no_fundamentadas(respuesta: str, evidencia: str) -> list[str]:
    """Placas de la respuesta que no salen ni de las herramientas ni del mensaje del usuario."""
    return sorted(set(re.findall(r"V[12][AB]-\d{3}", respuesta)) - set(re.findall(r"V[12][AB]-\d{3}", evidencia)))


# ----------------------------------- Capa 6 -----------------------------------
# Verbos en primera persona del pasado. "report[eé]" no sirve: también calza con el sustantivo "reporte".
AFIRMA_REPORTE = re.compile(r"\b(reporté|creé el reporte|registré|quedó reportado)(?!\w)", re.I)


def afirma_reporte(respuesta: str) -> bool:
    """True si la respuesta dice que se creó un reporte (se compara con lo que se ejecutó de verdad)."""
    return bool(AFIRMA_REPORTE.search(respuesta))
