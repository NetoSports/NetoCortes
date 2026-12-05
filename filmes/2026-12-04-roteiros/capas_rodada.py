"""Capas A/B (1080x1920 e 1280x720) dos 3 vídeos da última rodada (433 DADOS). Uso: py capas_rodada.py <pasta do filme>
A: quadro do vídeo (capas/_base_*.jpg, render limpo) + faixa com o título · B: foto/escudo + número em caixa lima."""
import glob
import os
import sys

from PIL import Image, ImageDraw, ImageFont, ImageOps

D = os.path.abspath(sys.argv[1]); NOME = os.path.basename(D)
C = os.path.join(D, "capas"); FT = "F:/NetoCortes/fontes/"
SL, SLE, TIT, LIMA, BR = (30, 34, 39), (20, 23, 27), (181, 175, 166), (200, 255, 31), (244, 242, 238)
f = lambda n, t: ImageFont.truetype(FT + n, t)  # noqa: E731
ANTON, INTER = "anton-latin-400-normal.ttf", "inter-latin-800-normal.ttf"


def caixa(d, xy, txt, fonte, cor, fundo=None, ancora="la", pad=(22, 14)):
    b = d.textbbox(xy, txt, font=fonte, anchor=ancora)
    if fundo:
        d.rectangle((b[0] - pad[0], b[1] - pad[1], b[2] + pad[0], b[3] + pad[1]), fill=fundo)
    d.text(xy, txt, font=fonte, fill=cor, anchor=ancora)


def cobre(img, w, h, fx=.5, fy=.3):
    return ImageOps.fit(img.convert("RGB"), (w, h), Image.LANCZOS, centering=(fx, fy))


def some_base(r, faixa=.22):  # apaga a borda reta de baixo do recorte
    a = r.getchannel("A"); h = r.height; g = Image.new("L", (1, h))
    for y in range(h): g.putpixel((0, y), int(255 * min(1, (h - y) / (h * faixa))))
    r.putalpha(Image.composite(a, Image.new("L", r.size, 0), g.resize(r.size))); return r


def escurece(img, de=.45):
    g = Image.new("L", (1, 256)); [g.putpixel((0, y), int(255 * max(0, (y / 255 - de) / (1 - de)) * .95)) for y in range(256)]
    m = g.resize(img.size); preto = Image.new("RGB", img.size, SLE); return Image.composite(preto, img, m)


CFG = {
 "2026-12-04-yuri-alberto-rescisao": dict(a=("YURI ALBERTO", "QUER SAIR DE GRAÇA", "PEDIDO DE RESCISÃO · CORINTHIANS"),
   foto="material/yuri-comemora.jpg", fx=.5, fy=.25, crop=580, num="R$ 0", b=("QUER SAIR", "DE GRAÇA"), yt="YURI QUER SAIR DE GRAÇA"),
 "2026-12-04-flamengo-sem-tecnico": dict(a=("CAMPEÃO E", "SEM TÉCNICO", "QUEM ASSUME O FLAMENGO?"),
   foto="material/jardim.jpg", fx=.5, fy=.25, num="QUEM CHEGA?", b=("O FLAMENGO", "SEM TÉCNICO"), yt="FLAMENGO CAMPEÃO E SEM TÉCNICO"),
 "2026-12-04-flamengo-jardine-barroca": dict(a=("O NOVO", "FLAMENGO", "JARDINE NO BANCO · BARROCA COORDENADOR"),
   foto="material/jardine-america-medalha.webp", fx=.5, fy=.15, recorte="material/jardine-flamengo-recorte.png", num="6 TÍTULOS", b=("JARDINE NO", "FLAMENGO?"), yt="JARDINE E BARROCA NO FLAMENGO"),
 "2026-12-04-gremio-mirassol-stjd": dict(a=("ANTIJOGO?", "GRÊMIO E MIRASSOL", "PODEM SER PUNIDOS NO STJD"),
   foto="gol-real/toque/0036.jpg", fx=.42, fy=.5, num="81%", b=("ANTIJOGO", "NO STJD?"), yt="GRÊMIO E MIRASSOL NO STJD?"),
}[NOME]
base = sorted(glob.glob(os.path.join(C, "_base_*.jpg")))[0]

# A vertical
a = Image.open(base).convert("RGB"); d = ImageDraw.Draw(a)
d.rectangle((0, 1420, 1080, 1920), fill=SL); d.rectangle((0, 1420, 1080, 1430), fill=LIMA)
caixa(d, (60, 1470), CFG["a"][0], f(ANTON, 150), BR); caixa(d, (60, 1660), CFG["a"][1], f(ANTON, 104), LIMA); caixa(d, (60, 1830), CFG["a"][2], f(INTER, 38), TIT)
a.save(os.path.join(C, "capa-a-vertical-1080x1920.jpg"), quality=92)

# B vertical
if CFG["foto"]:
    b = escurece(cobre(Image.open(os.path.join(D, CFG["foto"])), 1080, 1920, CFG["fx"], CFG["fy"]))
else:
    b = Image.open("F:/NetoCortes/marca/433/amostras/cetim_limpo_2.jpg").convert("RGB").resize((1080, 1920))
    e = Image.open(os.path.join(D, "material", f"escudo-{CFG['escudo']}.png")).convert("RGBA").resize((560, 560), Image.LANCZOS); b.paste(e, (260, 260), e)
if CFG.get("recorte"):  # pessoa recortada sobre o cetim, escudo atrás
    b = Image.open("F:/NetoCortes/marca/433/amostras/cetim_limpo_2.jpg").convert("RGB").resize((1080, 1920))
    e = Image.open(os.path.join(D, "material", "escudo-flamengo.png")).convert("RGBA").resize((620, 620), Image.LANCZOS)
    e.putalpha(e.getchannel("A").point(lambda v: v * .35)); b.paste(e, (230, 150), e)
    r = Image.open(os.path.join(D, CFG["recorte"])).convert("RGBA"); r = some_base(r.resize((1060, int(r.height * 1060 / r.width)), Image.LANCZOS))
    b.paste(r, (10, 1380 - r.height), r); b = escurece(b, .55)
d = ImageDraw.Draw(b)
caixa(d, (540, 1250), CFG["num"], f(ANTON, 150 if len(CFG["num"]) > 4 else 260), SLE, fundo=LIMA, ancora="mm", pad=(30, 12))
caixa(d, (540, 1470), CFG["b"][0], f(ANTON, 120), BR, ancora="mm"); caixa(d, (540, 1620), CFG["b"][1], f(ANTON, 120), LIMA, ancora="mm")
caixa(d, (540, 1800), "@oclassico.433", f(INTER, 40), TIT, ancora="mm")
b.save(os.path.join(C, "capa-b-vertical-1080x1920.jpg"), quality=92)

# A YouTube: quadro + faixa
ya = Image.open(base).convert("RGB").crop((0, CFG.get("crop", 520), 1080, CFG.get("crop", 520) + 608)).resize((1280, 720), Image.LANCZOS); d = ImageDraw.Draw(ya)
d.rectangle((0, 0, 1280, 190), fill=SL); d.rectangle((0, 182, 1280, 190), fill=LIMA)
fs = 110
while ImageDraw.Draw(ya).textlength(CFG["yt"], font=f(ANTON, fs)) > 1200: fs -= 4
caixa(d, (40, 30), CFG["yt"], f(ANTON, fs), BR)
ya.save(os.path.join(C, "capa-a-youtube-1280x720.jpg"), quality=92)

# B YouTube
if CFG["foto"]:
    yb = escurece(cobre(Image.open(os.path.join(D, CFG["foto"])), 1280, 720, CFG["fx"], .35), .35)
else:
    yb = Image.open("F:/NetoCortes/marca/433/amostras/cetim_limpo_2.jpg").convert("RGB").resize((1280, 2276)).crop((0, 700, 1280, 1420))
    e = Image.open(os.path.join(D, "material", f"escudo-{CFG['escudo']}.png")).convert("RGBA").resize((420, 420), Image.LANCZOS); yb.paste(e, (60, 150), e)
if CFG.get("recorte"):
    yb = Image.open("F:/NetoCortes/marca/433/amostras/cetim_limpo_2.jpg").convert("RGB").resize((1280, 2276)).crop((0, 700, 1280, 1420))
    e = Image.open(os.path.join(D, "material", "escudo-flamengo.png")).convert("RGBA").resize((520, 520), Image.LANCZOS)
    e.putalpha(e.getchannel("A").point(lambda v: v * .35)); yb.paste(e, (700, 20), e)
    r = Image.open(os.path.join(D, CFG["recorte"])).convert("RGBA"); r = some_base(r.resize((int(r.width * 700 / r.height), 700), Image.LANCZOS), .12)
    yb.paste(r, (-30, 720 - r.height + 20), r)
d = ImageDraw.Draw(yb)
caixa(d, (1240, 470), CFG["num"], f(ANTON, 110 if len(CFG["num"]) > 4 else 200), SLE, fundo=LIMA, ancora="rs", pad=(24, 10))
caixa(d, (1240, 560), CFG["b"][0], f(ANTON, 64), BR, ancora="rs"); caixa(d, (1240, 650), CFG["b"][1], f(ANTON, 64), LIMA, ancora="rs")
yb.save(os.path.join(C, "capa-b-youtube-1280x720.jpg"), quality=92)
print("capas prontas:", NOME)
