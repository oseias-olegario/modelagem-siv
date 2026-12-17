"""Extrai as curvas de níveis de energia da Fig. 3(b) de Hepp 2014.

Fonte: C. Hepp et al., "Electronic structure of the silicon vacancy color center in diamond",
Phys. Rev. Lett. 112, 036405 (2014), DOI 10.1103/PhysRevLett.112.036405. Página 3 do PDF
publicado pela APS, Fig. 3(b): níveis calculados do estado excitado (painel de cima, curvas
vermelhas) e do fundamental (painel de baixo, curvas azuis), com o campo ao longo de [001],
de 0 a 7 T. O PDF do artigo não está neste repositório; as coordenadas abaixo valem para a
versão publicada pela APS.

No PDF a figura é vetorial: cada nível é uma linha poligonal guardada no arquivo, com
coordenadas exatas. O script:
  1. converte a página 3 em SVG (pdftocairo, do poppler);
  2. pega as 4 linhas vermelhas e as 4 azuis do painel (b) e aplica a transformação de
     coordenadas;
  3. converte as coordenadas (pt) em campo (T) e energia (GHz) pelas marcas dos eixos;
  4. interpola cada curva em B = 0; 0,25; ...; 7 T.
Marcas dos eixos (pt, lidas no SVG da página 3): eixo x 0, 1, ..., 7 T em 408,49 ... 539,24;
painel de cima 150, 0, -150 GHz em 65,93; 92,14; 118,30; painel de baixo em 144,05;
168,89; 193,72.

Uso:  python extrai_niveis_hepp_fig3.py caminho/do/artigo.pdf
Saídas, na pasta deste script:
        hepp2014_fig3_niveis.csv (estado, nível, B em T, energia em GHz);
            os mesmos valores estão copiados no notebook modelagem_SiV.ipynb (Seção 7.3)
        conferencia_fig3.png (figura original com os pontos extraídos por cima);
            reproduz a figura do artigo e, por isso, não faz parte do repositório
Requer: poppler (pdftocairo), cairosvg, numpy, pillow.
"""
import io
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

AQUI = Path(__file__).resolve().parent
X_B0, X_B7 = 408.49, 539.24                        # marcas 0 T e 7 T
PAINEIS = {                                        # estado: (cor do traço, y de +150, y de 0, y de -150)
    "e": ("rgb(100%, 0%, 0%)", 65.93, 92.14, 118.30),
    "g": ("rgb(0%, 0%, 100%)", 144.05, 168.89, 193.72),
}
B_GRADE = np.arange(0, 7 + 1e-9, 0.25)


def svg_da_pagina(pdf):
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["pdftocairo", "-svg", "-f", "3", "-l", "3", pdf, f"{tmp}/p3.svg"], check=True)
        return open(f"{tmp}/p3.svg", encoding="utf-8").read()


def linhas_por_cor(svg, cor):
    # Linhas poligonais (comandos M/L) com o traço da cor dada, em pt da página. Um mesmo
    # <path> pode reunir várias linhas (uma por comando M). Só ficam as do painel (b):
    # o painel (a), à esquerda, tem traços curtos das mesmas cores.
    linhas = []
    for m in re.finditer(r'<path ([^>]*?)d="([^"]+)"(?: transform="([^"]+)")?\s*/>', svg):
        atributos, d, transf = m.groups()
        if f'stroke="{cor}"' not in atributos:
            continue
        for trecho in re.split(r"(?=M)", d):
            v = np.array(list(map(float, re.findall(r"-?\d+\.?\d*", trecho)))).reshape(-1, 2)
            if transf:
                a, b, c, dd, e, f = map(float, re.findall(r"-?\d+\.?\d*", transf))
                v = np.column_stack([a * v[:, 0] + c * v[:, 1] + e, b * v[:, 0] + dd * v[:, 1] + f])
            if len(v) > 2 and v[:, 0].min() > X_B0 - 1:
                linhas.append(v)
    return linhas


def extrai(svg):
    dados = []
    for estado, (cor, y_mais, y_zero, y_menos) in PAINEIS.items():
        pt_por_ghz = (y_menos - y_mais) / 300
        curvas = []
        for v in linhas_por_cor(svg, cor):
            B = (v[:, 0] - X_B0) / (X_B7 - X_B0) * 7
            E = (y_zero - v[:, 1]) / pt_por_ghz
            ordem = np.argsort(B)
            curvas.append(np.interp(B_GRADE, B[ordem], E[ordem]))
        assert len(curvas) == 4, f"esperava 4 curvas no estado {estado}, achei {len(curvas)}"
        curvas.sort(key=np.mean)                   # nível 1 = mais baixo
        for k, E in enumerate(curvas, start=1):
            dados += [(estado, k, round(B, 2), round(e, 2)) for B, e in zip(B_GRADE, E)]
    return dados


def conferencia(svg, dados, arquivo=AQUI / "conferencia_fig3.png", escala=8):
    # Desenha a página original e marca os pontos extraídos (círculos pretos) sobre as curvas.
    import cairosvg
    from PIL import Image, ImageDraw
    png = cairosvg.svg2png(bytestring=svg.encode(), scale=escala, background_color="white")
    im = Image.open(io.BytesIO(png)).convert("RGB")
    desenho = ImageDraw.Draw(im)
    for estado, _, B, E in dados:
        _, y_mais, y_zero, y_menos = PAINEIS[estado]
        x = (X_B0 + B / 7 * (X_B7 - X_B0)) * escala
        y = (y_zero - E * (y_menos - y_mais) / 300) * escala
        desenho.ellipse([x - 6, y - 6, x + 6, y + 6], outline="black", width=2)
    im.crop(tuple(round(v * escala) for v in (318, 40, 562, 224))).save(arquivo)


if __name__ == "__main__":
    svg = svg_da_pagina(sys.argv[1])
    dados = extrai(svg)
    with open(AQUI / "hepp2014_fig3_niveis.csv", "w", encoding="utf-8") as arq:
        arq.write("estado,nivel,B_T,energia_GHz\n")
        for linha in dados:
            arq.write(",".join(str(v) for v in linha) + "\n")
    conferencia(svg, dados)
    print(f"{len(dados)} pontos em hepp2014_fig3_niveis.csv; conferência em conferencia_fig3.png")
