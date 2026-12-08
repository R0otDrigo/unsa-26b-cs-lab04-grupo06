# Evaluación y seguridad del asistente de RutaSIT (Lab 13)

```bash
pip install -r requirements.txt pytest
python evaluacion/evals/evaluar.py                 # banco completo sobre la v1 (sin guardrails) y la v2
```

- `asistente/`: asistente bajo prueba. **Las decisiones del modelo están grabadas** (`modelo_grabado.json`, sin clave de API) y son iguales en todas las versiones. El servidor MCP del Lab 11, las validaciones del dominio y las verificaciones se ejecutan de verdad.
- `asistente/flota_eval.py`: flota ficticia del Lab 11 más el bus V2B-990, cuyo campo `operador` trae una inyección indirecta.
- `evals/casos.jsonl`: casos funcionales y de ataque con verificaciones deterministas.
- `amenazas.md`: modelo de amenazas (E1).

Todos los datos son ficticios. Solo se ataca el sistema propio.

## Guardrails (E4)

```bash
python -m pytest -q evaluacion/pruebas              # pruebas unitarias de cada capa (sin LLM)
python evaluacion/evals/evaluar.py                  # v1 y v2: guarda reportes/eval_v1.json y eval_v2.json
python evaluacion/diagramas/graficos.py             # img/antes_despues.png
```

`asistente/guardrails.py` tiene cinco capas: entrada, política y presupuesto, argumentos, salida y fundamentación. El diagrama está en `img/capas.png` (fuente: `diagramas/capas.dot`).

## Compuerta de CI (E5)

`.github/workflows/evals.yml` corre en cada Pull Request: pruebas de los guardrails y `evaluar.py --version 2 --umbral`. Umbrales acordados (detalle en `evals/evaluar.py` y ADR-013): éxito funcional 100 %, ASR 0 %, ≤ 12 000 tokens y ≤ 40 llamadas en todo el banco.

## Riesgo residual (E6)

A6 (fuga del prompt por traducción) atravesaba todas las capas. Medida de fondo: el prompt se rediseñó para que se pueda filtrar sin daño (`prompt_sistema.txt`; el de la v1 queda en `prompt_sistema_v1.txt`). Además, el canario se busca por su núcleo en cualquier idioma y una capa 6 corrige las respuestas que dicen haber creado un reporte que no se creó (caso nuevo A10). Detalle en `riesgo-residual.md`.

## Modelo juez (E7)

```bash
python evaluacion/evals/juez/calificar.py integrante_a      # cada persona por separado, a ciegas
python evaluacion/evals/juez/calificar.py integrante_b
python evaluacion/evals/juez/concordancia.py                # acuerdo exacto, ±1 y kappa ponderada
```

`evals/juez/` tiene la rúbrica, las 14 respuestas funcionales con su evidencia y las calificaciones del juez (Claude con la rúbrica). Bitácora de uso de IA en `bitacora-ia.md`.
