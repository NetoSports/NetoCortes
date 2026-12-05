"""2 capas pra teste A/B, em 1080x1920 (Shorts/Reels/TikTok) e 1280x720 (YouTube).
A: o lance (quadro real congelado com o caminho da trivela + "23 M") · B: a pessoa (Bellingham + "ENTROU NO INTERVALO")."""
import os

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
FT = "F:/NetoCortes/fontes/"
# marca NETO SPORTS (05/12/2026): AM = Lime Laser, CI = Silver Lilac, PRETO = índigo escuro, QUADRO = Abyss Indigo
AM, CI, BRANCO, PRETO, QUADRO = (200, 255, 31), (201, 198, 214), (245, 244, 250), (14, 17, 36), (22, 26, 53)
C = os.path.join(AQUI, "capas")


def f(nome, t):
    return ImageFont.truetype(FT + nome, t)


ANTON, INTER = "anton-latin-400-normal.ttf", "inter-latin-800-normal.ttf"


def caixa(d, xy, txt, fonte, cor, fundo=None, ancora="la", pad=(22, 14)):
    b = d.textbbox(xy, txt, font=fonte, anchor=ancora)
    if fundo:
        d.rectangle((b[0] - pad[0], b[1] - pad[1], b[2] + pad[0], b[3] + pad[1]), fill=fundo)
    d.text(xy, txt, font=fonte, fill=cor, anchor=ancora)
    return b


def lance():
    im = Image.open(os.path.join(C, "_base_real_33.7.jpg")).convert("RGB")
    im = ImageEnhance.Color(im).enhance(1.2)
    return ImageEnhance.Brightness(im).enhance(1.15)


def pessoa(alt):
    r = Image.open(os.path.join(AQUI, "recortes", "bellingham.png"))
    return r.resize((int(r.width * alt / r.height), alt), Image.LANCZOS)


def cola(base, r, x, y):
    sombra = Image.new("RGBA", r.size, (0, 0, 0, 0))
    sombra.putalpha(r.getchannel("A").filter(ImageFilter.GaussianBlur(28)).point(lambda a: int(a * .7)))
    base.paste(sombra, (x + 14, y + 18), sombra)
    base.paste(r, (x, y), r)


def quadro(W, H):  # fundo da marca (cetim), nunca preto chapado
    im = Image.open("F:/NetoCortes/marca/neto-sports/amostras/cetim_limpo_2.jpg").convert("RGB")
    k = max(W / im.width, H / im.height)
    im = im.resize((int(im.width * k + .5), int(im.height * k + .5)), Image.LANCZOS)
    x, y = (im.width - W) // 2, (im.height - H) // 2
    return im.crop((x, y, x + W, y + H))


# ---------------- A vertical
a = lance()
d = ImageDraw.Draw(a)
d.rectangle((0, 0, 1080, 470), fill=QUADRO); d.rectangle((0, 460, 1080, 470), fill=AM)
bb = caixa(d, (50, 250), "TRIVELA", f(ANTON, 160), AM)
caixa(d, (bb[2] + 36, 268), "DE 23", f(ANTON, 92), BRANCO)
caixa(d, (bb[2] + 36, 368), "METROS", f(ANTON, 72), BRANCO)
caixa(d, (540, 1640), "ENTROU NO INTERVALO", f(INTER, 64), BRANCO, fundo=PRETO, ancora="mm")
caixa(d, (540, 1760), "E DECIDIU O JOGO", f(INTER, 64), PRETO, fundo=CI, ancora="mm")
a.save(os.path.join(C, "capa-a-vertical-1080x1920.jpg"), quality=92)

# ---------------- B vertical
b = quadro(1080, 1920)
cola(b, pessoa(1300), 400, 820)
d = ImageDraw.Draw(b)
caixa(d, (60, 260), "ENTROU NO", f(ANTON, 150), BRANCO)
caixa(d, (60, 430), "INTERVALO", f(ANTON, 150), BRANCO)
caixa(d, (60, 610), "E FEZ ISSO", f(ANTON, 150), PRETO, fundo=AM, pad=(20, 10))
caixa(d, (60, 1740), "REAL MADRID 5×1 PSV", f(INTER, 52), CI, fundo=PRETO)
b.save(os.path.join(C, "capa-b-vertical-1080x1920.jpg"), quality=92)

# ---------------- A YouTube (corte do campo congelado)
base = lance().crop((40, 640, 800, 1068)).resize((1280, 720), Image.LANCZOS)  # Bellingham à direita do painel
d = ImageDraw.Draw(base)
d.rectangle((0, 0, 560, 720), fill=QUADRO); d.rectangle((550, 0, 560, 720), fill=AM)
caixa(d, (40, 70), "TRIVELA", f(ANTON, 150), AM)
caixa(d, (40, 255), "DE 23 METROS", f(ANTON, 84), BRANCO)
caixa(d, (40, 390), "BELLINGHAM", f(INTER, 54), BRANCO)
caixa(d, (40, 460), "SAIU DO BANCO", f(INTER, 54), PRETO, fundo=CI, pad=(14, 8))
caixa(d, (40, 620), "REAL MADRID 5×1 PSV", f(INTER, 34), CI)
base.save(os.path.join(C, "capa-a-youtube-1280x720.jpg"), quality=92)

# ---------------- B YouTube
yb = quadro(1280, 720)
cola(yb, pessoa(1150), 760, 70)
d = ImageDraw.Draw(yb)
caixa(d, (50, 90), "ENTROU NO", f(ANTON, 120), BRANCO)
caixa(d, (50, 230), "INTERVALO", f(ANTON, 120), BRANCO)
caixa(d, (50, 380), "E FEZ ISSO", f(ANTON, 120), PRETO, fundo=AM, pad=(16, 8))
caixa(d, (50, 600), "REAL MADRID 5×1 PSV", f(INTER, 40), CI)
yb.save(os.path.join(C, "capa-b-youtube-1280x720.jpg"), quality=92)

# folha de teste: como aparece pequeno
t = Image.new("RGB", (4 * 200 + 50, 360), (240, 240, 240))
for i, n in enumerate(("capa-a-vertical-1080x1920.jpg", "capa-b-vertical-1080x1920.jpg")):
    t.paste(Image.open(os.path.join(C, n)).resize((180, 320)), (10 + i * 200, 20))
for i, n in enumerate(("capa-a-youtube-1280x720.jpg", "capa-b-youtube-1280x720.jpg")):
    t.paste(Image.open(os.path.join(C, n)).resize((210, 118)), (420 + i * 220, 20))
t.save(os.path.join(C, "_folha.jpg"), quality=90)
print("capas prontas")
