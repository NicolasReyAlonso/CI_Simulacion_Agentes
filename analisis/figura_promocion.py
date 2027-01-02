"""Cómo se pasa de curso en 1.º, 2.º y 3.º de ESO: tabla, tendencia y figura del apartado 3 del trabajo.

Uso:  python analisis/figura_promocion.py     (necesita numpy y matplotlib; lee datos/promocion_eso.csv)

Se deja fuera 4.º porque allí no se decide pasar de curso, sino obtener el título.
"""
import csv
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt

RAIZ = Path(__file__).parent.parent
CURSOS = [f"{a}-{(a + 1) % 100:02d}" for a in range(2011, 2025)]
PREVIOS, ANTES, DESPUES = slice(0, 8), slice(5, 8), slice(11, 14)  # 2011-19, 2016-19 y 2022-25
T_95 = 2.447  # t de Student con 6 grados de libertad: 8 cursos menos 2 parámetros
TINTA, GRIS = "#191919", "#666666"


def leer():
    d = {}
    with open(RAIZ / "datos" / "promocion_eso.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["territorio"] == "España" and r["centro"] == "todos" and r["grado"] != "4":
                d.setdefault((r["curso"], r["tipo"]), []).append(float(r["porcentaje"]))
    serie = {t: np.array([np.mean(d[c, t]) for c in CURSOS]) for t in ("total", "todo_aprobado", "con_suspensos")}
    return {"Pasa con todo aprobado": serie["todo_aprobado"], "Pasa con algún suspenso": serie["con_suspensos"],
            "No pasa": 100 - serie["total"]}


def tendencia(y):
    """Recta de 2011-19 prolongada, y lo que tocaría de media en 2022-25 con su intervalo del 95 %."""
    X = np.column_stack([np.ones(len(CURSOS)), np.arange(len(CURSOS))])
    b, *_ = np.linalg.lstsq(X[PREVIOS], y[PREVIOS], rcond=None)
    s = np.sqrt(((y[PREVIOS] - X[PREVIOS] @ b) ** 2).sum() / 6)
    x = X[DESPUES].mean(0)
    margen = T_95 * s * np.sqrt(1 / 3 + x @ np.linalg.inv(X[PREVIOS].T @ X[PREVIOS]) @ x)
    return X @ b, x @ b, margen


def dibujar(datos):
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "svg.fonttype": "none"})
    fig, ax = plt.subplots(figsize=(7.4, 4.0))
    x = np.arange(len(CURSOS))
    ax.axvspan(7.5, 9.5, color="#efefef", lw=0)
    ax.text(8.5, 34.2, "Pandemia", ha="center", va="top", color=GRIS, fontsize=9)
    ax.axvline(9.5, color=GRIS, lw=1)
    ax.text(9.65, 34.2, "Regla de la LOMLOE", va="top", color=GRIS, fontsize=9)
    for nombre, color in (("Pasa con algún suspenso", "#257de0"), ("No pasa", "#f47230")):
        y, recta = datos[nombre], tendencia(datos[nombre])[0]
        ax.plot(x, recta, color=GRIS, lw=1.3, dashes=(5, 3.5), zorder=2)
        ax.plot(x, y, color=color, lw=2, zorder=3, solid_capstyle="round")
        ax.plot(x[-1], y[-1], "o", ms=8, color=color, mec="white", mew=2, zorder=4)
        ax.text(13.3, y[-1], f"{nombre}\n{y[-1]:.1f} %".replace(".", ","), va="center", color=TINTA)
        ax.text(0, y[0] + 1.1, f"{y[0]:.1f} %".replace(".", ","), color=TINTA)
    ax.text(13.3, tendencia(datos["Pasa con algún suspenso"])[0][-1], "Tendencia de\n2011 a 2019", va="center", color=GRIS, fontsize=9)
    ax.set(xlim=(-0.3, 13.2), ylim=(0, 35), yticks=range(0, 36, 10), xticks=x[::2])
    ax.set_xticklabels(CURSOS[::2])
    ax.set_ylabel("% del alumnado de 1.º a 3.º", color=GRIS)
    ax.yaxis.grid(True, color="#e6e6e6", lw=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(length=0, colors=GRIS, pad=7)
    for lado in ax.spines.values():
        lado.set_visible(False)
    fig.subplots_adjust(left=0.08, right=0.745, top=0.97, bottom=0.11)
    fig.savefig(RAIZ / "docs" / "trabajo" / "figuras" / "promocion.png", dpi=220)


def main():
    datos = leer()
    print(f"{'1.º a 3.º de ESO, %':26s}{'2016-19':>9s}{'2022-25':>9s}{'tocaba':>9s}  intervalo del 95 %")
    for nombre, y in datos.items():
        _, tocaba, m = tendencia(y)
        print(f"{nombre:26s}{y[ANTES].mean():9.1f}{y[DESPUES].mean():9.1f}{tocaba:9.1f}  {tocaba - m:.1f} a {tocaba + m:.1f}")
    for nombre, p in (("2016-19", ANTES), ("2022-25", DESPUES)):
        con, no = datos["Pasa con algún suspenso"][p].mean(), datos["No pasa"][p].mean()
        print(f"{nombre}: suspende algo el {con + no:.1f} %, y de ellos pasa el {100 * con / (con + no):.1f} %; "
              f"no pasan {no / 4:.1f} por clase de 25")
    dibujar(datos)


if __name__ == "__main__":
    main()
