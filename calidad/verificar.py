"""Compuertas de calidad para código asistido por IA en RutaSIT: la IA propone, las compuertas verifican.
Uso:
  python calidad/verificar.py rutasit.hora_llegada                       # pruebas: tests/test_hu13_hora_llegada.py
  python calidad/verificar.py rutasit.llegada --pruebas tests            # cualquier módulo con su carpeta de pruebas
Código de salida 1 si alguna compuerta falla. El detalle queda en docs/lab12/compuertas/calidad_<modulo>.json."""
import argparse, ast, importlib.util, json, os, pathlib, re, subprocess, sys

RAIZ = pathlib.Path(__file__).resolve().parents[1]
SRC = RAIZ / "src"
SALIDA = RAIZ / "docs" / "lab12" / "compuertas"
APROBADAS = {l.strip() for l in open(RAIZ / "calidad/dependencias_aprobadas.txt", encoding="utf-8")
             if l.strip() and not l.startswith("#")}
PRUEBAS_POR_MODULO = {"rutasit.hora_llegada": "tests/test_hu13_hora_llegada.py",
                      "borrador_ia.hora_llegada_v0": "tests/test_hu13_hora_llegada.py",
                      "borrador_ia.hora_llegada_v1": "tests/test_hu13_hora_llegada.py",
                      "rutasit.exp_intervalo": "docs/lab12/experimento/test_ta_intervalo.py",   # E6, T-A
                      "rutasit.exp_velocidad": "docs/lab12/experimento/test_tb_velocidad.py"}   # E6, T-B
# Compuerta nueva (E5): arquitectura. Mismas reglas que el contrato FF-05 de .importlinter.
PROHIBIDOS_NUCLEO = ("rutasit.servicio", "rutasit.externos", "rutasit.adaptadores")
UMBRAL_COBERTURA = 85
RANGOS = "ABCDEF"


def correr(cmd, **kw):
    entorno = {**os.environ, "PYTHONPATH": os.pathsep.join([str(SRC), str(RAIZ)]), **kw.pop("env", {})}
    return subprocess.run(cmd, cwd=RAIZ, capture_output=True, text=True, env=entorno, **kw)


def g_dependencias(archivo):
    arbol = ast.parse(archivo.read_text(encoding="utf-8"))
    usados = set()
    for n in ast.walk(arbol):
        if isinstance(n, ast.Import):
            usados |= {a.name.split(".")[0] for a in n.names}
        elif isinstance(n, ast.ImportFrom) and n.level == 0 and n.module:
            usados.add(n.module.split(".")[0])
    malos = sorted(u for u in usados if u not in APROBADAS)
    return not malos, f"no aprobadas: {', '.join(malos)}" if malos else f"{len(usados)} importaciones aprobadas"


def g_pruebas(modulo, archivo, pruebas):
    rel = archivo.relative_to(RAIZ)
    cov_json = SALIDA / ".cov.json"
    r = correr([sys.executable, "-m", "pytest", "-q", "--no-header", "-p", "no:cacheprovider", *pruebas.split(),
                f"--cov={rel.parent}", f"--cov-report=json:{cov_json}"], env={"MODULO": modulo} if modulo in PRUEBAS_POR_MODULO else {})
    resumen = (r.stdout.strip().splitlines() or ["?"])[-1]
    pasadas = int(m.group(1)) if (m := re.search(r"(\d+) passed", resumen)) else 0
    fallidas = sum(int(x) for x in re.findall(r"(\d+) (?:failed|error)", resumen))
    cov = 0.0
    try:
        datos = json.loads(cov_json.read_text(encoding="utf-8"))["files"]
        cov = next((v["summary"]["percent_covered"] for k, v in datos.items()
                    if pathlib.Path(k).name == rel.name), 0.0)
        cov_json.unlink()
    except (OSError, KeyError, StopIteration, ValueError):
        pass
    ok_p = fallidas == 0 and pasadas > 0
    return (ok_p, f"{pasadas} pasan, {fallidas} fallan" + ("" if pasadas or fallidas else f" ({resumen[:60]})"),
            pasadas, fallidas), (cov >= UMBRAL_COBERTURA, f"{cov:.0f} % (mínimo {UMBRAL_COBERTURA} %)", cov)


def g_ruff(archivo):
    r = correr(["ruff", "check", "--output-format=json", str(archivo)])
    hallazgos = json.loads(r.stdout or "[]")
    codigos = ", ".join(sorted({h["code"] for h in hallazgos if h.get("code")}))
    return not hallazgos, f"{len(hallazgos)} hallazgo(s)" + (f": {codigos}" if codigos else ""), len(hallazgos)


def g_bandit(archivo):
    r = correr(["bandit", "-q", "-f", "json", str(archivo)])
    res = json.loads(r.stdout or "{}").get("results", [])
    detalle = ", ".join(sorted({f"{x['test_id']} ({x['issue_severity']})" for x in res}))
    return not res, (detalle or "sin hallazgos"), len(res)


def g_radon(archivo):
    r = correr(["radon", "cc", "-j", str(archivo)])
    bloques = next(iter(json.loads(r.stdout or "{}").values()), [])
    if isinstance(bloques, dict):                      # radon devuelve {"error": ...} si no puede leer el archivo
        return False, f"radon no pudo analizar: {bloques.get('error', '?')[:50]}", 0
    peor = max((b["rank"] for b in bloques), default="A", key=RANGOS.index)
    cc = max((b["complexity"] for b in bloques), default=0)
    return RANGOS.index(peor) <= 1, f"máximo {peor} (CC={cc})", cc


def g_arquitectura(modulo, archivo):
    """El código de negocio no importa el servicio, los SDK externos ni los adaptadores (FF-03 y FF-05).
    Revisa las importaciones con AST (sirve también para borradores fuera de rutasit) y, si el módulo
    está en rutasit, corre además import-linter con todos los contratos del proyecto."""
    arbol = ast.parse(archivo.read_text(encoding="utf-8"))
    nombres = set()
    for n in ast.walk(arbol):
        if isinstance(n, ast.Import):
            nombres |= {a.name for a in n.names}
        elif isinstance(n, ast.ImportFrom) and n.level == 0 and n.module:
            nombres.add(n.module)
    malas = sorted(x for x in nombres if x.startswith(PROHIBIDOS_NUCLEO))
    if malas:
        return False, f"importa {', '.join(malas)}", len(malas)
    if modulo.startswith("rutasit."):
        r = correr(["lint-imports"])
        rotos = len(re.findall(r"BROKEN", r.stdout))
        if r.returncode != 0:
            return False, f"import-linter: {rotos} contrato(s) roto(s)", rotos
        return True, "contratos de import-linter cumplidos", 0
    return True, "sin importaciones prohibidas", 0


def g_secretos(archivo):
    t = archivo.read_text(encoding="utf-8")
    hallados = re.findall(r"(sk-[A-Za-z0-9]{16,}|AKIA[0-9A-Z]{16}|(?i:api[_-]?key|password)\s*=\s*['\"][^'\"]+)", t)
    return not hallados, f"{len(hallados)} posible(s) secreto(s)"


def verificar(modulo, pruebas=None):
    sys.path[:0] = [str(SRC), str(RAIZ)]
    spec = importlib.util.find_spec(modulo)
    if spec is None or spec.origin is None:
        sys.exit(f"No existe el módulo {modulo}")
    archivo = pathlib.Path(spec.origin)
    pruebas = pruebas or PRUEBAS_POR_MODULO.get(modulo, "tests")
    SALIDA.mkdir(parents=True, exist_ok=True)
    resultado_pruebas, cobertura = g_pruebas(modulo, archivo, pruebas)
    compuertas = {"Dependencias aprobadas": g_dependencias(archivo), "Pruebas": resultado_pruebas,
                  "Cobertura": cobertura, "Ruff (estilo y errores)": g_ruff(archivo),
                  "Bandit (seguridad)": g_bandit(archivo), "Radon (complejidad)": g_radon(archivo),
                  "Secretos en el código": g_secretos(archivo),
                  "Arquitectura (imports)": g_arquitectura(modulo, archivo)}
    print(f"\nCompuertas de calidad · {modulo}  (pruebas: {pruebas})")
    for nombre, (ok, detalle, *_) in compuertas.items():
        print(f"  [{'PASA' if ok else 'FALLA'}] {nombre:<25} {detalle}")
    aprobadas = sum(ok for ok, *_ in compuertas.values())
    print(f"  Resultado: {aprobadas}/{len(compuertas)} compuertas aprobadas")
    (SALIDA / f"calidad_{modulo.split('.')[-1]}.json").write_text(
        json.dumps({k: {"ok": v[0], "detalle": v[1], "valor": v[2] if len(v) > 2 else None}
                    for k, v in compuertas.items()}, ensure_ascii=False, indent=1), encoding="utf-8")
    return aprobadas == len(compuertas)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("modulo")
    ap.add_argument("--pruebas", help='archivos o carpetas de pruebas separados por espacio, p. ej. "test tests"')
    a = ap.parse_args()
    sys.exit(0 if verificar(a.modulo, a.pruebas) else 1)
