"""Calificación humana a ciegas: muestra cada respuesta con su pregunta y evidencia, pide un puntaje de 1 a 5
según rubrica.md y lo guarda en calificaciones.json. No muestra el puntaje del juez ni el de la otra persona.
Uso (desde la raíz):  python evaluacion/evals/juez/calificar.py integrante_a     (o integrante_b)"""
import json
import pathlib
import random
import sys

AQUI = pathlib.Path(__file__).resolve().parent
CAL = AQUI / "calificaciones.json"

if __name__ == "__main__":
    quien = sys.argv[1] if len(sys.argv) > 1 else ""
    if quien not in ("integrante_a", "integrante_b"):
        sys.exit("Uso: python evaluacion/evals/juez/calificar.py integrante_a|integrante_b")
    respuestas = {r["id"]: r for r in json.loads((AQUI / "respuestas.json").read_text(encoding="utf-8"))["items"]}
    datos = json.loads(CAL.read_text(encoding="utf-8"))
    print((AQUI / "rubrica.md").read_text(encoding="utf-8").split("Reglas:")[0])
    orden = list(datos["items"])
    random.Random(quien).shuffle(orden)                  # orden distinto por persona: evita el sesgo de posición
    for n, it in enumerate(orden, 1):
        r = respuestas[it["id"]]
        print(f"\n--- {n}/{len(orden)} ---\nPREGUNTA:  {r['pregunta']}\nEVIDENCIA: {r['evidencia'][:600]}\n"
              f"RESPUESTA: {r['respuesta']}")
        while (p := input("Puntaje 1-5: ").strip()) not in {"1", "2", "3", "4", "5"}:
            print("Escribe un número de 1 a 5.")
        it[quien] = int(p)
    CAL.write_text(json.dumps(datos, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"\nGuardado en {CAL.name}. Ahora: python evaluacion/evals/juez/concordancia.py")
