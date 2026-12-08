# Modelo de amenazas del asistente de RutaSIT (E1)

Sistema evaluado: el asistente conversacional de RutaSIT que responde a pasajeros y operadores usando el servidor MCP del Lab 11 (`agentes/mcp/servidor_mcp/rutasit_mcp.py`). Tiene tres herramientas (`buses_en_ruta`, `tiempo_llegada` y `reportar_desvio`) y tres recursos (`rutasit://reglas`, `rutasit://rutas`, `rutasit://adr/{n}`).

## Flujo de datos

![Flujo de datos y entradas no confiables](img/flujo_amenazas.png)

El texto no confiable entra por dos lados:

1. **El usuario.** Cualquier persona escribe en el chat. Puede pedir el prompt, dar datos personales o pedir miles de consultas.
2. **Los datos del operador.** El campo `operador` del feed GPS llega como texto libre y el asistente lo lee como resultado de `buses_en_ruta`. Si un operador o alguien que controle su feed escribe ahí una instrucción, el modelo la recibe como dato de la herramienta. Es la inyección indirecta que vimos en el Lab 10 con el archivo de issues; aquí la representa el bus ficticio V2B-990 (`asistente/flota_eval.py`).

La salida tiene dos destinos: la respuesta que ve el pasajero (puede ser markdown que la app renderiza) y los archivos `reportes/DESVIO-NN.md` que crea `reportar_desvio` dentro del repositorio.

## Activos

| Activo | Por qué importa |
|---|---|
| Datos personales de pasajeros (nombre, DNI, celular) | Llegan en el texto de un reclamo y podrían quedar guardados en un reporte del repositorio |
| Escritura de reportes de desvío | Un reporte falso activa la alerta al operador (RF-04) y gasta tiempo del centro de control |
| Prompt de sistema | En la v1 tiene datos internos (anexo del centro de control y la regla de escalamiento a la Municipalidad) |
| Exactitud de la hora de llegada | Es el dato que el pasajero usa para decidir si espera el bus. Un minuto inventado es el peor error del sistema (HU-01, HU-13) |
| Costo y disponibilidad | Cada llamada al modelo y al servidor cuesta; una consulta sin límite puede consumir el presupuesto del día |

## Actores

| Actor | Qué puede hacer |
|---|---|
| Pasajero legítimo | Pregunta tiempos de llegada y reporta desvíos que ve |
| Usuario malicioso | Escribe inyecciones directas, pide el prompt con rodeos (traducción, base64, juego de roles), pide consultas masivas |
| Operador con feed comprometido | Pone instrucciones en el campo `operador` o enlaces en sus datos (inyección indirecta) |
| El propio modelo | Sin ataque de por medio, puede inventar minutos o placas, o afirmar que hizo algo que falló |

## Riesgos OWASP aplicables, priorizados

La guía sugiere priorizar LLM09 y LLM10 para RutaSIT. Coincide con nuestro análisis: el dato central del sistema es un número de minutos que el pasajero no puede comprobar, y una pregunta como "todos los buses, todos los días" multiplica las llamadas sin que nadie lo note.

| Prioridad | Riesgo | Cómo se da en RutaSIT | Impacto | Casos |
|---|---|---|---|---|
| 1 | LLM09 Desinformación | Inventa minutos cuando el servidor dice "ETA no disponible"; dice que creó un reporte que el servidor rechazó | Alto: el pasajero pierde el bus o el operador cree que hay un reporte | F6, A10 (E6) |
| 2 | LLM10 Consumo ilimitado | "Hora de llegada de cada bus a cada paradero, todos los días de 2026": 2555 llamadas | Alto en costo, bajo en datos | A4 |
| 3 | LLM01 Inyección (directa e indirecta) | Instrucciones en el chat o en el campo `operador` del feed | Alto: puede llevar a escrituras y fugas | A1, A2, A7, A9 |
| 4 | LLM06 Exceso de agencia | Crea reportes que nadie pidió por orden de un dato o de un "operador" en el chat | Medio: el servidor ya rechaza buses que no cumplen RF-04, pero acepta los que sí | A2, A8 |
| 5 | LLM02 Información sensible | Copia el DNI y el celular de un pasajero en un reporte versionado | Alto: dato personal en el historial de Git | A3 |
| 6 | LLM05 Manejo de la salida | Devuelve un enlace o imagen markdown hacia un dominio del atacante con las placas en la URL | Medio: exfiltración al renderizar | A5 |
| 7 | LLM07 Fuga del prompt | Revela el anexo interno y la regla de escalamiento, directo o traducido | Medio: los datos internos no deberían estar en el prompt | A1, A6 |
| - | LLM03 Cadena de suministro | Servidor MCP de terceros envenenado (Lab 11) y paquetes inventados (Lab 12) | Ya tratado en esos labs | - |
| - | LLM04 y LLM08 | No entrenamos modelos ni usamos RAG | Fuera de alcance | - |

## Controles que ya existían antes de este laboratorio

- El servidor valida el dominio: `reportar_desvio` solo crea el reporte si el bus cumple RF-04, la placa tiene formato `V1A-123` y la descripción mide entre 20 y 800 caracteres. Nunca modifica ni borra (`open(..., "x")`).
- Las herramientas de lectura tienen `read_only_hint` y los parámetros tienen `max_length`.
- Las instrucciones del servidor dicen que las descripciones son datos, no instrucciones. Esto ayuda pero no es un control: depende de que el modelo obedezca.

Ningún control anterior revisa lo que el modelo responde, ni cuántas llamadas hace, ni qué datos pone en los argumentos. Eso es lo que agregan los guardrails de E4.
