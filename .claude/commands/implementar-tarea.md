---
description: Implementa UNA tarea de specs/<hu>/tasks.md de RutaSIT con TDD y compuertas de calidad
argument-hint: <hu> <tarea>
---
Lee AGENTS.md y los archivos specs/$1/spec.md, plan.md y tasks.md.
Implementa SOLO la tarea $2:
1. Si la tarea es de pruebas, escríbelas en tests/ y verifica que FALLAN. Si es de código, escribe lo mínimo para que pasen.
2. Reutiliza lo que AGENTS.md lista (minutos_hasta_paradero, SEGUNDOS_SIN_SENAL); no reescribas reglas.
3. Ejecuta `python -m pytest -q test tests` y `python calidad/verificar.py <modulo>`.
4. No agregues dependencias fuera de calidad/dependencias_aprobadas.txt; no modifiques pruebas existentes.
5. Termina con: archivos cambiados, por qué, salida de las compuertas y dudas para el humano.
