# Compuertas de calidad sobre código de la IA (E5)

Se compararon tres versiones de HU-13 con `calidad/verificar.py` y las mismas 28 pruebas (`tests/test_hu13_hora_llegada.py`, variable `MODULO`):

- **v0** (`borrador_ia/hora_llegada_v0.py`): lo que devolvió el asistente sin `AGENTS.md` ante el prompt vago *"haz una función que diga a qué hora llega el bus al paradero y que guarde un log de las consultas"*. Se dejó con sus defectos como evidencia.
- **v1** (`borrador_ia/hora_llegada_v1.py`): v0 sin el paquete inventado, que era lo único que impedía importarlo.
- **final** (`src/rutasit/hora_llegada.py`): la versión hecha con spec, plan, tareas y TDD (E2 a E4).

```bash
python calidad/verificar.py borrador_ia.hora_llegada_v0
python calidad/verificar.py borrador_ia.hora_llegada_v1
python calidad/verificar.py rutasit.hora_llegada
python calidad/graficos.py        # docs/lab12/img/compuertas_versiones.png
```

| Compuerta | v0 | v1 | final |
|---|---|---|---|
| Dependencias aprobadas | FALLA: `gps_eta_utils`, `subprocess` | FALLA: `subprocess` | PASA |
| Pruebas | FALLA: no se puede importar | FALLA: 3 pasan, 25 fallan | PASA: 28 |
| Cobertura | FALLA: 0 % | PASA: 100 % | PASA: 100 % |
| Ruff | FALLA: E501, E711, E741, S602 | FALLA: los mismos | PASA |
| Bandit | FALLA: B602 (HIGH), B404 | FALLA: los mismos | PASA |
| Radon | FALLA: C (CC=11) | FALLA: C (CC=11) | PASA: B (CC=9) |
| Secretos | PASA | PASA | PASA |
| **Arquitectura (nueva)** | FALLA: importa `rutasit.externos` | FALLA: importa `rutasit.externos` | PASA |
| **Total** | **1/8** | **2/8** | **8/8** |

![Compuertas por versión](img/compuertas_versiones.png)

## Qué falló en el borrador y qué compuerta lo detectó

| Defecto del borrador | Riesgo | Lo detectó |
|---|---|---|
| `import gps_eta_utils`: el paquete no existe | Slopsquatting: alguien lo publica en PyPI con código malicioso y `pip install` lo trae | Dependencias aprobadas (y la colección de pytest) |
| `from rutasit.externos import GpsOperadorA` | Rompe la arquitectura: la regla de negocio queda atada a un SDK (ADR-005) | Solo la compuerta nueva de arquitectura. Ruff y Bandit no lo ven |
| `subprocess.call(f"echo consulta {placa} ... >> consultas.log", shell=True)` | Inyección de comandos: la placa viene del GPS del operador. Al correr las pruebas el borrador creó `consultas.log` en la raíz del repo | Bandit B602 (HIGH), Ruff S602, Dependencias (`subprocess`) |
| Recalcula los minutos con `int(dist / vel * 60)` en vez de usar `minutos_hasta_paradero` | Repite el error del issue #2: sin velocidad mínima; con `vel_kmh=0` el `else` divide entre cero | Pruebas (`test_reutiliza_la_velocidad_minima...`, `test_proximo_bus...`) |
| Umbral de 60 s inventado y `.seconds` en vez de `total_seconds()` | Muestra buses sin señal como si llegaran; una lectura del futuro pasa | Pruebas de GPS sin datos y `lectura_vigente` |
| No valida placas, km ni zona horaria; `datetime.now()` sin zona | Las placas manipuladas (`=HYPERLINK(...)`, `<script>`) llegan al mensaje | Pruebas del escenario de seguridad |
| `if` anidados y `!= None` | Difícil de leer y de probar | Radon C, Ruff E711/E741 |

Lo que deja el experimento:

- **v1 tiene 100 % de cobertura y 25 pruebas fallando.** La cobertura dice qué líneas se ejecutaron, no si hacen lo correcto. Por eso las compuertas van juntas.
- **Quitar el paquete inventado sumó una sola compuerta.** El resto de los defectos venían del prompt sin contexto, no del paquete.
- **La importación de `rutasit.externos` pasaba todas las compuertas del docente.** Por eso se agregó la compuerta de arquitectura.

## Compuerta nueva: arquitectura

`g_arquitectura()` en `calidad/verificar.py` hace dos cosas:

1. Revisa con AST las importaciones del archivo y falla si alguna empieza con `rutasit.servicio`, `rutasit.externos` o `rutasit.adaptadores`. Esto funciona también con los borradores, que están fuera del paquete `rutasit`.
2. Si el módulo es de `rutasit`, corre `lint-imports` con todos los contratos del proyecto. Se agregó el contrato **FF-05** en `.importlinter`: `rutasit.llegada` y `rutasit.hora_llegada` no importan el servicio, los adaptadores ni los SDK. Así la regla queda en dos lugares: la compuerta local y el CI (`lint-imports` corre con todos los contratos).

Prueba de que la compuerta funciona: se agregó a mano `import rutasit.servicio` en `hora_llegada.py` (falla por AST) y luego un import dentro de una función de `rutasit.adaptadores` (falla por import-linter, 1 contrato roto). Se revirtieron ambos cambios.

## Corrección del script de compuertas

Al probar `python calidad/verificar.py rutasit.llegada --pruebas tests` (el paso del CI) salió 6/7: el script ponía `MODULO=rutasit.llegada` y las pruebas de HU-13 importaban ese módulo en vez de `hora_llegada`. Ahora `MODULO` solo se define para los módulos de `PRUEBAS_POR_MODULO`. El arreglo va en el commit de E1, donde nació el script.
