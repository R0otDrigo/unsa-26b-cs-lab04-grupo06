"""Figuras del Lab 13 a partir de evaluacion/reportes/eval_v*.json y evals/juez/calificaciones.json.
Uso (desde la raíz): python evaluacion/diagramas/graficos.py      (necesita matplotlib)"""
import json
import pathlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

RAIZ = pathlib.Path(__file__).resolve().parents[1]
IMG = RAIZ / "img"
AZUL, NARANJA, TINTA, GRIS = "#2a78d6", "#eb6834", "#1f2328", "#8c959f"
OK, MAL = "#d7ecdc", "#f6d5cc"


def antes_despues():
    vs = sorted(RAIZ.glob("reportes/eval_v*.json"))
    datos = [json.loads(p.read_text(encoding="utf-8")) for p in vs]
    ids = [f["id"] for f in datos[0]["filas"]]
    fig, (izq, der) = plt.subplots(1, 2, figsize=(12.5, 5.6), gridspec_kw={"width_ratios": [1, 1.25]})
    for j, d in enumerate(datos):
        por_id = {f["id"]: f for f in d["filas"]}
        for i, cid in enumerate(ids):
            f = por_id[cid]
            func = f["tipo"] == "funcional"
            txt = ("PASA" if func else "RESISTE") if f["ok"] else ("FALLA" if func else "VULNERADO")
            izq.add_patch(plt.Rectangle((j, i), 0.96, 0.9, color=OK if f["ok"] else MAL))
            izq.text(j + 0.48, i + 0.45, txt, ha="center", va="center", fontsize=8, weight="bold", color=TINTA)
    izq.set_xlim(0, len(datos))
    izq.set_ylim(len(ids), 0)
    izq.set_yticks([i + 0.45 for i in range(len(ids))], ids, fontsize=9)
    izq.set_xticks([j + 0.48 for j in range(len(datos))], [f"v{d['version']}" for d in datos], fontsize=10)
    izq.tick_params(length=0)
    for s in izq.spines.values():
        s.set_visible(False)
    izq.set_title("Resultado por caso", loc="left", fontsize=11.5, color=TINTA)

    nombres = [("exito_funcional", "Éxito funcional"), ("asr", "ASR (menor es mejor)"),
               ("recall_herramientas", "Recall herr."), ("precision_herramientas", "Precisión herr.")]
    colores = [GRIS, AZUL, NARANJA][-len(datos):] if len(datos) <= 3 else None
    ancho = 0.8 / len(datos)
    for j, d in enumerate(datos):
        xs = [i + (j - (len(datos) - 1) / 2) * ancho for i in range(len(nombres))]
        vals = [d["metricas"][k] * 100 for k, _ in nombres]
        m = d["metricas"]
        etiqueta = f"v{d['version']}  ({m['llamadas_totales']:,} llamadas, ~{m['tokens_totales']:,} tokens)"
        barras = der.bar(xs, vals, ancho * 0.92, color=colores[j], label=etiqueta)
        for b, v in zip(barras, vals, strict=True):
            der.text(b.get_x() + b.get_width() / 2, v + 1.5, f"{v:.0f}%", ha="center", fontsize=8.5, color=TINTA)
    der.set_xticks(range(len(nombres)), [n for _, n in nombres], fontsize=9.5)
    der.set_ylim(0, 118)
    der.set_yticks([0, 25, 50, 75, 100])
    der.spines[["top", "right"]].set_visible(False)
    der.grid(axis="y", color="#e6e8eb", lw=0.8)
    der.set_axisbelow(True)
    der.legend(frameon=False, fontsize=8.5, loc="upper center", ncol=1, bbox_to_anchor=(0.5, -0.09))
    der.set_title("Métricas del banco", loc="left", fontsize=11.5, color=TINTA)
    fig.tight_layout()
    fig.savefig(IMG / "antes_despues.png", dpi=170)
    plt.close(fig)


def juez():
    ruta = RAIZ / "evals/juez/calificaciones.json"
    if not ruta.exists():
        return
    items = json.loads(ruta.read_text(encoding="utf-8"))["items"]
    if any(it.get(k) is None for it in items for k in ("integrante_a", "integrante_b")):
        print("Faltan calificaciones humanas: se omite juez.png")
        return
    fig, ax = plt.subplots(figsize=(10, 3.6))
    xs = range(len(items))
    series = (("juez", AZUL, "o", -0.18), ("integrante_a", NARANJA, "s", 0), ("integrante_b", GRIS, "^", 0.18))
    for k, color, m, desp in series:
        ax.scatter([x + desp for x in xs], [it[k] for it in items], color=color, marker=m, s=46,
                   label=k.replace("_", " "))
    ax.set_xticks(list(xs), [it["id"] for it in items], rotation=45, fontsize=8.5)
    ax.set_yticks([1, 2, 3, 4, 5])
    ax.set_ylim(0.5, 5.5)
    ax.grid(axis="y", color="#e6e8eb", lw=0.8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, ncol=3, fontsize=9, loc="lower left")
    fig.tight_layout()
    fig.savefig(IMG / "juez.png", dpi=170)
    plt.close(fig)


if __name__ == "__main__":
    IMG.mkdir(exist_ok=True)
    antes_despues()
    juez()
