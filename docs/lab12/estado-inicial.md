# Estado inicial de las compuertas (E1)

Antes de la historia nueva corrimos `python calidad/verificar.py rutasit.<modulo> --pruebas "test tests"` sobre cada módulo de `src/rutasit` (Labs 05 a 11). La guía pide registrar qué falla hoy, no corregirlo todo ahora.

| Módulo | Compuertas | Qué falla |
|---|---|---|
| `rutasit.adaptadores` | 6/7 | Cobertura 0 % (mínimo 85 %) |
| `rutasit.desvio` | 6/7 | Ruff (estilo y errores) 1 hallazgo(s): B905 |
| `rutasit.dominio` | 7/7 | - |
| `rutasit.estados` | 7/7 | - |
| `rutasit.eta` | 7/7 | - |
| `rutasit.eventos` | 7/7 | - |
| `rutasit.externos` | 7/7 | - |
| `rutasit.generador_criterios` | 7/7 | - |
| `rutasit.gps` | 7/7 | - |
| `rutasit.ia` | 7/7 | - |
| `rutasit.llegada` | 7/7 | - |
| `rutasit.puertos` | 7/7 | - |
| `rutasit.resiliencia` | 7/7 | - |
| `rutasit.servicio` | 6/7 | Ruff (estilo y errores) 2 hallazgo(s): F401 |
| `rutasit.servicios` | 7/7 | - |

Lectura:

- `rutasit.desvio` (issue #3, Lab 10): ruff B905, `zip()` sin `strict=` al recorrer los tramos del trazado. No cambia el resultado porque las dos secuencias son la misma lista desplazada, pero ruff no lo puede saber.
- `rutasit.servicio`: ruff F401, dos importaciones sin usar (`Posicion` de `rutasit.gps` y `Programado` de `rutasit.estados`).
- `rutasit.adaptadores`: 0 % de cobertura. Es el módulo de la arquitectura hexagonal del Lab 08 y no tiene pruebas propias.
- Los otros 12 módulos pasan las 7 compuertas.

Quedan anotados como deuda; la historia HU-13 no los toca. La CI (`.github/workflows/calidad.yml`) aplica las compuertas a los módulos que se cambian en el Lab 12.
