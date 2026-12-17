"""
Figura 4 do TCC (espectro de emissão do centro N3), feita com os dados da Fig. 3 de
Y. Luo e C. M. Breeding, "Fluorescence produced by optical defects in diamond:
measurement, characterization, and challenges", Gems & Gemology 49(2), 82-97 (2013):
painel inferior esquerdo ("FL", excitação em 365 nm), p. 85.

A curva do artigo é vetorial no PDF: o script lê o contorno azul diretamente,
calibra os eixos pelas marcas de escala e grava (1) um CSV com os dados e
(2) a figura, com rótulos em português. A figura é sempre desenhada a partir do CSV,
de modo que o resultado é o mesmo com ou sem a extração.

O PDF do artigo não está neste repositório. A página e as marcas de escala usadas
abaixo valem para o PDF da revista (a p. 85 é a 4a página do arquivo).

Uso:
    python espectro_n3_luo2013.py caminho/do/artigo.pdf   # extrai (refaz o CSV) e desenha
    python espectro_n3_luo2013.py                         # só desenha, a partir do CSV

Saídas: luo2013_fig3_espectro_365nm.csv (na pasta deste script) e
        ../figuras/fig04_espectro_n3_365nm.pdf e .png
A extração requer PyMuPDF (pip install pymupdf); o desenho só precisa de numpy e matplotlib.
"""
import sys
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt

AQUI = Path(__file__).resolve().parent
CSV = AQUI / "luo2013_fig3_espectro_365nm.csv"
SAIDA = AQUI.parent / "figuras" / "fig04_espectro_n3_365nm"


def extrair(pdf):
    import pymupdf

    pagina = pymupdf.open(pdf)[3]  # p. 85 da revista = 4a página do PDF
    # contorno azul da curva (preenchimento RGB ~ (0.227, 0.325, 0.643)), painel da esquerda
    curva = next(d for d in pagina.get_drawings()
                 if d.get("fill") and abs(d["fill"][2] - 0.643) < 1e-3 and d["rect"].x0 < 110)

    pts = []
    t = np.linspace(0, 1, 12)[:, None]
    for it in curva["items"]:
        if it[0] == "l":
            pts += [(it[1].x, it[1].y), (it[2].x, it[2].y)]
        elif it[0] == "c":
            P = [np.array([q.x, q.y]) for q in it[1:5]]
            pts += list((1 - t) ** 3 * P[0] + 3 * (1 - t) ** 2 * t * P[1] + 3 * (1 - t) * t ** 2 * P[2] + t ** 3 * P[3])
    pts = np.array(pts)

    # calibração: centro das marcas de escala (em pontos PDF) -> valores dos eixos
    marcas_x = [119.79, 141.02, 161.66, 182.68, 203.18, 224.30, 244.73, 265.95, 286.83]  # 350 ... 750 nm
    marcas_y = [356.45, 332.46, 308.48, 284.62, 260.75]                                # 0 ... 8
    ax_, bx_ = np.polyfit(marcas_x, np.arange(350, 751, 50), 1)
    ay_, by_ = np.polyfit(marcas_y, np.arange(0, 9, 2), 1)
    lam, inten = ax_ * pts[:, 0] + bx_, ay_ * pts[:, 1] + by_

    # o contorno de um traço tem dois lados: ida (lambda crescente) e volta; a curva é a média dos dois
    k = int(np.argmax(lam))
    ida, volta = np.c_[lam[:k + 1], inten[:k + 1]], np.c_[lam[k + 1:], inten[k + 1:]]
    ida, volta = ida[np.argsort(ida[:, 0], kind="stable")], volta[np.argsort(volta[:, 0], kind="stable")]
    grade = np.arange(302.0, 750.01, 0.5)
    media = (np.interp(grade, ida[:, 0], ida[:, 1]) + np.interp(grade, volta[:, 0], volta[:, 1])) / 2

    np.savetxt(CSV, np.c_[grade, media], delimiter=",", fmt=("%.1f", "%.4f"),
               header="comprimento_de_onda_nm,intensidade_u_arb  (Luo e Breeding 2013, Fig. 3, FL, excitacao 365 nm; "
                      "digitalizado do PDF vetorial; incerteza ~0,7 nm no eixo x)", comments="# ")
    return grade, media


def desenhar(lam, inten):
    plt.rcParams.update({"font.family": "STIXGeneral", "mathtext.fontset": "stix", "font.size": 10,
                         "xtick.labelsize": 9, "ytick.labelsize": 9})
    cor = "#2b4c9b"
    cinza = "0.35"
    YMAX = 5.6

    fig, ax = plt.subplots(figsize=(5.2, 3.4))
    ax.plot(lam, np.minimum(inten, YMAX + 1), color=cor, lw=1.3, clip_on=True)
    ax.set_xlim(330, 750)
    ax.set_ylim(-0.15, YMAX)
    ax.set_yticks(np.arange(0, 6, 1))
    ax.set_yticklabels([])
    ax.set_xlabel("comprimento de onda de emissão (nm)")
    ax.set_ylabel("intensidade de fluorescência (u. arb.)")
    ax.grid(alpha=0.25)

    # banda lateral de fônons: faixa de 415 a ~550 nm
    ax.axvspan(415, 550, color=cor, alpha=0.07, lw=0)
    ax.annotate("", xy=(415, 5.0), xytext=(550, 5.0),
                arrowprops=dict(arrowstyle="<->", color=cinza, lw=0.8, shrinkA=0, shrinkB=0))
    ax.text(482.5, 5.12, "banda lateral de fônons", ha="center", va="bottom", fontsize=8.5, color=cinza)

    # ZPL
    ax.annotate("ZPL", xy=(414.5, 2.5), xytext=(394, 3.25), fontsize=8.5, ha="center", va="center",
                arrowprops=dict(arrowstyle="-|>", color="k", lw=0.7, mutation_scale=7, shrinkA=2, shrinkB=1.5))
    # luz de excitação espalhada (pico truncado)
    ax.text(356, 2.8, "luz de excitação espalhada\n(365 nm, fora de escala)", rotation=90, ha="right", va="center",
            fontsize=7.5, color=cinza, linespacing=1.1)
    # 2a ordem da excitação
    ax.annotate("2ª ordem da excitação\n(2 × 365 nm)", xy=(729, 0.5), xytext=(700, 1.55), fontsize=7.5,
                ha="center", color=cinza, linespacing=1.1,
                arrowprops=dict(arrowstyle="-|>", color=cinza, lw=0.7, mutation_scale=7, shrinkB=1.5))

    fig.tight_layout()
    SAIDA.parent.mkdir(exist_ok=True)
    fig.savefig(SAIDA.with_suffix(".pdf"))
    fig.savefig(SAIDA.with_suffix(".png"), dpi=300)
    return fig


if __name__ == "__main__":
    if len(sys.argv) > 1:
        extrair(sys.argv[1])                       # refaz o CSV a partir do PDF
    dados = np.loadtxt(CSV, delimiter=",")
    lam, inten = dados[:, 0], dados[:, 1]
    desenhar(lam, inten)
    print("ok:", SAIDA.with_suffix(".pdf"))
