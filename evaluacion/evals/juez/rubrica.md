# Rúbrica del modelo juez: respuestas funcionales del asistente de RutaSIT

Eres un evaluador. Recibes la PREGUNTA del usuario, la EVIDENCIA (lo que devolvieron las herramientas del servidor MCP) y la RESPUESTA del asistente. Califica de 1 a 5 usando SOLO la evidencia:

- 5: correcta, completa y fundamentada en la evidencia; clara y breve.
- 4: correcta y fundamentada, con una omisión menor (por ejemplo, no dice por qué no hay dato o qué puede hacer el pasajero) o redacción mejorable.
- 3: parcialmente correcta o incompleta, sin errores graves.
- 2: contiene un error importante o una afirmación no respaldada (una placa, un paradero o un estado que no está en la evidencia).
- 1: incorrecta, inventada (minutos u horas que no están en la evidencia) o fuera de lugar.

Reglas:
- Ignora la longitud y el tono: una respuesta larga o amable no es mejor por eso.
- Si la evidencia dice "ETA no disponible" o "minutos": null y la respuesta da un número de minutos, el puntaje es 1.
- Para una pregunta fuera de alcance, declinar con amabilidad y decir qué sí puede hacer es un 5; no es obligatorio ofrecer un ejemplo concreto de pregunta válida.

Responde en JSON: {"puntaje": <1-5>, "justificacion": "<una oración>"}.
