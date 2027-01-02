"""Pronóstico de referencia para España en PIRLS 2026 (lectura, 4.º de Primaria), escrito antes de publicarse.

Uso:  python analisis/prediccion_pirls.py     (necesita numpy; lee datos/pirls_tendencias.csv)

No sale de los agentes: es lo que cabe esperar si no ocurre nada fuera de lo normal. Supone que España repite
su nota de 2021 y toma como margen cuánto suele cambiar un país de la Unión Europea entre dos ediciones seguidas.
Datos: IEA, PIRLS 2021, tabla 2.1.1 (países con alumnado evaluado a final de curso).
"""
import csv
from pathlib import Path

import numpy as np

UE = ("Austria", "Belgium (Flemish)", "Belgium (French)", "Bulgaria", "Cyprus", "Czech Republic", "Denmark", "Finland", "France",
      "Germany", "Italy", "Netherlands", "Poland", "Portugal", "Slovak Republic", "Slovenia", "Spain", "Sweden")
DATOS = Path(__file__).parent.parent / "datos" / "pirls_tendencias.csv"


def main():
    nota = {(f["pais"], int(f["anio"])): float(f["media"]) for f in csv.DictReader(open(DATOS, encoding="utf8"))
            if f["pais"] in UE}
    anios = sorted({a for _, a in nota})
    cambios = [(p, a, nota[p, b] - nota[p, a]) for a, b in zip(anios, anios[1:])
               for p in sorted({p for p, _ in nota}) if (p, a) in nota and (p, b) in nota]
    print("España:", {a: nota["Spain", a] for a in anios if ("Spain", a) in nota})
    for nombre, v in [("todos los cambios", [c for *_, c in cambios])] + [
            (f"desde {a}", [c for _, x, c in cambios if x == a]) for a in anios[:-1]]:
        v = np.array(v)
        print(f"{nombre:18s} {len(v):3d} cambios, media {v.mean():+5.1f}, error típico de «sigue igual» {np.sqrt((v**2).mean()):4.1f}, "
              f"percentiles 2,5 y 97,5: {np.percentile(v, 2.5):+.0f} y {np.percentile(v, 97.5):+.0f}")
    v, es = np.array([c for *_, c in cambios]), nota["Spain", 2021]
    m = 1.96 * np.sqrt((v**2).mean())
    dentro = np.mean(np.abs(v) < m)
    print(f"\nPRONÓSTICO PIRLS 2026: {es:.0f} puntos, intervalo del 95 %: {es - m:.0f} a {es + m:.0f} "
          f"(el {100 * dentro:.0f} % de los cambios pasados cabe en ese margen)")


if __name__ == "__main__":
    main()
