"""2 capas pra teste A/B, em 1080x1920 (Shorts/Reels/TikTok) e 1280x720 (YouTube), na marca Neto Sports (navy/marfim/menta).
A: o lance (chapéu congelado com o círculo no Nico) · B: a pessoa (recorte do Nico sobre o cetim + "O REAL VAI RECOMPRAR?")."""
import os

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
FT = "F:/NetoCortes/fontes/"
SLATE, SLATE_ESC, TIT, LIMA, BR = (22, 26, 53), (14, 17, 36), (201, 198, 214), (200, 255, 31), (245, 244, 250)  # paleta Neto Sports (índigo/lilás/lima, 05/12/2026)
C = os.path.join(AQUI, "capas")
ANTON, INTER = "anton-latin-400-normal.ttf", "inter-latin-800-normal.ttf"


def f(nome, t):
    return ImageFont.truetype(FT + nome, t)


def caixa(d, xy, txt, fonte, cor, fundo=None, ancora="la", pad=(22, 14)):
    b = d.textbbox(xy, txt, font=fonte, anchor=ancora)
    if fundo:
        d.rectangle((b[0] - pad[0], b[1] - pad[1], b[2] + pad[0], b[3] + pad[1]), fill=fundo)
    d.text(xy, txt, font=fonte, fill=cor, anchor=ancora)
    return b


def base(t):
    im = Image.open(os.path.join(C, f"_base_{t}.jpg")).convert("RGB")
    im = ImageEnhance.Color(im).enhance(1.25)
    return ImageEnhance.Contrast(im).enhance(1.06)


def recorte(nome, alt):
    r = Image.open(os.path.join(AQUI, "recortes", nome))
    return r.resize((int(r.width * alt / r.height), alt), Image.LANCZOS)


def cola(base, r, x, y):
    sombra = Image.new("RGBA", r.size, (0, 0, 0, 0))
    sombra.putalpha(r.getchannel("A").filter(ImageFilter.GaussianBlur(28)).point(lambda a: int(a * .7)))
    base.paste(sombra, (x + 14, y + 18), sombra)
    base.paste(r, (x, y), r)


def fundo_marca(W, H, tipo="cetim"):
    im = Image.open(f"F:/NetoCortes/marca/neto-sports/amostras/{tipo}_limpo_2.jpg").convert("RGB")
    k = max(W / im.width, H / im.height)
    im = im.resize((int(im.width * k + .5), int(im.height * k + .5)), Image.LANCZOS)
    x, y = (im.width - W) // 2, (im.height - H) // 2
    return im.crop((x, y, x + W, y + H))


def faixa(d, y0, y1, W):
    d.rectangle((0, y0, W, y1), fill=SLATE)
    d.rectangle((0, y1 - 10, W, y1), fill=LIMA)


# ---------------- A vertical: o chapéu
a = base("2.0")
d = ImageDraw.Draw(a)
faixa(d, 0, 470, 1080)
bb = caixa(d, (50, 110), "CHAPÉU", f(ANTON, 200), LIMA)
caixa(d, (bb[2] + 30, 130), "NA", f(ANTON, 92), BR)
caixa(d, (bb[2] + 30, 236), "JUVE", f(ANTON, 92), BR)
caixa(d, (540, 1640), "E ASSISTÊNCIA DE CABEÇA", f(INTER, 60), BR, fundo=SLATE, ancora="mm")
caixa(d, (540, 1760), "COMO 3×0 JUVENTUS", f(INTER, 52), SLATE_ESC, fundo=TIT, ancora="mm")
a.save(os.path.join(C, "capa-a-vertical-1080x1920.jpg"), quality=92)

# ---------------- B vertical: a pergunta
b = fundo_marca(1080, 1920)
r = recorte("nico-palmas.png", 1300)
cola(b, r, (1080 - r.width) // 2 + 20, 1920 - 1300 - 260)
d = ImageDraw.Draw(b)
faixa(d, 1320, 1920, 1080)
caixa(d, (60, 1370), "O REAL VAI", f(ANTON, 150), BR)
caixa(d, (60, 1550), "RECOMPRAR?", f(ANTON, 170), LIMA)
caixa(d, (60, 1795), "NICO PAZ · COMO 3×0 JUVENTUS", f(INTER, 44), TIT)
b.save(os.path.join(C, "capa-b-vertical-1080x1920.jpg"), quality=92)

# ---------------- A YouTube
ya = base("2.0").crop((0, 400, 1080, 1008)).resize((1280, 720), Image.LANCZOS)
d = ImageDraw.Draw(ya)
d.rectangle((0, 0, 560, 720), fill=SLATE); d.rectangle((550, 0, 560, 720), fill=LIMA)
caixa(d, (40, 70), "CHAPÉU", f(ANTON, 150), LIMA)
caixa(d, (40, 265), "NA JUVE", f(ANTON, 110), BR)
caixa(d, (40, 440), "E ASSISTÊNCIA", f(INTER, 48), BR)
caixa(d, (40, 505), "DE CABEÇA", f(INTER, 48), BR)
caixa(d, (40, 630), "NICO PAZ · COMO 3×0 JUVENTUS", f(INTER, 28), TIT)
ya.save(os.path.join(C, "capa-a-youtube-1280x720.jpg"), quality=92)

# ---------------- B YouTube
yb = fundo_marca(1280, 720)
cola(yb, recorte("nico-bracos.png", 690), 230, 30)
d = ImageDraw.Draw(yb)
d.rectangle((720, 0, 1280, 720), fill=SLATE); d.rectangle((720, 0, 730, 720), fill=LIMA)
caixa(d, (770, 90), "O REAL", f(ANTON, 120), BR)
caixa(d, (770, 250), "VAI", f(ANTON, 120), BR)
caixa(d, (770, 410), "RECOMPRAR?", f(ANTON, 84), LIMA)
caixa(d, (770, 620), "NICO PAZ · COMO 3×0 JUVE", f(INTER, 28), TIT)
yb.save(os.path.join(C, "capa-b-youtube-1280x720.jpg"), quality=92)

# folha de teste: como aparece pequeno
t = Image.new("RGB", (4 * 200 + 50, 360), (240, 240, 240))
for i, n in enumerate(("capa-a-vertical-1080x1920.jpg", "capa-b-vertical-1080x1920.jpg")):
    t.paste(Image.open(os.path.join(C, n)).resize((180, 320)), (10 + i * 200, 20))
for i, n in enumerate(("capa-a-youtube-1280x720.jpg", "capa-b-youtube-1280x720.jpg")):
    t.paste(Image.open(os.path.join(C, n)).resize((210, 118)), (420 + i * 220, 20))
t.save(os.path.join(C, "_folha.jpg"), quality=90)
print("capas prontas")
