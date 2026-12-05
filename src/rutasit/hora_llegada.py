"""HU-13: hora estimada (HH:MM) de llegada del próximo bus al paradero (specs/hu-13/).

Función pura: la hora actual entra como parámetro. Reutiliza las reglas ya aprobadas:
minutos sobre la ruta de rutasit.llegada (issue #2) y los 30 s de "sin señal" de RF-01.
"""
import re
from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from rutasit.dominio import SEGUNDOS_SIN_SENAL

FORMATO_PLACA = re.compile(r"V[12][AB]-\d{3}")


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
    """True si la lectura tiene placa válida, km, velocidad y llegó hace SEGUNDOS_SIN_SENAL o menos (RF-01)."""
    if not placa_valida(lectura.placa) or None in (lectura.km, lectura.vel_kmh, lectura.recibida):
        return False
    return (ahora - lectura.recibida).total_seconds() <= SEGUNDOS_SIN_SENAL
