"""Extrai as posições dos picos do espectro medido na Fig. 2(a) de Hepp 2014.

Fonte: C. Hepp et al., "Electronic structure of the silicon vacancy color center in diamond",
Phys. Rev. Lett. 112, 036405 (2014), DOI 10.1103/PhysRevLett.112.036405. Página 2 do PDF
publicado pela APS, Fig. 2(a): espectro de um conjunto de centros SiV- com o campo ao longo
de [001], de 0 a 7 T (mapa de cores = intensidade, escala logarítmica). O PDF do artigo não
está neste repositório; as coordenadas abaixo valem para a versão publicada pela APS.

No PDF a figura é vetorial: o mapa é feito de polígonos coloridos (colormap "jet" de
64 cores do MATLAB) e as transições calculadas por Hepp são linhas brancas. O script:
  1. converte a página 2 em SVG (pdftocairo, do poppler);
  2. apaga as linhas (todo traço com "stroke") e os textos;
  3. desenha só os polígonos do painel (a) em alta resolução (cairosvg);
  4. converte cada cor no índice do colormap (0 a 63 = intensidade em escala log);
  5. a cada 0,25 T, procura os máximos locais do perfil de intensidade ao longo da
     frequência (proeminência >= 4 níveis de cor; |frequência| <= 250 GHz).
A escala vem das marcas dos eixos da própria figura (0 a 7 T; -200 a 200 GHz).

Uso:  python extrai_picos_hepp_fig2a.py caminho/do/artigo.pdf
Saídas, na pasta deste script:
        hepp2014_fig2a_picos.csv (B em T, frequência em GHz, intensidade, proeminência);
            os mesmos valores estão copiados no notebook modelagem_SiV.ipynb (Seção 7.4)
        conferencia_fig2a.png (mapa medido, sem as curvas de Hepp, com os picos marcados);
            reproduz a figura do artigo e, por isso, não faz parte do repositório
Requer: poppler (pdftocairo), cairosvg, lxml, numpy, scipy, pillow.
"""
import io
import subprocess
import sys
import tempfile
from pathlib import Path

import cairosvg
import numpy as np
from lxml import etree
from PIL import Image
from scipy.ndimage import gaussian_filter1d
from scipy.signal import find_peaks

# Painel (a) e marcas dos eixos, em pontos (pt) do PDF, lidos do SVG da página 2
X0, X1, Y0, Y1 = 99.79, 244.45, 504.03, 642.15   # retângulo do painel (a)
X_B0, PT_POR_T = 99.79, 20.6667                   # marcas 0, 1, ..., 6 T: 99,79 ... 223,79 pt
Y_F0, PT_POR_GHZ = 573.07, 0.230200               # marcas 200, ..., -200 GHz: 527,03 ... 619,11 pt
ESCALA = 10                                       # pixels por pt
PASSO_B, PROMINENCIA, F_MAX = 0.25, 4.0, 250.0
AQUI = Path(__file__).resolve().parent


def jet(m=64):
    # Colormap jet(m) do MATLAB.
    n = int(np.ceil(m / 4))
    u = np.r_[np.arange(1, n + 1) / n, np.ones(n - 1), np.arange(n, 0, -1) / n]
    g = int(np.ceil(n / 2)) - (m % 4 == 1) + np.arange(1, len(u) + 1)
    J = np.zeros((m, 3))
    for col, idx in ((0, g + n), (1, g), (2, g - n)):
        k = (idx >= 1) & (idx <= m)
        J[idx[k] - 1, col] = u[k]
    return J


def mapa_do_painel(pdf):
    with tempfile.TemporaryDirectory() as tmp:
        svg = f"{tmp}/p2.svg"
        subprocess.run(["pdftocairo", "-svg", "-f", "2", "-l", "2", pdf, svg], check=True)
        tree = etree.parse(svg)
    ns = "{http://www.w3.org/2000/svg}"
    for el in list(tree.getroot().iter()):
        if el.tag == ns + "use":                                   # textos (glifos)
            el.getparent().remove(el)
        elif el.tag == ns + "path" and el.get("stroke") not in (None, "none"):
            el.getparent().remove(el)                              # linhas, eixos e marcas
    png = cairosvg.svg2png(bytestring=etree.tostring(tree), scale=ESCALA, background_color="white")
    im = Image.open(io.BytesIO(png)).convert("RGB")
    caixa = tuple(round(v * ESCALA) for v in (X0, Y0, X1, Y1))
    painel = im.crop(caixa)
    rgb = np.asarray(painel, float) / 255
    dist = ((rgb[:, :, None, :] - jet()[None, None]) ** 2).sum(-1)
    return dist.argmin(-1).astype(float), painel                   # índice 0..63 de cada pixel e a imagem


def picos(mapa):
    H, W = mapa.shape
    freq = (Y_F0 - (Y0 + (np.arange(H) + 0.5) / ESCALA)) / PT_POR_GHZ
    col = lambda B: int(np.clip(round((X_B0 + B * PT_POR_T - X0) * ESCALA - 0.5), 0, W - 1))
    sigma = 1.5 * PT_POR_GHZ * ESCALA                              # suavização de 1,5 GHz
    linhas = []
    for B in np.arange(0, 7 + 1e-9, PASSO_B):
        B = min(B, 6.95)                                           # última coluna útil do mapa
        perfil = gaussian_filter1d(mapa[:, col(B - 0.04):col(B + 0.04) + 1].mean(1), sigma)
        k, props = find_peaks(perfil, prominence=PROMINENCIA)
        for j, prom in zip(k, props["prominences"]):
            y1, y2, y3 = perfil[j - 1:j + 2]
            den = y1 - 2 * y2 + y3                                 # refino parabólico
            dj = 0.5 * (y1 - y3) / den if den != 0 else 0.0        # (topo plano: centro do patamar)
            f = np.interp(j + dj, np.arange(H), freq)
            if abs(f) <= F_MAX:
                linhas.append((round(B, 2), round(f, 1), round(perfil[j], 1), round(prom, 1)))
    return linhas


def conferencia(painel, dados, arquivo=AQUI / "conferencia_fig2a.png"):
    # Marca os picos extraídos (círculos pretos) sobre o mapa medido.
    from PIL import ImageDraw
    im = painel.copy()
    desenho = ImageDraw.Draw(im)
    for B, f, _, _ in dados:
        x = (X_B0 + B * PT_POR_T - X0) * ESCALA
        y = (Y_F0 - f * PT_POR_GHZ - Y0) * ESCALA
        desenho.ellipse([x - 7, y - 7, x + 7, y + 7], outline="black", width=3)
    im.save(arquivo)


if __name__ == "__main__":
    mapa, painel = mapa_do_painel(sys.argv[1])
    dados = picos(mapa)
    with open(AQUI / "hepp2014_fig2a_picos.csv", "w", encoding="utf-8") as arq:
        arq.write("B_T,freq_GHz,intensidade_indice,proeminencia\n")
        for linha in dados:
            arq.write(",".join(str(v) for v in linha) + "\n")
    conferencia(painel, dados)
    print(f"{len(dados)} picos em hepp2014_fig2a_picos.csv; conferência em conferencia_fig2a.png")
