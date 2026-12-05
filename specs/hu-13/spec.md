# HU-13 · Hora estimada de llegada al paradero

**Como** pasajero de RutaSIT, **quiero** ver a qué hora (HH:MM) llega el próximo bus a mi paradero,
**para** organizar mi salida sin hacer la suma de minutos yo mismo.

Amplía HU-01 (minutos estimados). Reglas que se mantienen: el tiempo se mide sobre la ruta (issue #2), una
posición con más de 30 s de antigüedad es "sin señal" (RF-01) y los mensajes de HU-01.

## Datos de entrada
- `lecturas`: última lectura de cada bus de la ruta: placa, km recorridos, velocidad (km/h) y hora de recepción.
  Cualquiera de los tres últimos puede faltar (GPS sin datos).
- `km_paradero`: kilómetro del paradero sobre la ruta.
- `ahora`: fecha y hora actual **con zona horaria** (America/Lima, UTC-5). La función no lee el reloj.

## Criterios de aceptación (Gherkin)

```gherkin
Escenario: Próximo bus con hora estimada
  Dado los buses V1A-123 (km 1,4; 24 km/h) y V1A-456 (km 3,1; 20 km/h) con lecturas recientes
  Y el paradero Plaza de Armas en el km 4,0
  Cuando consulto a las 07:52
  Entonces veo que V1A-456 llega a las 07:55 (3 min)

Escenario: Un bus que ya pasó el paradero no cuenta (issue #2)
  Dado el paradero Puente Grau en el km 2,0
  Cuando consulto a las 07:52
  Entonces V1A-456 (km 3,1) se ignora y veo que V1A-123 llega a las 07:54
  Y si todos los buses ya pasaron, veo "ETA no disponible" sin hora

Escenario: GPS sin datos (RF-01)
  Dado un bus sin km, sin velocidad, sin hora de recepción, con una lectura de hace más de 30 s
    o con una hora de recepción más de 5 s en el futuro (agregado en la revisión del PR)
  Cuando consulto
  Entonces ese bus se ignora sin error y su placa aparece en la lista "sin señal"
  Y si el mismo bus tiene además una lectura vigente, no aparece en "sin señal"
  Y si ningún bus tiene lectura vigente, veo "ETA no disponible"

Escenario: Paradero sin buses en servicio (HU-01)
  Dado que la ruta no tiene lecturas
  Cuando consulto
  Entonces veo "No hay buses en servicio hacia este paradero"

Escenario: Cruce de medianoche
  Dado un bus que llega en 5 min
  Cuando consulto a las 23:58
  Entonces la hora estimada es 00:03

Escenario: Seguridad: datos del GPS no confiables
  Dado una lectura cuya placa no cumple el formato V1A-123 (por ejemplo "=HYPERLINK(...)" o "<script>")
  Cuando consulto
  Entonces esa lectura se descarta y la placa no aparece en la respuesta
  Y si el km del paradero es negativo, NaN o infinito, o "ahora" no tiene zona horaria, se lanza ValueError
```

## Fuera de alcance
- Mostrar la hora en la app o en el MCP (`tiempo_llegada`): será otra historia.
- Buses desviados (RF-04): ya los filtra quien arma las lecturas.
- Varios paraderos o rutas en una misma consulta; notificaciones al pasajero.
- Escribir archivos, registrar consultas o llamar al GPS: la función es pura.
