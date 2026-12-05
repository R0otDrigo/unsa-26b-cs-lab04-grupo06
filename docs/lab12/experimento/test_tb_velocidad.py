"""Experimento E6 · T-B: velocidad promedio de una ruta con GPS vigente.
Implementar en src/rutasit/exp_velocidad.py una función
    velocidad_promedio(lecturas, ahora: datetime) -> float | None
Correr:  $env:PYTHONPATH="src"; python -m pytest -q docs/lab12/experimento/test_tb_velocidad.py
Reglas: usa solo lecturas vigentes (las mismas reglas de rutasit.hora_llegada.lectura_vigente); por cada placa
toma la lectura más reciente; ignora velocidades negativas; redondea a 1 decimal; sin datos devuelve None."""
import importlib
import os
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Optional

mod = importlib.import_module(os.environ.get("MODULO_TB", "rutasit.exp_velocidad"))
LIMA = timezone(timedelta(hours=-5))
AHORA = datetime(2026, 11, 26, 7, 52, tzinfo=LIMA)


@dataclass
class Lectura:
    placa: str
    km: Optional[float]
    vel_kmh: Optional[float]
    recibida: Optional[datetime]


def hace(s):
    return AHORA - timedelta(seconds=s)


def test_promedio_de_buses_vigentes():
    lecturas = [Lectura("V1A-123", 1.4, 24.0, hace(5)), Lectura("V1A-456", 3.1, 20.0, hace(8))]
    assert mod.velocidad_promedio(lecturas, AHORA) == 22.0


def test_ignora_lecturas_vencidas_e_invalidas():
    lecturas = [Lectura("V1A-123", 1.4, 24.0, hace(5)), Lectura("V1A-456", 3.1, 80.0, hace(40)),
                Lectura("=CMD()", 2.0, 90.0, hace(1)), Lectura("V1B-111", None, 30.0, hace(1))]
    assert mod.velocidad_promedio(lecturas, AHORA) == 24.0


def test_una_lectura_por_placa_la_mas_reciente():
    lecturas = [Lectura("V1A-123", 1.0, 10.0, hace(20)), Lectura("V1A-123", 1.4, 24.0, hace(2)),
                Lectura("V1A-456", 3.1, 21.0, hace(8))]
    assert mod.velocidad_promedio(lecturas, AHORA) == 22.5


def test_ignora_velocidad_negativa():
    lecturas = [Lectura("V1A-123", 1.4, -5.0, hace(5)), Lectura("V1A-456", 3.1, 20.0, hace(8))]
    assert mod.velocidad_promedio(lecturas, AHORA) == 20.0


def test_sin_datos():
    assert mod.velocidad_promedio([], AHORA) is None
    assert mod.velocidad_promedio([Lectura("V1A-123", 1.4, 24.0, hace(60))], AHORA) is None
