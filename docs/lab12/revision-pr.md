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

Después de las correcciones: 28 pruebas pasan, 7/7 compuertas y las suites del proyecto siguen en verde.

## Revisión humana

Revisor: Sullca Mamani Mauro Snayder, con `calidad/revision_pr.md`. **Completar al revisar el PR en GitHub** (marcar cada punto y anotar lo que se encontró):

- [ ] El cambio implementa SOLO la tarea pedida y coincide con spec.md (criterios de aceptación).
- [ ] Las pruebas se escribieron antes y fallaban; ninguna prueba existente fue modificada.
- [ ] Reutiliza funciones del proyecto en lugar de duplicar reglas de negocio.
- [ ] Ninguna dependencia nueva fuera de la lista aprobada (¿existe realmente el paquete?).
- [ ] Sin `shell=True`, `eval`, `exec`, rutas o SQL armados con datos externos, ni secretos.
- [ ] El equipo entiende y puede explicar cada línea (si no, no se fusiona).
- [ ] Compuertas de calidad en verde en la integración continua.
- [ ] El commit indica la asistencia de IA (por ejemplo, Co-authored-by o nota en el PR).

Hallazgos de la revisión humana:

| # | Hallazgo | ¿Lo encontró también la IA? |
|---|---|---|
| 1 |  |  |
| 2 |  |  |

Un punto para revisar con cuidado: el commit `T1: corrige la prueba de placa vacía` cambia una prueba ya escrita. La regla de `AGENTS.md` prohíbe modificar pruebas *para que el código pase*. Aquí la prueba exigía algo imposible (`"" not in texto` siempre es falso) y el criterio de la spec no cambió; el revisor debe confirmar que está de acuerdo con esa lectura.

## Comparación

_(Completar con la revisión humana: ¿coincidieron?, ¿qué vio solo la persona y qué vio solo la IA?, ¿hubo falsos positivos además del hallazgo 5?)_
