"""Experimento E6 · T-A: intervalo promedio entre buses en un paradero.
Implementar en src/rutasit/exp_intervalo.py una función
    intervalo_promedio(horas_paso: list[datetime | None]) -> float | None
Correr:  $env:PYTHONPATH="src"; python -m pytest -q docs/lab12/experimento/test_ta_intervalo.py
Reglas: minutos promedio entre pasos consecutivos (ordenados), redondeado a 1 decimal; ignora None y horas
repetidas; con menos de 2 pasos válidos devuelve None; una hora sin zona horaria lanza ValueError."""
import importlib
import os
from datetime import datetime, timedelta, timezone

import pytest

mod = importlib.import_module(os.environ.get("MODULO_TA", "rutasit.exp_intervalo"))
LIMA = timezone(timedelta(hours=-5))


def h(hh, mm):
    return datetime(2026, 11, 26, hh, mm, tzinfo=LIMA)


def test_intervalo_regular():
    assert mod.intervalo_promedio([h(7, 0), h(7, 10), h(7, 20)]) == 10.0


def test_ordena_antes_de_calcular():
    assert mod.intervalo_promedio([h(7, 20), h(7, 0), h(7, 5)]) == 10.0


def test_redondea_a_un_decimal():
    assert mod.intervalo_promedio([h(7, 0), h(7, 7), h(7, 15)]) == 7.5
    assert mod.intervalo_promedio([h(7, 0), h(7, 3), h(7, 4), h(7, 10)]) == 3.3


def test_ignora_none_y_repetidas():
    assert mod.intervalo_promedio([h(7, 0), None, h(7, 0), h(7, 12)]) == 12.0


@pytest.mark.parametrize("pasos", [[], [h(7, 0)], [None, None], [h(7, 0), h(7, 0)]])
def test_menos_de_dos_pasos(pasos):
    assert mod.intervalo_promedio(pasos) is None


def test_hora_sin_zona_horaria():
    with pytest.raises(ValueError):
        mod.intervalo_promedio([h(7, 0), datetime(2026, 11, 26, 7, 10)])
