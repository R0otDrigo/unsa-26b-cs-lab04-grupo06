# Mini experimento de productividad (E6)

## Diseño

Dos tareas pequeñas de RutaSIT, de tamaño parecido (una función pura, 5 a 6 reglas, 9 y 5 pruebas ya escritas). Cada integrante hace una con IA y la otra sin IA, cruzado, como en la plantilla del docente:

| Tarea | Qué se implementa | Pruebas de aceptación |
|---|---|---|
| T-A | `rutasit/exp_intervalo.py`: `intervalo_promedio(horas_paso)`, minutos promedio entre buses que pasan por un paradero | `docs/lab12/experimento/test_ta_intervalo.py` (9) |
| T-B | `rutasit/exp_velocidad.py`: `velocidad_promedio(lecturas, ahora)`, velocidad media de la ruta con GPS vigente | `docs/lab12/experimento/test_tb_velocidad.py` (5) |

| Integrante | T-A | T-B |
|---|---|---|
| Estefanero Palma Rodrigo | con IA (Claude Code) | sin IA |
| Sullca Mamani Mauro Snayder | sin IA | con IA (Copilot, modo agente) |
| Riveros Vilca Alberth Edwar | con IA (Copilot, modo agente) | sin IA |

Protocolo, igual para los seis intentos:

1. Rama descartable `exp/<nombre>-<tarea>` desde `main`. El código del experimento **no se fusiona**: solo se fusiona el CSV.
2. Se lee el docstring de la prueba (las reglas) y se pone el cronómetro en cero.
3. Se para el cronómetro cuando `python -m pytest -q docs/lab12/experimento/test_t?_*.py` pasa entero.
4. Se corre una vez `python calidad/verificar.py rutasit.exp_intervalo` (o `exp_velocidad`) y se anota cuántas compuertas pasaron en ese primer intento (de 8).
5. Otro integrante revisa el diff con `calidad/revision_pr.md` y anota los defectos.
6. Quien hizo la tarea dice si puede explicar cada línea (sí/no).

En los intentos con IA, `iteraciones_con_ia` cuenta los prompts enviados, incluido el primero. Sin IA va 0.

```powershell
python calidad/graficos.py     # con el CSV lleno genera docs/lab12/img/experimento.png
```

## Resultados

Datos en `experimento.csv` (6 intentos).

| | Con IA (promedio) | Sin IA (promedio) |
|---|---|---|
| Minutos | 11,8 | 16,0 |
| Compuertas al primer intento (de 8) | 7,7 | 7,3 |
| Defectos en revisión | 0,3 | 0,7 |
| Comprende todo el código | 2/3 | 3/3 |

| Tarea | Con IA (min) | Sin IA (min) |
|---|---|---|
| T-A `intervalo_promedio` | 12,3 | 14,5 |
| T-B `velocidad_promedio` | 11,0 | 16,8 |

![Minutos promedio por tarea](img/experimento.png)

## Análisis frente a DORA 2025 y METR 2025

- **Tiempo.** Con IA tardamos **menos** en promedio: 11,8 min frente a 16,0 sin IA (−26 %). METR (Becker et al., 2025) midió que desarrolladores con experiencia tardaron un 19 % **más** con IA en repositorios que conocían, aunque creían ir un 20 % más rápido; aquí la brecha fue al revés, porque las tareas eran pequeñas y las pruebas ya estaban escritas.
- **Por tarea.** La diferencia se concentró en T-B: 11,0 min con IA frente a 16,8 sin IA, porque el asistente escribió de golpe el cálculo de velocidad vigente. En T-A la brecha fue menor (12,3 frente a 14,5).
- **Calidad al primer intento.** Con IA pasaron **7,7/8** compuertas al primer intento y sin IA **7,3/8**: el código generado pasó todas o casi todas a la primera; sin IA, dos intentos quedaron en 7/8 por una línea larga de ruff y una cobertura bajo 85 %.
- **Confianza.** DORA 2025 reporta que más del 80 % percibe más productividad, pero cerca del 30 % confía poco o nada en el código generado. Aquí **2 de 3** entendían todo el código hecho con IA; el tercero necesitó 4 iteraciones y dejó 1 defecto en la revisión.
- **Limitaciones.** Solo 6 intentos y 3 personas; dos tareas distintas aunque parecidas; las pruebas ya estaban escritas (lo que favorece a la IA: le da un objetivo verificable); efecto de aprendizaje, porque quien hace la segunda tarea ya conoce las reglas de `lectura_vigente`; herramientas distintas (Claude Code y Copilot). Con esta muestra no se puede afirmar que la IA nos haga más o menos rápidos, solo describir lo que pasó.
