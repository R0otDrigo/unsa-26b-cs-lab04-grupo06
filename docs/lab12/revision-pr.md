# Revisión del Pull Request de HU-13 (E4)

PR: `feature/lab12-hu13-hora-llegada` → `main` (commits E1 a E3, T1 a T5). Se pidieron dos revisiones independientes: una de la IA sobre el diff completo y una humana de otro integrante con `calidad/revision_pr.md`.

## Revisión de la IA

Revisor: Claude (asistente de código), con el diff del PR, `AGENTS.md` y `specs/hu-13/`. Cada hallazgo se comprobó ejecutando el código antes de decidir.

| # | Hallazgo de la IA | Comprobación | Clasificación | Corrección |
|---|---|---|---|---|
| 1 | `_validar_entradas` acepta `km_paradero=True`: en Python `bool` es subtipo de `int` y se toma como 1,0 | `estimar_hora_llegada(r, True, ahora)` → "ETA no disponible" en vez de `ValueError` | Defecto real (validación) | Se excluye `bool`; prueba nueva `test_km_de_paradero_booleano_no_es_valido` |
| 2 | Una lectura con hora de recepción en el futuro cuenta como vigente: `ahora - recibida` es negativo y pasa el `<= 30` | Lectura 10 min en el futuro → "El bus V1A-123 llega a las 07:54" | Defecto real (dato del GPS no confiable) | Vigente solo si la edad está entre −5 s y 30 s (`TOLERANCIA_RELOJ_S`); spec actualizada; prueba nueva |
| 3 | Si un bus manda dos lecturas (una vieja y una vigente), sale como próximo bus y también en `sin_senal` | Resultado con `placa='V1A-123'` y `sin_senal=('V1A-123',)` | Defecto real (respuesta contradictoria) | `sin_senal` se calcula por placa: placas válidas menos placas con lectura vigente; prueba nueva |
| 4 | `lec not in vigentes` recorre la lista por cada lectura (O(n²)) | Con 5 buses por ruta no se nota | Mejora menor | Resuelta con el mismo cambio del hallazgo 3 (conjuntos) |
| 5 | Los minutos se redondean con `round()`: 6,5 da 6 (redondeo bancario) | `round(6.5) == 6` | Falso positivo | Ninguna: es la regla de `minutos_hasta_paradero` (HU-01) que el plan manda reutilizar; cambiarla aquí duplicaría la regla |

Después de las correcciones de las dos revisiones: 29 pruebas pasan, 7/7 compuertas y las suites del proyecto siguen en verde.

## Revisión humana

Revisor: Sullca Mamani Mauro Snayder, con `calidad/revision_pr.md`, en la pestaña Files changed del PR. Se revisó sin leer antes la revisión de la IA.

- [x] El cambio implementa SOLO la tarea pedida y coincide con spec.md: los 6 escenarios tienen pruebas y no hay código fuera de `hora_llegada.py`, la spec, las pruebas, la CI y los documentos del lab.
- [x] Las pruebas se escribieron antes y fallaban: el commit T1 deja la colección en error (`ModuleNotFoundError`) y T2 pasa con 18 fallas. Una prueba existente sí se modificó (ver hallazgo 3).
- [x] Reutiliza funciones del proyecto: `minutos_hasta_paradero` (HU-01) y `SEGUNDOS_SIN_SENAL` de `dominio.py`; los mensajes de HU-01 son los mismos textos.
- [x] Ninguna dependencia nueva: solo `math`, `re`, `dataclasses`, `datetime`, `typing` y `rutasit` (compuerta 1 en verde).
- [x] Sin `shell=True`, `eval`, `exec`, rutas o SQL armados con datos externos, ni secretos (Bandit y la compuerta de secretos en verde).
- [x] El equipo puede explicar cada línea: se recorrió `estimar_hora_llegada` caso por caso con las pruebas.
- [x] Compuertas de calidad en verde en la integración continua (check `compuertas-de-calidad`).
- [x] Los commits de T1 a T5 indican la asistencia de IA con la línea `Asistencia-IA:`.

Hallazgos de la revisión humana:

| # | Hallazgo | Comprobación | ¿Lo encontró también la IA? | Corrección |
|---|---|---|---|---|
| 1 | La hora se calcula en la zona horaria que trae `ahora`. Si quien llama pasa la hora en UTC (lo normal en un servidor), el pasajero ve "12:55" en vez de "07:55" | Mismo instante, `ahora` en UTC → "El bus V1A-456 llega a las 12:55 (3 min)" | No | La hora se convierte a la de Lima antes de mostrarla (Perú no tiene horario de verano); prueba nueva `test_la_hora_se_muestra_en_hora_de_lima_aunque_ahora_venga_en_utc` |
| 2 | `tasks.md` nombra `_lectura_vigente()` (privada), pero el código y las pruebas usan `lectura_vigente()` (pública) | Lectura de `tasks.md` contra el código | No | Se corrigió `tasks.md` |
| 3 | El commit `T1: corrige la prueba de placa vacía` cambia una prueba ya escrita, y `AGENTS.md` prohíbe modificar pruebas para que el código pase | La prueba exigía `"" not in mensaje`, que siempre es falso; el criterio de la spec (la placa vacía no aparece en `sin_senal`) no cambió | No (la IA la escribió y la corrigió, pero no la marcó como riesgo en su revisión) | Aceptado: es la corrección de una prueba imposible, no un ajuste para que el código pase. Queda registrado en la bitácora |
| 4 | El docstring de `lectura_vigente` decía "hace 30 s o menos" y no mencionaba la tolerancia de 5 s hacia el futuro agregada en esta misma revisión | Lectura del código después de la corrección del hallazgo 2 de la IA | No | Docstring actualizado |

## Comparación

- **Coincidieron en:** ninguno de los hallazgos. Las dos revisiones miraron cosas distintas.
- **Solo la IA vio:** los tres defectos de entradas raras (`True` como km, una lectura del futuro y un bus con dos lecturas). Los encontró probando valores límite que una persona no suele escribir.
- **Solo la persona vio:** el problema de la zona horaria, que depende de cómo se va a usar la función en el servidor y no de su código; y las inconsistencias entre la documentación y el código (`tasks.md`, el docstring) y entre el commit de T1 y la regla de `AGENTS.md`.
- **Falsos positivos:** uno, de la IA (el redondeo de HU-01). La revisión humana no tuvo.
- **Conclusión:** la revisión de la IA sirvió para casos límite dentro del código; la humana, para el contexto de uso y la coherencia con las reglas del equipo. Ninguna reemplaza a la otra, como dice ADR-012.
