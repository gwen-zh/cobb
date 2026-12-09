"""Typeset the three model and evaluation expressions used in the COBB poster."""
from pathlib import Path

import matplotlib as mpl

mpl.use('Agg')
from matplotlib import pyplot as plt

OUT = Path(__file__).resolve().parent
FORMULAS = {
    'site_embedding': r'$\mathbf{e}_i=\mathbf{h}_i^{\mathrm{mut}}-\mathbf{h}_i^{\mathrm{WT}}$',
    'ca_contacts': r'$n_i=\sum_{j:\,\left|i-j\right|>2}\mathbf{1}\!\left(d_{ij}^{\mathrm{C}\alpha}<8\,\mathrm{\AA}\right)$',
    'paired_gain': r'$\Delta\rho=\rho_{\mathrm{D+E+S}}-\rho_{\mathrm{D+E}}$',
}


def render(name, formula):
    fig = plt.figure(figsize=(8, 1.5), facecolor='none')
    fig.text(0.04, 0.5, formula, fontsize=38, color='#1B3148', ha='left', va='center')
    for extension in ('svg', 'pdf', 'png'):
        fig.savefig(OUT / f'{name}.{extension}', transparent=True, dpi=480,
                    bbox_inches='tight', pad_inches=0.025)
    plt.close(fig)


if __name__ == '__main__':
    with mpl.rc_context({'mathtext.fontset': 'stix', 'pdf.fonttype': 42, 'svg.fonttype': 'path'}):
        for stem, expression in FORMULAS.items():
            render(stem, expression)
