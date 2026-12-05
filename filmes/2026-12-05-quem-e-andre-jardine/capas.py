"""Capas do YouTube (1280x720): A "DE DEMITIDO A REI" (antes/depois) e B "ELE VEM?" (grito). Uso: py capas.py"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter, ImageEnhance
D = os.path.dirname(os.path.abspath(__file__)); M = os.path.join(D, "material"); FT = "F:/NetoCortes/fontes/"
SLE, LIMA, BR, VERM = (20, 23, 27), (200, 255, 31), (244, 242, 238), (226, 72, 61)
f = lambda t: ImageFont.truetype(FT + "anton-latin-400-normal.ttf", t)  # noqa: E731
CET = Image.open("F:/NetoCortes/marca/433/amostras/cetim_limpo_2.jpg").convert("RGB")


def fundo():
    b = CET.rotate(90, expand=True).resize((1280, 720)); return ImageEnhance.Brightness(b).enhance(.8)


def rec(nome, h):
    r = Image.open(os.path.join(M, "recortes", nome + ".png")).convert("RGBA"); return r.resize((int(r.width * h / r.height), h), Image.LANCZOS)


def some_base(r, faixa=.18):
    a = r.getchannel("A"); g = Image.linear_gradient("L").resize(r.size); g = g.point(lambda v: 255 if v < 255 * (1 - faixa) else int(255 * (255 - v) / (255 * faixa)))
    r.putalpha(Image.composite(a, Image.new("L", r.size, 0), g)); return r


def caixa(d, xy, s, fs, cor, fundo_=None, anc="la", pad=(16, 8)):
    b = d.textbbox(xy, s, font=f(fs), anchor=anc)
    if fundo_: d.rectangle((b[0] - pad[0], b[1] - pad[1], b[2] + pad[0], b[3] + pad[1]), fill=fundo_)
    d.text(xy, s, font=f(fs), fill=cor, anchor=anc)


def contorno(r, cor, larg=6):
    a = r.getchannel("A").filter(ImageFilter.MaxFilter(larg * 2 + 1)); c = Image.new("RGBA", r.size, cor + (0,)); c.putalpha(a); c.alpha_composite(r); return c


# A · a virada: esquerda fria (São Paulo 2019), direita quente (taças), seta lima
a = fundo().convert("RGBA")
esq = some_base(ImageOps.grayscale(rec("jardine-sp-frustrado", 600).convert("RGB")).convert("RGBA")); esq.putalpha(some_base(rec("jardine-sp-frustrado", 600)).getchannel("A"))
a.alpha_composite(ImageEnhance.Brightness(esq).enhance(.75), (-60, 140))
dir_ = some_base(rec("jardine-america-tacas", 640), .05); a.alpha_composite(contorno(dir_, LIMA, 5), (1280 - dir_.width + 30, 720 - dir_.height + 10))
d = ImageDraw.Draw(a)
d.polygon([(560, 330), (690, 330), (690, 290), (770, 370), (690, 450), (690, 410), (560, 410)], fill=LIMA)
caixa(d, (40, 40), "DEMITIDO", 92, BR, VERM, pad=(18, 6))
caixa(d, (1240, 40), "REI", 140, SLE, LIMA, anc="ra", pad=(22, 4))
a.convert("RGB").save(os.path.join(D, "capas", "capa-a-de-demitido-a-rei-1280x720.jpg"), quality=92)

# B · o grito: recorte grande à direita, escudo atrás, "ELE VEM?" na caixa lima
b = fundo().convert("RGBA")
e = Image.open(os.path.join(M, "escudo-flamengo.png")).convert("RGBA").resize((560, 560)); e.putalpha(e.getchannel("A").point(lambda v: int(v * .35))); b.alpha_composite(e, (690, 60))
r = Image.open(os.path.join(M, "jardine-flamengo-recorte.png")).convert("RGBA"); r = some_base(r.resize((int(r.width * 760 / r.height), 760), Image.LANCZOS)); b.alpha_composite(r, (1280 - r.width + 60, 720 - r.height + 40))
d = ImageDraw.Draw(b)
caixa(d, (50, 140), "ELE", 170, BR); caixa(d, (50, 340), "VEM?", 190, SLE, LIMA, pad=(20, 4))
caixa(d, (54, 600), "O PROVÁVEL TÉCNICO DO FLAMENGO", 46, BR)
b.convert("RGB").save(os.path.join(D, "capas", "capa-b-ele-vem-1280x720.jpg"), quality=92)
print("capas prontas")
