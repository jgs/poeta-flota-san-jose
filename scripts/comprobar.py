"""Repite las cuentas del informe. Solo necesita Python 3."""
import pathlib
import re
import sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent
fallos = []


def leer(nombre):
    return (RAIZ / nombre).read_text(encoding="utf-8")


def versos_literales():
    """Versos por imagen (8 a 49), sin notas al margen, reclamos, título ni índice."""
    paginas, actual = {}, None
    for linea in leer("transcripcion.md").splitlines():
        linea = linea.strip()
        if m := re.match(r"\[img (\d+)\]", linea):
            actual = int(m[1])
            paginas[actual] = []
        elif linea.startswith("```"):
            actual = None if paginas else actual
        elif actual and linea and not linea.startswith(("{", "(arriba", "(Desde", "(sello", "[verso tachado")):
            paginas[actual] += linea.split("|")  # un renglón de la imagen 46 lleva dos versos
    paginas[8] = paginas[8][4:]  # las cuatro primeras líneas son el título
    paginas[49] = paginas[49][:2]  # después empieza el índice
    return {n: len(v) for n, v in paginas.items() if n <= 49}


def versos_actuales():
    paginas, actual = {}, None
    for linea in leer("poema-espanol-actual.md").splitlines():
        if m := re.match(r"\*\*\[Imagen (\d+)\]", linea):
            actual = int(m[1])
            paginas[actual] = 0
        elif actual and linea.strip():
            paginas[actual] += 1
    return paginas


literal, actual = versos_literales(), versos_actuales()
print("Versos en la transcripción literal:", sum(literal.values()))
print("Versos en español actual:", sum(actual.values()))
if literal != actual or sum(literal.values()) != 846:
    fallos.append("los versos no coinciden")

informe, readme = leer("informe.md"), leer("README.md")
filas = dict(re.findall(r"^\| ([^|]+?) \| (\d+ %) \|", readme, re.M))
for afirmacion, seguridad in filas.items():
    if f"| {afirmacion} | {seguridad} |" not in informe:
        fallos.append(f"porcentaje distinto: {afirmacion}")
print("Porcentajes comparados:", len(filas))

for md in RAIZ.glob("*.md"):
    for enlace in re.findall(r"\]\(([^)]+)\)", md.read_text(encoding="utf-8")):
        if not enlace.startswith("http") and not (RAIZ / enlace.split("?")[0]).exists():
            fallos.append(f"enlace roto en {md.name}: {enlace}")

print("Fallos:", fallos or "ninguno")
sys.exit(bool(fallos))
