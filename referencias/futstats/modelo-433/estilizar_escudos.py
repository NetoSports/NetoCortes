"""Estiliza escudos na identidade 433 (como os selos do @_fut.stats, mas na nossa paleta).
Uso: py estilizar_escudos.py <pasta com escudo-*.png> [saida]
Gera, pra cada escudo:
  <nome>-433.png       selo redondo titânio-claro, escudo em 4 tons (slate, slate médio, titânio, off-white) + meio-tom
  <nome>-433-lima.png  igual, com anel lima grosso (o time em destaque no vídeo)
  folha-escudos-433.jpg  todos lado a lado pra conferir"""
import glob
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SLE, SL, SLM, TIT, TITC, BR, LIMA = (20, 23, 27), (30, 34, 39), (74, 80, 88), (181, 175, 166), (217, 212, 204), (244, 242, 238), (200, 255, 31)
T = 512


def tons(rgb, alfa, lima):
    a = rgb.astype(np.float32) / 255
    L = a @ np.array([.299, .587, .114], np.float32)
    mx, mn = a.max(2), a.min(2)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    out = np.zeros(rgb.shape, np.float32)
    niveis = [(.30, SL), (.55, SLM), (.80, TIT), (1.01, BR)]
    resto = np.ones(L.shape, bool)
    for lim, cor in niveis:
        m = resto & (L < lim)
        out[m] = cor
        resto &= ~m
    viva = (sat > .38) & (L > .18) & (L < .9)
    if lima:
        out[viva] = LIMA
    else:  # cor viva vira o tom médio (mantém o desenho legível sem a cor do clube)
        out[viva & (L < .55)] = SLM
        out[viva & (L >= .55)] = TIT
    return out.astype(np.uint8)


def meio_tom(img, mascara):
    """pontinhos escuros por cima dos tons médios (cara de impresso)."""
    d = Image.new("L", img.size, 0)
    dr = ImageDraw.Draw(d)
    for y in range(0, img.size[1], 6):
        for x in range((y // 6) % 2 * 3, img.size[0], 6):
            dr.ellipse((x - 1, y - 1, x + 1, y + 1), fill=70)
    d = Image.composite(d, Image.new("L", img.size, 0), mascara)
    escuro = Image.new("RGB", img.size, SLE)
    return Image.composite(escuro, img, d)


def selo(caminho, lima):
    im = Image.open(caminho).convert("RGBA")
    bbox = im.getbbox()
    im = im.crop(bbox)
    k = min(T * .66 / im.width, T * .66 / im.height)
    im = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.LANCZOS)
    rgb, alfa = np.array(im)[..., :3], np.array(im)[..., 3]
    novo = Image.fromarray(tons(rgb, alfa, False))  # o escudo fica sempre nos tons; o destaque é o anel
    L = np.array(im.convert("L"))
    medios = Image.fromarray(((L > 60) & (L < 200) & (alfa > 128)).astype(np.uint8) * 255)
    novo = meio_tom(novo, medios)
    novo.putalpha(Image.fromarray(alfa))
    base = Image.new("RGBA", (T, T), (0, 0, 0, 0))
    d = ImageDraw.Draw(base)
    sombra = Image.new("RGBA", (T, T), (0, 0, 0, 0))
    ImageDraw.Draw(sombra).ellipse((14, 22, T - 6, T - 2), fill=(0, 0, 0, 120))
    base.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(8)))
    d.ellipse((8, 8, T - 8, T - 8), fill=TITC + (255,), outline=(LIMA if lima else SL) + (255,), width=18 if lima else 10)
    d.ellipse((30, 30, T - 30, T - 30), outline=(SL if lima else TIT) + (255,), width=4)
    base.alpha_composite(novo, ((T - novo.width) // 2, (T - novo.height) // 2))
    return base


def main():
    pasta = sys.argv[1]
    saida = sys.argv[2] if len(sys.argv) > 2 else os.path.join(pasta, "estilizados")
    os.makedirs(saida, exist_ok=True)
    feitos = []
    for f in sorted(glob.glob(os.path.join(pasta, "escudo-*.png"))):
        nome = os.path.splitext(os.path.basename(f))[0]
        for lima in (False, True):
            s = selo(f, lima)
            p = os.path.join(saida, f"{nome}-433{'-lima' if lima else ''}.png")
            s.save(p)
            feitos.append(p)
    # folha de conferência sobre o slate
    n = len(feitos) // 2
    folha = Image.new("RGB", (min(n, 7) * 180 + 20, ((n + 6) // 7) * 2 * 180 + 20), SL)
    for i, p in enumerate(feitos):
        j, lima = i // 2, i % 2
        x, y = 10 + (j % 7) * 180, 10 + ((j // 7) * 2 + lima) * 180
        folha.paste(Image.open(p).resize((170, 170), Image.LANCZOS), (x, y), Image.open(p).resize((170, 170), Image.LANCZOS))
    folha.save(os.path.join(saida, "folha-escudos-433.jpg"), quality=90)
    print(f"{n} escudos estilizados em {saida}")


if __name__ == "__main__":
    main()
