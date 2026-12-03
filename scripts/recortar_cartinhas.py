"""Recorta cada cartinha dos PDFs do produto em PNG, para usar nos criativos.

Uso: python scripts/recortar_cartinhas.py <pasta_saida> <pdf>:<prefixo> [<pdf>:<prefixo> ...]
Ex.: python scripts/recortar_cartinhas.py data/input/ads/cartinhas_fe "1 - Cartinhas para a Igreja.pdf:igreja"
Salva as páginas em <saida>/pdf/<prefixo>_NN.png e as cartinhas em <saida>/cards/<prefixo>_NN.png.
Acha as cartinhas sozinho: blocos não brancos (cartinhas coloridas) ou contornos escuros (cartinhas de colorir).
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image


def runs(mask, min_len=200):
    out, s = [], None
    for i, v in enumerate(list(mask) + [False]):
        if v and s is None: s = i
        if not v and s is not None:
            if i - s >= min_len: out.append((s, i))
            s = None
    return out


def lines(v, thr):
    idx = [i for i, x in enumerate(v) if x > thr]
    grp, cur = [], []
    for i in idx:
        if cur and i - cur[-1] > 3: grp.append(cur); cur = []
        cur.append(i)
    if cur: grp.append(cur)
    return [g[0] for g in grp], [g[-1] for g in grp]


def boxes(img):
    a = np.asarray(img.convert("L")).astype(int)
    cols = runs((a < 245).mean(0) > 0.3); rows = runs((a < 245).mean(1) > 0.3)
    if len(cols) >= 2 and rows:
        # cartinhas coloridas: o miolo claro da cartinha abre buracos grandes; o vão entre cartinhas é estreito
        merged = []
        for r in rows:
            if merged and r[0] - merged[-1][1] > 150: merged[-1] = (merged[-1][0], r[1])
            else: merged.append(r)
        return [(c[0], r[0], c[1], r[1]) for r in merged for c in cols]
    d = a < 120
    c0, c1 = lines(d.sum(0), a.shape[0] * 0.15)
    r0, r1 = lines(d.sum(1), a.shape[1] * 0.3)
    cs = [(c0[i], c1[i + 1]) for i in range(0, len(c0) - 1, 2)]
    # contornos horizontais: pares topo/base com altura de cartinha
    rs, i = [], 0
    while i < len(r0) - 1:
        top = r0[i]; j = i + 1
        while j < len(r0) and r1[j] - top < 500: j += 1
        if j < len(r0): rs.append((top, r1[j])); i = j + 1
        else: break
    if rs:  # todas as cartinhas de colorir têm a mesma altura; corrige contorno cortado
        hmax = max(b - t for t, b in rs); rs = [(t, t + hmax) for t, _ in rs]
    return [(c[0] - 2, r[0] - 2, c[1] + 2, r[1] + 2) for r in rs for c in cs]


def main(out, items):
    import pypdfium2 as pdfium
    out = Path(out); (out / "pdf").mkdir(parents=True, exist_ok=True); (out / "cards").mkdir(exist_ok=True)
    for item in items:
        pdf, pre = item.rsplit(":", 1)
        doc = pdfium.PdfDocument(pdf); n = 0
        for i in range(len(doc)):
            page = doc[i].render(scale=3).to_pil().convert("RGB")
            page.save(out / "pdf" / f"{pre}_{i + 1:02d}.png")
            if i < 2: continue  # capa e instruções
            for b in boxes(page):
                crop = page.crop(b)
                if np.asarray(crop.convert("L")).mean() > 250: continue
                n += 1; crop.save(out / "cards" / f"{pre}_{n:02d}.png")
        print(pre, n, "cartinhas")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
