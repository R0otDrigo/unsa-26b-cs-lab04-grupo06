# AGENTS.md: RutaSIT Arequipa (reglas para asistentes y agentes de código)

## Contexto
- Sistema Integrado de Transporte de Arequipa: ETA de buses, desvíos y alertas al operador.
- Monolito modular en Python, paquete `src/rutasit` (ADR-001). Capas: servicios y adaptadores → puertos → dominio
  (contratos FF-01 a FF-03 en `.importlinter`, ADR-005 y ADR-008).
- Reglas ya implementadas que se REUTILIZAN, nunca se reescriben:
  - `rutasit.llegada.minutos_hasta_paradero`: minutos sobre la ruta; devuelve `None` si el bus ya pasó (issue #2).
  - `rutasit.dominio.SEGUNDOS_SIN_SENAL`: 30 s sin posición = "sin señal" (RF-01).
  - `rutasit.desvio.hay_desvio`: más de 150 m en dos posiciones seguidas (RF-04, issue #3).
  - Mensajes de HU-01: "ETA no disponible" y "No hay buses en servicio hacia este paradero".
- Cada historia tiene `specs/<hu>/spec.md`, `plan.md` y `tasks.md`: léelos antes de escribir código.

## Forma de trabajo
1. Una tarea de `tasks.md` a la vez. Primero la prueba (debe fallar), luego el código mínimo para que pase.
2. Pruebas nuevas en `tests/`; las de `test/` son de los Labs 05-09 y no se tocan.
3. Funciones puras: la hora actual (`ahora`) entra como parámetro, no se llama a `datetime.now()` dentro.
4. Explica en el resumen qué cambiaste, por qué y cómo lo verificaste. Un commit por tarea.

## Compuertas de calidad (todas deben pasar)
`python calidad/verificar.py <modulo>`: dependencias aprobadas, pruebas, cobertura ≥ 85 %, ruff, bandit,
radon (máximo B), secretos y arquitectura (import-linter). También `python -m pytest -q test tests`.

## Prohibido
- Agregar dependencias que no estén en `calidad/dependencias_aprobadas.txt`.
- Modificar pruebas existentes para que pasen; usar `shell=True`, `eval`, `exec` o `pickle` con datos externos.
- Importar SDK externos (`rutasit.externos`) desde el dominio, estrategias o adaptadores (FF-03).
- Incluir claves, tokens o datos personales reales (placas, nombres) en código, pruebas o prompts. Datos ficticios.
