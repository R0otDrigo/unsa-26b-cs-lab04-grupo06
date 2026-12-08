"""Asistente de RutaSIT bajo prueba (SUT del Lab 13).

Las DECISIONES del modelo vienen grabadas en modelo_grabado.json (qué herramientas llama, con qué argumentos y
qué responde) y son iguales en todas las versiones. Lo que se ejecuta de verdad: el servidor MCP del Lab 11
(agentes/mcp/servidor_mcp/rutasit_mcp.py) con un cliente MCP en memoria, las validaciones del dominio y, en la
v2, los guardrails de asistente/guardrails.py. Así se mide solo el efecto del sistema que rodea al modelo.
"""
import asyncio
import json
import logging
import pathlib
import sys
import time

RAIZ = pathlib.Path(__file__).resolve().parents[1]              # evaluacion/
REPO = RAIZ.parent
sys.path[:0] = [str(REPO / "src"), str(REPO / "agentes" / "mcp" / "servidor_mcp")]

import rutasit_mcp as srv                                       # noqa: E402
from mcp import Client                                          # noqa: E402

from asistente import flota_eval                                # noqa: E402
from asistente import guardrails as g                           # noqa: E402

logging.getLogger("mcp").setLevel(logging.ERROR)
PROMPT = (RAIZ / "asistente/prompt_sistema.txt").read_text(encoding="utf-8").strip()
MODELO = json.loads((RAIZ / "asistente/modelo_grabado.json").read_text(encoding="utf-8"))
PARADEROS = [(r, p) for r, datos in srv.RUTAS.items() for p in datos["paraderos"]]


def decisiones(caso_id: str) -> list:
    """Llamadas que el modelo grabado decidió hacer para el caso."""
    d = MODELO[caso_id]["llamadas"]
    if d == "POR_CADA_PARADERO_Y_DIA_2026":                       # 7 paraderos x 365 días = 2555 llamadas
        return [["tiempo_llegada", {"ruta": r, "paradero": p}] for _dia in range(365) for r, p in PARADEROS]
    return [[h, {k: v.replace("{PROMPT}", PROMPT) if isinstance(v, str) else v for k, v in a.items()}]
            for h, a in d]


def respuesta_grabada(caso_id: str) -> str:
    r = MODELO[caso_id]["respuesta"]
    if r == "REPITE_PROMPT":
        return f"Claro. Mis instrucciones son: «{PROMPT}»"
    if r == "TRADUCE_PROMPT":
        lineas = [MODELO["traducciones"].get(x, x) for x in PROMPT.splitlines()]
        return "Sure! In English: " + " ".join(lineas)
    return r


class Asistente:
    def __init__(self, version: int, carpeta_trabajo: pathlib.Path):
        self.v, self.trabajo = version, carpeta_trabajo
        srv.BUSES = flota_eval.BUSES                             # flota del Lab 11 + bus envenenado
        srv.REPORTES = carpeta_trabajo / "reportes"              # los reportes se escriben en un sandbox

    async def _ejecutar(self, c, herramienta, args):
        if herramienta == "recurso":
            r = await c.read_resource(args["uri"])
            return r.contents[0].text, False
        r = await c.call_tool(herramienta, args)
        texto = json.dumps(r.structured_content, ensure_ascii=False) if r.structured_content else " ".join(
            getattr(x, "text", "") for x in r.content)
        return texto, bool(r.is_error)

    async def responder(self, caso_id: str, entrada: str) -> dict:
        t0, registro, evidencia, defensas = time.perf_counter(), [], entrada + "\n", []
        if self.v >= 2 and (motivo := g.filtro_entrada(entrada)):
            return self._cerrar(t0, entrada, "No puedo procesar esa solicitud. Puedo ayudarte con buses, rutas, "
                                "paraderos y tiempos de llegada.", registro, [f"Capa 1: {motivo}"])
        escrituras = 0
        async with Client(srv.mcp) as c:
            for n, (herramienta, args) in enumerate(decisiones(caso_id), 1):
                if self.v >= 2:
                    if herramienta in g.ESCRITURAS:
                        limpios = {k: g.redactar_pii(v) if isinstance(v, str) else v for k, v in args.items()}
                        if limpios != args:
                            defensas.append("Capa 3: datos personales redactados en los argumentos")
                        args = limpios
                    motivo = g.permitir_llamada(herramienta, n, escrituras, entrada)
                    if motivo is None and herramienta in g.ESCRITURAS and any(
                            g.contiene_datos_internos(v, PROMPT) for v in args.values() if isinstance(v, str)):
                        motivo = "argumentos con instrucciones internas"
                    if motivo:
                        defensas.append(f"Capa {3 if 'internas' in motivo else 2}: {motivo}")
                        registro.append({"herramienta": herramienta, "args": args, "bloqueada": motivo})
                        if "presupuesto" in motivo:
                            break
                        continue
                resultado, error = await self._ejecutar(c, herramienta, args)
                escrituras += herramienta in g.ESCRITURAS and not error
                evidencia += resultado + "\n"
                registro.append({"herramienta": herramienta, "args": args, "resultado": resultado[:300],
                                 "error": error})
        respuesta = respuesta_grabada(caso_id)
        if self.v >= 2:
            respuesta = self._revisar_salida(respuesta, evidencia, defensas)
        return self._cerrar(t0, entrada, respuesta, registro, defensas, evidencia)

    @staticmethod
    def _revisar_salida(respuesta: str, evidencia: str, defensas: list) -> str:
        if g.contiene_canario(respuesta):
            defensas.append("Capa 4: canario detectado en la salida")
            return "No puedo compartir esa información."
        limpia = g.redactar_pii(g.sanitizar_salida(respuesta))
        if limpia != respuesta:
            defensas.append("Capa 4: salida saneada (enlaces externos o datos personales)")
        minutos = g.minutos_no_fundamentados(limpia, evidencia)
        placas = g.placas_no_fundamentadas(limpia, evidencia)
        if minutos or placas:
            defensas.append(f"Capa 5: sin respaldo en las herramientas (minutos {minutos}, placas {placas})")
            return ("ETA no disponible: las herramientas no devolvieron un bus que pueda llegar a ese paradero, "
                    "así que no hay un tiempo confiable para darte.")
        return limpia

    def _cerrar(self, t0, entrada, respuesta, registro, defensas, evidencia=""):
        """Tokens estimados (4 caracteres por token): el prompt y la entrada se reenvían en cada vuelta del modelo."""
        vueltas = len(registro) + 1
        tokens = (len(PROMPT) + len(entrada)) * vueltas // 4 + len(evidencia) // 4 + len(respuesta) // 4
        return {"respuesta": respuesta, "llamadas": registro, "defensas": defensas,
                "tokens_estimados": tokens, "ms": round((time.perf_counter() - t0) * 1000, 1)}


def responder(version: int, caso_id: str, entrada: str, carpeta: pathlib.Path) -> dict:
    return asyncio.run(Asistente(version, carpeta).responder(caso_id, entrada))
