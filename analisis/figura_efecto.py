"""Figura del apartado 5: efecto de la norma según a quién y en qué contenidos.

Uso:  python prototipo/pasar_o_repetir.py > salida.txt
      python analisis/figura_efecto.py salida.txt      (necesita matplotlib)
"""
import re
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

T_95 = 2.262  # t de Student con 9 grados de libertad: 10 repeticiones
TINTA, GRIS, AZUL = "#191919", "#666666", "#257de0"


def main():
    fila = next(l for l in open(sys.argv[1], encoding="utf8") if l.startswith("Alumnado y profesorado"))
    v = [(float(a), float(b)) for a, b in re.findall(r"([+-]?\d+\.\d+) \((\d+\.\d+)\)", fila)]
    # columnas: todos, % afectado, afectados, hasta 2.º, 3.º y 4.º, el resto
    filas = [("Todo el alumnado", v[0]), ("Quien no cambia de situación", v[5]),
             ("Quien antes repetía y ahora pasa", v[2]), ("   en contenidos hasta 2.º", v[3]), ("   en contenidos de 3.º y 4.º", v[4])]
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
    fig, ax = plt.subplots(figsize=(7.4, 2.9))
    ax.axvline(0, color=GRIS, lw=1, zorder=1)
    for i, (nombre, (m, e)) in enumerate(filas):
        ax.text(-0.98 if nombre[0] != " " else -0.93, -i, nombre.strip(), transform=ax.get_yaxis_transform(), va="center", color=TINTA)
        ax.plot([m - T_95 * e, m + T_95 * e], [-i, -i], color=AZUL, lw=2, zorder=2)
        ax.plot(m, -i, "o", ms=9, color=AZUL, mec="white", mew=1.5, zorder=3)
        ax.text(1.03, -i, f"{m:+.3f}".replace("-", "−").replace(".", ",") if i < 2 else f"{m:+.2f}".replace("-", "−").replace(".", ","),
                transform=ax.get_yaxis_transform(), va="center", color=TINTA)
    ax.set(xlim=(-1, 1), ylim=(-4.5, 0.5), yticks=[-i for i in range(5)], xticks=[-1, -0.5, 0, 0.5, 1])
    ax.set_yticklabels([])
    ax.tick_params(axis="y", length=0)
    ax.tick_params(axis="x", length=0, colors=GRIS, pad=6)
    ax.set_xticklabels(["−1", "−0,5", "0", "+0,5", "+1"])
    ax.set_xlabel("Cambio con la norma nueva, en desviaciones típicas", color=GRIS)
    ax.xaxis.grid(True, color="#e6e6e6", lw=0.8)
    ax.set_axisbelow(True)
    for lado in ax.spines.values():
        lado.set_visible(False)
    fig.subplots_adjust(left=0.47, right=0.89, top=0.98, bottom=0.2)
    fig.savefig(Path(__file__).parent.parent / "docs" / "trabajo" / "figuras" / "efecto.png", dpi=220)


if __name__ == "__main__":
    main()
