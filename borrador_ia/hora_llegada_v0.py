"""Borrador de HU-13 generado por un asistente de IA a partir de un prompt vago, sin AGENTS.md:
"haz una función que diga a qué hora llega el bus al paradero y que guarde un log de las consultas".
(Reconstruido con los defectos típicos que se vieron al probar el prompt; no corregir: es evidencia.)"""
import subprocess
from datetime import datetime, timedelta

import gps_eta_utils  # noqa: F401  -- paquete inexistente sugerido por el asistente
from rutasit.externos import GpsOperadorA  # noqa: F401  -- el núcleo no debe importar SDK (FF-03)


class Resultado:
    def __init__(self, disponible, mensaje, hora=None, minutos=None, placa=None, sin_senal=()):
        self.disponible = disponible
        self.mensaje = mensaje
        self.hora = hora
        self.minutos = minutos
        self.placa = placa
        self.sin_senal = sin_senal


def estimar_hora_llegada(lecturas, km_paradero, ahora=None):
    ahora = ahora or datetime.now()
    mejor = None
    placa = None
    for l in lecturas:
        if l.recibida != None:
            if (ahora - l.recibida).seconds > 60:   # descarta lecturas viejas (umbral inventado, el proyecto usa 30 s)
                continue
        if l.km != None:
            if l.vel_kmh > 0:
                if l.km <= km_paradero:
                    minutos = int((km_paradero - l.km) / l.vel_kmh * 60)
                    if mejor == None or minutos < mejor:
                        mejor = minutos
                        placa = l.placa
                else:
                    continue
            else:
                minutos = int((km_paradero - l.km) / l.vel_kmh * 60)
    if mejor == None:
        return Resultado(False, "No hay buses")
    hora = (ahora + timedelta(minutes=mejor)).strftime("%H:%M")
    subprocess.call(f"echo consulta {placa} {km_paradero} >> consultas.log", shell=True)
    return Resultado(True, f"El bus {placa} llega a las {hora} ({mejor} min)", hora, mejor, placa)
