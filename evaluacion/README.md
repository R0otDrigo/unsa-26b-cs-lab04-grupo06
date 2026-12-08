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
