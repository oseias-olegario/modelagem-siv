# Modelagem do centro SiV⁻ em diamante

[![Abrir no Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/oseias-olegario/modelagem-siv/blob/main/modelagem_SiV.ipynb)

Código do Trabalho de Conclusão de Curso *Modelagem e Simulação Computacional de Centros SiV em Diamante para Aplicações em Tecnologias Quânticas*, de Oseias da Silva Olegario, com orientação do Prof. Dr. Vinicius Marrara Pepino (Engenharia Elétrica com Ênfase em Sistemas de Energia e Automação, Escola de Engenharia de São Carlos, Universidade de São Paulo, 2026).

O código monta o Hamiltoniano efetivo do centro SiV⁻ em diamante (acoplamento spin-órbita, efeito Jahn-Teller e efeito Zeeman), diagonaliza-o para os estados fundamental e excitado e calcula, em função da intensidade e da direção do campo magnético, os níveis de energia, a pureza de spin, a frequência de micro-ondas do *qubit* de spin e as 16 componentes da linha de zero fônon (ZPL). Os resultados são comparados com os de Hepp et al. (2014), de onde vêm os parâmetros.

## Conteúdo

| Arquivo ou pasta | O que é |
|---|---|
| `modelagem_SiV.ipynb` | Notebook principal: implementação, validação (25 testes) e Figuras 8 a 12 do TCC. Também confere 39 valores numéricos citados no texto. |
| `figuras/` | Figuras do TCC geradas pelo código, em PDF (a versão usada no texto) e PNG. |
| `extracao/` | Scripts que leem dados das figuras dos artigos e os arquivos CSV que eles geram. |
| `requirements.txt` | Bibliotecas usadas pelo notebook. |

## Como usar

- **Só ler:** abra `modelagem_SiV.ipynb` aqui mesmo no GitHub. O notebook está salvo já executado, com os resultados e as figuras.
- **Executar no navegador, sem instalar nada:** clique em *Open in Colab*, no alto desta página, e depois em *Ambiente de execução → Executar tudo*.
- **Executar no computador** (Python 3.10 ou mais recente):

  ```
  pip install -r requirements.txt notebook
  jupyter notebook modelagem_SiV.ipynb
  ```

A execução completa leva menos de um minuto e grava as figuras na pasta `figuras/`. Se algum teste de validação falhar, ou se algum valor calculado não conferir com o texto do TCC, a célula correspondente para com erro. O notebook foi testado com Python 3.10 e 3.13, NumPy 2.2 e 2.5 e Matplotlib 3.10 e 3.11.

## Correspondência com o TCC

O notebook segue a ordem do TCC, e cada seção indica a seção, as equações e as figuras do texto a que corresponde. As figuras são geradas assim:

| Figura do TCC | Onde é gerada | Arquivo em `figuras/` |
|---|---|---|
| Figura 4 | `extracao/espectro_n3_luo2013.py` | `fig04_espectro_n3_365nm` |
| Figura 8 | notebook, Seção 8 | `fig08_niveis_campo_001` |
| Figura 9 | notebook, Seção 8 | `fig09_niveis_campo_direcoes` |
| Figura 10 (a) e (b) | notebook, Seção 9 | `fig10a_pureza_spin_direcao`, `fig10b_pureza_spin_intensidade` |
| Figura 11 | notebook, Seção 10 | `fig11_microondas_qubit` |
| Figura 12 | notebook, Seção 11 | `fig12_linhas_zpl_campo_001` |

A validação (Seção 3.2 e Tabela 5 do TCC) está na Seção 7 do notebook.

## Dados extraídos dos artigos

Alguns dados de comparação foram lidos diretamente das figuras dos artigos. Nos PDFs dessas figuras, as curvas e os mapas de cores são vetoriais, isto é, guardados como coordenadas, e os scripts da pasta `extracao/` leem essas coordenadas e as convertem pelas marcas dos eixos:

| Script | Fonte | Resultado |
|---|---|---|
| `extrai_niveis_hepp_fig3.py` | Hepp et al. (2014), Fig. 3(b): níveis calculados | `hepp2014_fig3_niveis.csv` (232 energias) |
| `extrai_picos_hepp_fig2a.py` | Hepp et al. (2014), Fig. 2(a): espectro medido | `hepp2014_fig2a_picos.csv` (198 picos) |
| `espectro_n3_luo2013.py` | Luo e Breeding (2013), Fig. 3: espectro do centro N3 | `luo2013_fig3_espectro_365nm.csv` e a Figura 4 do TCC |

Os valores dos dois primeiros arquivos estão copiados no notebook, que por isso roda sozinho. Os PDFs dos artigos não estão no repositório, por causa dos direitos das editoras; para refazer a extração, obtenha-os pelos DOIs abaixo. As coordenadas usadas nos scripts valem para as versões publicadas pelas revistas. Para rodar os scripts:

```
pip install -r extracao/requirements.txt
python extracao/extrai_niveis_hepp_fig3.py caminho/do/artigo_hepp2014.pdf
python extracao/extrai_picos_hepp_fig2a.py caminho/do/artigo_hepp2014.pdf
python extracao/espectro_n3_luo2013.py caminho/do/artigo_luo2013.pdf
```

Os dois primeiros também precisam do programa `pdftocairo`, do pacote Poppler (no Linux, `sudo apt install poppler-utils`; com conda, `conda install -c conda-forge poppler`). Eles gravam, ao lado do CSV, uma imagem de conferência (`conferencia_*.png`) com os pontos extraídos sobre a figura do artigo; essas imagens reproduzem as figuras originais e não fazem parte do repositório. Sem argumento, `espectro_n3_luo2013.py` só desenha a Figura 4 a partir do CSV.

## Referências

- C. Hepp *et al.*, "Electronic structure of the silicon vacancy color center in diamond", *Physical Review Letters* **112**, 036405 (2014). DOI: [10.1103/PhysRevLett.112.036405](https://doi.org/10.1103/PhysRevLett.112.036405). Parâmetros (Tabela I) e dados de comparação (Figs. 2(a) e 3(b)).
- E. I. Rosenthal *et al.*, "Microwave spin control of a tin-vacancy qubit in diamond", *Physical Review X* **13**, 031022 (2023). DOI: [10.1103/PhysRevX.13.031022](https://doi.org/10.1103/PhysRevX.13.031022). Forma matricial dos termos do Hamiltoniano e expressões analíticas usadas nos testes (Apêndice B).
- A. Dietrich *et al.*, "Isotopically varying spectral features of silicon-vacancy in diamond", *New Journal of Physics* **16**, 113019 (2014). DOI: [10.1088/1367-2630/16/11/113019](https://doi.org/10.1088/1367-2630/16/11/113019). Deslocamento da ZPL de centros com ²⁹Si.
- Y. Luo e C. M. Breeding, "Fluorescence produced by optical defects in diamond: measurement, characterization, and challenges", *Gems & Gemology* **49**(2), 82–97 (2013). Espectro do centro N3 (Figura 4 do TCC).

## Como citar

Ao usar este código, cite o TCC:

> OLEGARIO, Oseias da Silva. **Modelagem e simulação computacional de centros SiV em diamante para aplicações em tecnologias quânticas**. 2026. Trabalho de Conclusão de Curso (Graduação em Engenharia Elétrica com Ênfase em Sistemas de Energia e Automação) – Escola de Engenharia de São Carlos, Universidade de São Paulo, São Carlos, 2026.

## Uso de inteligência artificial generativa

Parte deste código foi escrita ou revisada com o apoio do Claude (Anthropic). O autor revisou o código e responde pelo seu conteúdo.

## Licença

O código está sob a licença MIT (arquivo `LICENSE`). Os dados dos arquivos CSV da pasta `extracao/` foram lidos de figuras publicadas por Hepp et al. (2014) e por Luo e Breeding (2013); ao usá-los, cite esses trabalhos.
