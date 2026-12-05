"""HU-13 · Hora estimada de llegada al paradero (specs/hu-13/spec.md).
Escritas ANTES del código (T1). La variable de entorno MODULO elige qué versión probar:
por defecto rutasit.hora_llegada; en E5, los borradores de borrador_ia/."""
import importlib
import math
import os
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Optional

import pytest

mod = importlib.import_module(os.environ.get("MODULO", "rutasit.hora_llegada"))

LIMA = timezone(timedelta(hours=-5))
AHORA = datetime(2026, 11, 26, 7, 52, 0, tzinfo=LIMA)
PLAZA_DE_ARMAS, PUENTE_GRAU = 4.0, 2.0


@dataclass
class Lectura:                              # la función acepta cualquier objeto con estos atributos
    placa: str
    km: Optional[float]
    vel_kmh: Optional[float]
    recibida: Optional[datetime]


def hace(segundos):
    return AHORA - timedelta(seconds=segundos)


R07 = [Lectura("V1A-123", 1.4, 24.0, hace(5)), Lectura("V1A-456", 3.1, 20.0, hace(8))]


# ---------- Regla de lectura vigente (T2): GPS sin datos, RF-01 y placa válida ----------
@pytest.mark.parametrize("lectura, vigente", [
    (Lectura("V1A-123", 1.4, 24.0, hace(5)), True),
    (Lectura("V1A-123", 1.4, 24.0, hace(30)), True),            # 30 s exactos: todavía vigente (RF-01)
    (Lectura("V1A-123", 1.4, 24.0, hace(31)), False),
    (Lectura("V1A-123", None, 24.0, hace(5)), False),
    (Lectura("V1A-123", 1.4, None, hace(5)), False),
    (Lectura("V1A-123", 1.4, 24.0, None), False),
    (Lectura("=1+1", 1.4, 24.0, hace(5)), False),
])
def test_lectura_vigente(lectura, vigente):
    assert mod.lectura_vigente(lectura, AHORA) is vigente


# ---------- Escenario: próximo bus con hora estimada ----------
def test_proximo_bus_con_hora_estimada():
    r = mod.estimar_hora_llegada(R07, PLAZA_DE_ARMAS, AHORA)
    assert (r.disponible, r.placa, r.minutos, r.hora) == (True, "V1A-456", 3, "07:55")
    assert r.mensaje == "El bus V1A-456 llega a las 07:55 (3 min)"


def test_reutiliza_la_velocidad_minima_de_la_regla_de_llegada():
    parado = [Lectura("V2B-789", 3.5, 0.0, hace(3))]          # 0,5 km a 5 km/h (mínimo de llegada.py) = 6 min
    r = mod.estimar_hora_llegada(parado, PLAZA_DE_ARMAS, AHORA)
    assert (r.minutos, r.hora) == (6, "07:58")


# ---------- Escenario: un bus que ya pasó el paradero no cuenta (issue #2) ----------
def test_bus_que_ya_paso_no_cuenta():
    r = mod.estimar_hora_llegada(R07, PUENTE_GRAU, AHORA)
    assert (r.placa, r.minutos, r.hora) == ("V1A-123", 2, "07:54")


def test_si_todos_pasaron_eta_no_disponible():
    r = mod.estimar_hora_llegada(R07, 0.5, AHORA)
    assert (r.disponible, r.hora, r.minutos, r.placa) == (False, None, None, None)
    assert r.mensaje == "ETA no disponible"


# ---------- Escenario: GPS sin datos (RF-01) ----------
def test_gps_sin_datos_se_ignora_y_se_reporta_sin_senal():
    lecturas = R07 + [Lectura("V2B-789", None, 18.0, hace(2)), Lectura("V2B-654", 3.9, None, hace(2)),
                      Lectura("V1A-321", 3.95, 30.0, None), Lectura("V1B-111", 3.99, 40.0, hace(31))]
    r = mod.estimar_hora_llegada(lecturas, PLAZA_DE_ARMAS, AHORA)
    assert (r.placa, r.minutos) == ("V1A-456", 3)
    assert tuple(r.sin_senal) == ("V1A-321", "V1B-111", "V2B-654", "V2B-789")


def test_lectura_de_30_s_exactos_sigue_vigente():
    r = mod.estimar_hora_llegada([Lectura("V1A-456", 3.1, 20.0, hace(30))], PLAZA_DE_ARMAS, AHORA)
    assert r.disponible and tuple(r.sin_senal) == ()


def test_todos_sin_senal_eta_no_disponible():
    lecturas = [Lectura("V1A-123", 1.4, 24.0, hace(45)), Lectura("V1A-456", None, None, None)]
    r = mod.estimar_hora_llegada(lecturas, PLAZA_DE_ARMAS, AHORA)
    assert (r.disponible, r.mensaje) == (False, "ETA no disponible")
    assert tuple(r.sin_senal) == ("V1A-123", "V1A-456")


# ---------- Escenario: paradero sin buses en servicio (HU-01) ----------
def test_sin_buses_en_servicio():
    r = mod.estimar_hora_llegada([], PLAZA_DE_ARMAS, AHORA)
    assert (r.disponible, r.mensaje) == (False, "No hay buses en servicio hacia este paradero")


# ---------- Escenario: cruce de medianoche ----------
def test_cruce_de_medianoche():
    noche = AHORA.replace(hour=23, minute=58)
    r = mod.estimar_hora_llegada([Lectura("V1A-123", 3.0, 12.0, noche - timedelta(seconds=4))], PLAZA_DE_ARMAS, noche)
    assert (r.minutos, r.hora) == (5, "00:03")


# ---------- Escenario: seguridad, datos del GPS no confiables ----------
@pytest.mark.parametrize("placa", ['=HYPERLINK("http://x.invalid")', "<script>alert(1)</script>", "", "V1A-12345",
                                   "v1a-123; rm -rf /"])
def test_placa_invalida_se_descarta(placa):
    r = mod.estimar_hora_llegada([Lectura(placa, 3.9, 30.0, hace(1))] + R07, PLAZA_DE_ARMAS, AHORA)
    assert r.placa == "V1A-456"
    assert placa not in tuple(r.sin_senal)
    if placa:                       # "" está contenido en cualquier texto: solo se busca si no es vacía
        assert placa not in r.mensaje


@pytest.mark.parametrize("km", [-1.0, math.nan, math.inf])
def test_km_de_paradero_invalido(km):
    with pytest.raises(ValueError, match="paradero"):
        mod.estimar_hora_llegada(R07, km, AHORA)


def test_ahora_sin_zona_horaria():
    with pytest.raises(ValueError, match="zona horaria"):
        mod.estimar_hora_llegada(R07, PLAZA_DE_ARMAS, datetime(2026, 11, 26, 7, 52))


# ---------- Agregadas en la revisión del PR (E4); no se modificó ninguna prueba anterior ----------
def test_km_de_paradero_booleano_no_es_valido():
    with pytest.raises(ValueError, match="paradero"):
        mod.estimar_hora_llegada(R07, True, AHORA)          # bool es subtipo de int en Python


def test_lectura_con_hora_futura_no_es_vigente():
    futura = Lectura("V1A-123", 3.5, 20.0, AHORA + timedelta(minutes=10))
    r = mod.estimar_hora_llegada([futura], PLAZA_DE_ARMAS, AHORA)
    assert (r.disponible, tuple(r.sin_senal)) == (False, ("V1A-123",))
    assert mod.lectura_vigente(Lectura("V1A-123", 3.5, 20.0, AHORA + timedelta(seconds=5)), AHORA)


def test_bus_con_una_lectura_vigente_no_aparece_sin_senal():
    dos = [Lectura("V1A-123", None, 20.0, hace(40)), Lectura("V1A-123", 3.5, 20.0, hace(2))]
    r = mod.estimar_hora_llegada(dos, PLAZA_DE_ARMAS, AHORA)
    assert (r.placa, tuple(r.sin_senal)) == ("V1A-123", ())


def test_la_hora_se_muestra_en_hora_de_lima_aunque_ahora_venga_en_utc():   # revisión humana del PR (E4)
    utc = AHORA.astimezone(timezone.utc)                                     # mismo instante: 12:52 UTC
    lecturas = [Lectura(x.placa, x.km, x.vel_kmh, x.recibida.astimezone(timezone.utc)) for x in R07]
    r = mod.estimar_hora_llegada(lecturas, PLAZA_DE_ARMAS, utc)
    assert (r.hora, r.minutos) == ("07:55", 3)
