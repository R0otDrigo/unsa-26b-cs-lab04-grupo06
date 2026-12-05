# ADR-012: Política de uso de IA en el desarrollo de RutaSIT

- Estado: Aceptado
- Fecha: 2026-12-06
- Decisores: Estefanero Palma Rodrigo, Sullca Mamani Mauro Snayder y Riveros Vilca Alberth Edwar

## Contexto
Desde el Lab 09 usamos asistentes de IA para escribir prompts, agentes y el servidor MCP. En el Lab 12 los usamos para construir código del núcleo (HU-13, hora estimada de llegada). En esa historia el asistente escribió una prueba imposible, código con complejidad C y tres defectos que encontró su propia revisión del PR; el borrador hecho con un prompt vago importó un paquete que no existe, un SDK prohibido y ejecutó un comando con `shell=True` (`docs/lab12/bitacora-ia.md`). La evidencia externa va en el mismo sentido: METR (2025) midió que desarrolladores con experiencia tardaron un 19 % más con IA, y DORA (2025) que alrededor de un 30 % confía poco en el código generado. Necesitamos reglas comunes antes de seguir.

## Alternativas consideradas
1. No usar IA en el código del núcleo. Rechazada: pierde la ayuda en pruebas, revisión y tareas repetitivas, y la guía del curso pide trabajar con asistentes.
2. Uso libre, cada integrante con su criterio. Rechazada: es lo que produjo el borrador de E5 (1/8 compuertas).
3. Uso con contexto, especificación, TDD y compuertas obligatorias en la CI. Aceptada.

## Decisión
- **Herramientas permitidas:** GitHub Copilot (plan educativo, modo agente y revisión de PR) y Claude Code. Otra herramienta se agrega con un cambio a este ADR. El asistente usado se indica en el README.
- **Contexto obligatorio:** el asistente trabaja con `AGENTS.md` (Claude Code lo lee desde `CLAUDE.md`) y con el comando del equipo `implementar-tarea`.
- **Qué se delega:** borradores de spec, plan y tareas (que el equipo revisa); pruebas a partir de escenarios Gherkin; implementación de una tarea a la vez; refactorizaciones con pruebas en verde; una primera revisión del PR; documentación.
- **Qué no se delega:** decidir qué entra al alcance; aprobar o fusionar un PR; agregar dependencias; cambiar contratos de arquitectura (`.importlinter`) o la lista de dependencias aprobadas; modificar una prueba existente para que el código pase; tocar claves o configuración de despliegue.
- **Compuertas obligatorias** (`calidad/verificar.py`, workflow `calidad.yml`): dependencias aprobadas, pruebas, cobertura ≥ 85 %, ruff (E, F, B, S, C90), Bandit, radon ≤ B, secretos y arquitectura (AST + import-linter, contrato FF-05). Un PR con una compuerta en rojo no se fusiona.
- **Revisión:** todo PR lo revisa otro integrante con `calidad/revision_pr.md`; la revisión de la IA es adicional, no la reemplaza. Lo que el equipo no puede explicar no se fusiona.
- **Cómo se indica la asistencia:** el commit hecho con ayuda de IA termina con la línea `Asistencia-IA: <herramienta> (<modo>)`; el PR lo menciona en su descripción. Las sesiones se registran en `docs/lab12/sesion-ia.md` y los errores en la bitácora.
- **Datos, secretos y licencias:** solo datos ficticios en prompts, pruebas y trazas (placas `V1A-123`, rutas de demostración). Ninguna clave de API ni dato personal en un prompt, en el código o en el historial. No se acepta código sugerido que reproduzca un bloque reconocible de otro proyecto sin revisar su licencia; ante la duda, se reescribe.
- **Responsabilidad:** quien abre el PR responde por el código, lo haya escrito una persona o un asistente; quien lo aprueba comparte esa responsabilidad.

## Consecuencias
- Positivas: las compuertas detectaron en HU-13 lo que la lectura no vio (complejidad, prueba imposible); el contexto de `AGENTS.md` hizo que el asistente reutilizara `minutos_hasta_paradero` en vez de repetir el error del issue #2; los errores quedan registrados y sirven al siguiente laboratorio.
- Negativas / riesgos: cada historia tarda más en arrancar (spec, plan, tareas); las compuertas no ven todo (la importación de un SDK pasaba todas hasta que se agregó FF-05; la cobertura de v1 era 100 % con 25 pruebas fallando); la convención `Asistencia-IA:` depende de la honestidad de cada integrante.
- Evidencia: `docs/lab12/compuertas-ia.md`, `docs/lab12/revision-pr.md`, `docs/lab12/bitacora-ia.md`, `docs/lab12/experimento.md`.
