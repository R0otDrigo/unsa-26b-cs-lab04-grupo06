"""HU-13: hora estimada (HH:MM) de llegada del próximo bus al paradero (specs/hu-13/).

Función pura: la hora actual entra como parámetro. Reutiliza las reglas ya aprobadas:
minutos sobre la ruta de rutasit.llegada (issue #2) y los 30 s de "sin señal" de RF-01.
"""
import math
import re
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Optional

from rutasit.dominio import SEGUNDOS_SIN_SENAL
from rutasit.llegada import minutos_hasta_paradero

FORMATO_PLACA = re.compile(r"V[12][AB]-\d{3}")
LIMA = timezone(timedelta(hours=-5), "America/Lima")   # Perú no tiene horario de verano
TOLERANCIA_RELOJ_S = 5          # reloj del GPS adelantado como máximo 5 s; más es un dato no confiable
SIN_BUSES = "No hay buses en servicio hacia este paradero"      # HU-01
NO_DISPONIBLE = "ETA no disponible"                              # HU-01


@dataclass(frozen=True)
class LecturaGps:
    placa: str
    km: Optional[float]
    vel_kmh: Optional[float]
    recibida: Optional[datetime]


@dataclass(frozen=True)
class HoraLlegada:
    disponible: bool
    mensaje: str
    hora: Optional[str] = None
    minutos: Optional[int] = None
    placa: Optional[str] = None
    sin_senal: tuple = ()


def placa_valida(placa) -> bool:
    """Los datos del GPS no son confiables: solo se aceptan placas con el formato V1A-123."""
    return isinstance(placa, str) and FORMATO_PLACA.fullmatch(placa) is not None


def lectura_vigente(lectura, ahora: datetime) -> bool:
    """True si tiene placa válida, km, velocidad y llegó hace SEGUNDOS_SIN_SENAL o menos (RF-01).
    Una hora de recepción más de TOLERANCIA_RELOJ_S en el futuro no es confiable y no cuenta."""
    if not placa_valida(lectura.placa) or None in (lectura.km, lectura.vel_kmh, lectura.recibida):
        return False
    return -TOLERANCIA_RELOJ_S <= (ahora - lectura.recibida).total_seconds() <= SEGUNDOS_SIN_SENAL


def _validar_entradas(km_paradero, ahora) -> None:
    es_numero = isinstance(km_paradero, (int, float)) and not isinstance(km_paradero, bool)
    if not es_numero or not math.isfinite(km_paradero) or km_paradero < 0:
        raise ValueError(f"El km del paradero debe ser finito y >= 0 (recibido: {km_paradero!r})")
    if ahora.tzinfo is None or ahora.utcoffset() is None:
        raise ValueError("'ahora' debe tener zona horaria (America/Lima, UTC-5)")


def _proximo_bus(vigentes, km_paradero):
    """(minutos, placa) del bus que llega primero, o None si todos ya pasaron el paradero."""
    candidatos = [(minutos_hasta_paradero(lec.km, km_paradero, lec.vel_kmh), lec.placa) for lec in vigentes]
    candidatos = [(m, placa) for m, placa in candidatos if m is not None]   # None: ya pasó (issue #2)
    return min(candidatos, default=None)


def estimar_hora_llegada(lecturas, km_paradero: float, ahora: datetime) -> HoraLlegada:
    """Próximo bus que llega al paradero, con la hora estimada HH:MM y los buses sin señal."""
    _validar_entradas(km_paradero, ahora)
    validas = [lec for lec in lecturas if placa_valida(lec.placa)]
    if not validas:
        return HoraLlegada(False, SIN_BUSES)
    vigentes = [lec for lec in validas if lectura_vigente(lec, ahora)]
    con_senal = {lec.placa for lec in vigentes}
    sin_senal = tuple(sorted({lec.placa for lec in validas} - con_senal))
    proximo = _proximo_bus(vigentes, km_paradero)
    if proximo is None:
        return HoraLlegada(False, NO_DISPONIBLE, sin_senal=sin_senal)
    minutos, placa = proximo
    hora = (ahora + timedelta(minutes=minutos)).astimezone(LIMA).strftime("%H:%M")   # hora local
    mensaje = f"El bus {placa} llega a las {hora} ({minutos} min)"
    return HoraLlegada(True, mensaje, hora, minutos, placa, sin_senal)
