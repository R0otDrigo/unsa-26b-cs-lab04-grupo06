# Plan técnico · HU-13

- Módulo nuevo `src/rutasit/hora_llegada.py`, función pura
  `estimar_hora_llegada(lecturas, km_paradero, ahora) -> HoraLlegada` (dataclass inmutable).
- Reutilizar `rutasit.llegada.minutos_hasta_paradero`: la regla "si ya pasó, `None`" y la velocidad mínima de
  5 km/h viven en un solo lugar (issue #2). No recalcular minutos.
- Reutilizar `rutasit.dominio.SEGUNDOS_SIN_SENAL` (30 s, RF-01): lectura vigente si tiene km, velocidad y
  hora de recepción, y `ahora - recibida <= 30 s`.
- Validar la placa con `^V[12][AB]-\d{3}$` (mismo formato del servidor MCP del Lab 11); descartar las inválidas.
- Validar entradas: `km_paradero` finito y ≥ 0; `ahora` con zona horaria. Error: `ValueError` con mensaje claro.
- La hora se calcula con `ahora + timedelta(minutes=m)` y se muestra con `%H:%M` (cubre el cruce de medianoche).
- Sin dependencias nuevas (AGENTS.md); solo biblioteca estándar y `rutasit`.
- Arquitectura: no importa `rutasit.servicio`, `rutasit.externos` ni `rutasit.adaptadores` (por ahora lo revisa el equipo; en E5 se agrega el contrato FF-05 de import-linter).
- Complejidad ciclomática máxima B por función (radon).
