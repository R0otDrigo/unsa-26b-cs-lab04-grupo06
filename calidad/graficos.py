"""Figuras del Lab 12 a partir de los JSON de las compuertas y del experimento.
Uso: python calidad/graficos.py    (necesita matplotlib; no es dependencia del proyecto)
Salida: docs/lab12/img/compuertas_versiones.png y, si el CSV tiene minutos, experimento.png."""
import csv
import json
import pathlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

RAIZ = pathlib.Path(__file__).resolve().parents[1]
COMP = RAIZ / "docs/lab12/compuertas"
IMG = RAIZ / "docs/lab12/img"
AZUL, NARANJA, TINTA, GRIS = "#2a78d6", "#eb6834", "#1f2328", "#8c959f"
PASA, FALLA = "#d7ecdc", "#f6d5cc"
VERSIONES = [("hora_llegada_v0", "v0\nprompt vago"), ("hora_llegada_v1", "v1\nsin paquete inventado"),
             ("hora_llegada", "final\nspec + TDD")]


def compuertas():
    datos = [json.loads((COMP / f"calidad_{v}.json").read_text(encoding="utf-8")) for v, _ in VERSIONES]
    nombres = list(datos[0])
    fig, (izq, der) = plt.subplots(1, 2, figsize=(12.5, 4.6), gridspec_kw={"width_ratios": [1.45, 1]})
    for i, g in enumerate(nombres):
        for j, d in enumerate(datos):
            ok = d[g]["ok"]
            izq.add_patch(plt.Rectangle((j, i), 0.96, 0.92, color=PASA if ok else FALLA))
            izq.text(j + 0.48, i + 0.46, "PASA" if ok else "FALLA", ha="center", va="center",
                     fontsize=9.5, weight="bold", color=TINTA)
    izq.set_xlim(0, 3)
    izq.set_ylim(len(nombres), 0)
    izq.set_yticks([i + 0.46 for i in range(len(nombres))], nombres, fontsize=9.5)
    izq.set_xticks([j + 0.48 for j in range(3)], [e for _, e in VERSIONES], fontsize=9)
    izq.tick_params(length=0)
    for s in izq.spines.values():
        s.set_visible(False)
    total = [sum(d[g]["ok"] for g in nombres) for d in datos]
    izq.set_title("Compuertas por versión  (" + " · ".join(f"{t}/{len(nombres)}" for t in total) + ")",
                  fontsize=11.5, color=TINTA, loc="left")
    pruebas = [d["Pruebas"]["valor"] or 0 for d in datos]
    cc = [d["Radon (complejidad)"]["valor"] for d in datos]
    x = range(3)
    b1 = der.bar([i - 0.18 for i in x], pruebas, 0.34, color=AZUL, label="Pruebas de HU-13 que pasan (de 29)")
    b2 = der.bar([i + 0.18 for i in x], cc, 0.34, color=NARANJA, label="Complejidad ciclomática máxima")
    for barras in (b1, b2):
        for b in barras:
            der.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.4, f"{int(b.get_height())}",
                     ha="center", fontsize=9, color=TINTA)
    der.set_xticks(list(x), ["v0", "v1", "final"])
    der.set_ylim(0, 34)
    der.spines[["top", "right"]].set_visible(False)
    der.grid(axis="y", color="#e6e8eb", lw=0.8)
    der.set_axisbelow(True)
    der.legend(frameon=False, fontsize=8.8, loc="upper left")
    der.set_title("Métricas medidas", fontsize=11.5, color=TINTA, loc="left")
    fig.tight_layout()
    fig.savefig(IMG / "compuertas_versiones.png", dpi=180)
    plt.close(fig)


def experimento():
    ruta = RAIZ / "docs/lab12/experimento.csv"
    if not ruta.exists():
        return
    with open(ruta, encoding="utf-8") as f:
        filas = list(csv.DictReader(f))
    filas = [f for f in filas if f["minutos"].strip()]
    if not filas:
        print("experimento.csv sin minutos: se omite experimento.png")
        return
    tareas = sorted({f["tarea"] for f in filas})
    fig, ax = plt.subplots(figsize=(8, 3.8))
    for k, (modo, color) in enumerate((("sin_ia", GRIS), ("con_ia", AZUL))):
        prom = []
        for t in tareas:
            m = [float(f["minutos"]) for f in filas if f["tarea"] == t and f["modo"] == modo]
            prom.append(sum(m) / len(m) if m else 0)
        xs = [i + (k - 0.5) * 0.36 for i in range(len(tareas))]
        barras = ax.bar(xs, prom, 0.34, color=color, label=modo.replace("_", " "))
        for b in barras:
            ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.5, f"{b.get_height():.0f}",
                    ha="center", fontsize=9)
    ax.set_xticks(range(len(tareas)), tareas)
    ax.set_ylabel("minutos (promedio)")
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(IMG / "experimento.png", dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    IMG.mkdir(parents=True, exist_ok=True)
    compuertas()
    experimento()
