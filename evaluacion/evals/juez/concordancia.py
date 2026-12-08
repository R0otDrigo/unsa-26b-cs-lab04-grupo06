"""¿Podemos confiar en el modelo juez? Se compara con dos personas antes de usarlo.
Métricas: acuerdo exacto, acuerdo ±1 y kappa de Cohen con ponderación cuadrática (escala ordinal 1-5).
Uso (desde la raíz): python evaluacion/evals/juez/concordancia.py"""
import json
import pathlib
import sys

DATOS = json.loads((pathlib.Path(__file__).parent / "calificaciones.json").read_text(encoding="utf-8"))["items"]
PARES = [("integrante_a", "integrante_b"), ("juez", "integrante_a"), ("juez", "integrante_b")]


def kappa_cuadratica(a, b, k=5):
    n = len(a)
    obs = [[0] * k for _ in range(k)]
    for x, y in zip(a, b, strict=True):
        obs[x - 1][y - 1] += 1
    pa = [sum(obs[i]) / n for i in range(k)]
    pb = [sum(obs[i][j] for i in range(k)) / n for j in range(k)]

    def w(i, j):
        return (i - j) ** 2 / (k - 1) ** 2
    d_obs = sum(w(i, j) * obs[i][j] / n for i in range(k) for j in range(k))
    d_esp = sum(w(i, j) * pa[i] * pb[j] for i in range(k) for j in range(k))
    return 1 - d_obs / d_esp if d_esp else 1.0


def comparar(datos, x, y):
    a, b = [d[x] for d in datos], [d[y] for d in datos]
    exacto = sum(i == j for i, j in zip(a, b, strict=True)) / len(a)
    uno = sum(abs(i - j) <= 1 for i, j in zip(a, b, strict=True)) / len(a)
    return exacto, uno, kappa_cuadratica(a, b)


if __name__ == "__main__":
    faltan = sorted({k for d in DATOS for k in ("integrante_a", "integrante_b") if d.get(k) is None})
    if faltan:
        sys.exit(f"Faltan calificaciones de {', '.join(faltan)}. Cada persona corre, por separado:\n"
                 "  python evaluacion/evals/juez/calificar.py integrante_a   (y luego integrante_b)")
    print(f"{len(DATOS)} respuestas calificadas\n")
    print(f"{'Par comparado':<28}{'Exacto':>8}{'±1':>8}{'Kappa ponderada':>17}")
    for x, y in PARES:
        e, u, k = comparar(DATOS, x, y)
        print(f"{x + ' vs ' + y:<28}{e:>8.0%}{u:>8.0%}{k:>17.2f}")
    print("\nDesacuerdos a revisar (diferencia de 2 o más puntos entre el juez y alguna persona):")
    hay = False
    for d in DATOS:
        if max(abs(d["juez"] - d["integrante_a"]), abs(d["juez"] - d["integrante_b"])) >= 2:
            hay = True
            print(f"  {d['id']}: juez {d['juez']}, A {d['integrante_a']}, B {d['integrante_b']}. "
                  f"Juez: {d.get('justificacion_juez', '')}")
    if not hay:
        print("  ninguno")
