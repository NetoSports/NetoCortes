"""Capa padrão do 10 E FAIXA (vertical 1080x1920 pro Shorts e 1280x720 pro YouTube), a partir de um quadro do vídeo.

O padrão (ver MARCA.md, seção Capas) vem do que funciona no nicho de cortes de podcast de futebol:
rosto em close com emoção forte + frase curta entre aspas (ou frase aberta com "...") + 1 palavra em lima.

    py marca/10-e-faixa/capa.py --quadro q.png --rosto 1010,300,300 --frase "ELE É MUITO *MALA*" --aspas
        --titulo "JEFFINHO SOBRE O CHERKI" --saida projetos/<p>/capas/capa-a

--rosto x,y,altura: centro do rosto no quadro (px) e altura da cabeça (boné/testa ao queixo), pra enquadrar.
--frase: até ~5 palavras; *palavra* fica em lima; | força a quebra de linha.
Saídas: <saida>-vertical-1080x1920.jpg, <saida>-youtube-1280x720.jpg e <saida>-feed.jpg (como fica a 320 e 160 px).
"""
import argparse
import os
import re

from PIL import Image, ImageDraw, ImageFilter, ImageFont

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
M = os.path.dirname(os.path.abspath(__file__))
FT = os.path.join(RAIZ, "fontes")
GRAFITE, GRAFITE_ESC, SALVIA, LIMA, BRANCO = (44, 47, 51), (28, 30, 33), (185, 196, 180), (200, 255, 26), (243, 245, 241)


def fonte(t):
    return ImageFont.truetype(os.path.join(FT, "league-gothic-latin-400-normal.ttf"), t)


def inter(t):
    return ImageFont.truetype(os.path.join(FT, "inter-latin-800-normal.ttf"), t)


def linhas_da_frase(frase, aspas):
    """'ELE É MUITO *MALA*' → [[('“ELE', False), ('É', False), ...], ...] (quebra em | ou ao meio)."""
    if "|" in frase:
        partes = frase.split("|")
    else:
        ws = frase.split()
        if len(ws) <= 2:
            partes = [frase]
        else:
            # quebra pra deixar a 2ª linha com a palavra-chave e as linhas parecidas
            corte = max(1, len(ws) - (2 if len(ws) >= 4 else 1))
            partes = [" ".join(ws[:corte]), " ".join(ws[corte:])]
    out = []
    for i, p in enumerate(partes):
        p = p.strip()
        if aspas and i == 0:
            p = "“" + p
        if aspas and i == len(partes) - 1:
            p = p + "”"
        toks = []
        for m in re.finditer(r"(\S*\*[^*]+\*\S*|\S+)", p):
            t = m.group(0)
            toks.append((t.replace("*", ""), "*" in t))
        out.append(toks)
    return out


def escreve_bloco(img, linhas, x, y, larg, tam_max, al="ma"):
    """Escreve as linhas com contorno e sombra, cabendo em `larg` e centradas pela tinta (não pela caixa da fonte)
    em x. Devolve (altura usada, x0 e x1 da linha mais larga)."""
    d = ImageDraw.Draw(img, "RGBA")
    yy, xmin, xmax = y, 1e9, -1e9
    for toks in linhas:
        txt = " ".join(t for t, _ in toks)
        tam = tam_max
        while True:
            f = fonte(tam)
            sw = max(3, tam // 34)
            bb = d.textbbox((0, 0), txt, font=f, stroke_width=sw)
            if bb[2] - bb[0] <= larg or tam < 40:
                break
            tam -= 6
        w = bb[2] - bb[0]
        x0 = (x - w / 2 if al == "ma" else x) - bb[0]
        xmin, xmax = min(xmin, x0 + bb[0]), max(xmax, x0 + bb[2])
        esp = f.getlength(" ")
        xt = x0
        for t, dest in toks:
            for dx, dy, a in ((6, 9, 170), (3, 4, 120)):
                d.text((xt + dx, yy + dy), t, font=f, fill=(0, 0, 0, a))
            d.text((xt, yy), t, font=f, fill=LIMA if dest else BRANCO, stroke_width=sw, stroke_fill=(12, 13, 15))
            xt += f.getlength(t) + esp
        yy += int(tam * 0.98)
    return yy - y, xmin, xmax


def titulo_ao_lado_do_logo(img, txt, x_logo, y_logo, tam_logo, tam=96):
    """A mesma linha de topo do vídeo: logo + título à direita, centrado na altura do logo (sem lima: o 10% é da frase)."""
    d = ImageDraw.Draw(img, "RGBA")
    x = x_logo + tam_logo + 26
    txt = txt.replace("*", "")
    while tam > 40 and fonte(tam).getlength(txt) > img.width - x - 40:
        tam -= 4
    f = fonte(tam)
    d.text((x, y_logo + tam_logo / 2), txt, font=f, fill=BRANCO, anchor="lm", stroke_width=max(3, tam // 24), stroke_fill=(12, 13, 15))


def tag(img, txt, x, y, tam=38, al="ma"):
    d = ImageDraw.Draw(img, "RGBA")
    f = inter(tam)
    w = f.getlength(txt)
    x0 = x - w / 2 if al == "ma" else x
    d.rounded_rectangle((x0 - 22, y - 12, x0 + w + 22, y + tam + 16), radius=10, fill=GRAFITE_ESC + (230,), outline=SALVIA + (120,), width=2)
    d.text((x0, y), txt, font=f, fill=SALVIA)


def recorte(quadro, cx, cy, alt_cabeca, W, H, cab_saida, cy_saida):
    """Recorta o quadro pra a cabeça ficar com `cab_saida` px de altura e o rosto em (W/2, cy_saida)."""
    s = cab_saida / alt_cabeca
    w, h = W / s, H / s
    x0 = min(max(0, cx - w / 2), quadro.width - w)
    y0 = min(max(0, cy - cy_saida / s), quadro.height - h)
    if w > quadro.width or h > quadro.height:  # quadro pequeno: encolhe o zoom
        s = max(W / quadro.width, H / quadro.height)
        w, h = W / s, H / s
        x0, y0 = min(max(0, cx - w / 2), quadro.width - w), min(max(0, cy - cy_saida / s), quadro.height - h)
    im = quadro.crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize((W, H), Image.LANCZOS)
    return im.filter(ImageFilter.UnsharpMask(radius=2.2, percent=70, threshold=2))


def gradiente(img, y0, y1, cor, a0=0, a1=235, vertical=True):
    d = ImageDraw.Draw(img, "RGBA")
    n = y1 - y0
    for i in range(n):
        a = int(a0 + (a1 - a0) * (i / n) ** 1.4)
        if vertical:
            d.line((0, y0 + i, img.width, y0 + i), fill=cor + (a,))
        else:
            d.line((y0 + i, 0, y0 + i, img.height), fill=cor + (a,))


def logo(img, tam, x, y):
    lg = Image.open(os.path.join(M, "logo.png")).convert("RGBA").resize((tam, tam), Image.LANCZOS)
    img.paste(lg, (x, y), lg)


LOGO_V = (40, 150, 130)  # o mesmo lugar e tamanho do logo no vídeo (motor/montar.py, LOGO)


def vertical(quadro, rosto, linhas, txt_tag, titulo=""):
    cx, cy, alt = rosto
    v = recorte(quadro, cx, cy, alt, 1080, 1920, 640, 640).convert("RGB")
    gradiente(v, 0, 330, GRAFITE_ESC, 150, 0)  # topo escurecido pro título ler
    gradiente(v, 980, 1920, GRAFITE_ESC, 0, 245)
    logo(v, LOGO_V[2], LOGO_V[0], LOGO_V[1])
    if titulo:
        titulo_ao_lado_do_logo(v, titulo, *LOGO_V)
    d = ImageDraw.Draw(v, "RGBA")
    y = 1110
    if txt_tag:
        tag(v, txt_tag, 540, y - 90)
    h, _, _ = escreve_bloco(v, linhas, 540, y, 980, 250)
    d.rectangle((390, y + h + 26, 690, y + h + 36), fill=LIMA)  # filete lima sob a frase, no centro
    return v


def youtube(quadro, rosto, linhas, txt_tag):
    cx, cy, alt = rosto
    fundo = Image.open(os.path.join(M, "amostras", "cetim_limpo_2.jpg")).convert("RGB").resize((1280, 2276)).crop((0, 700, 1280, 1420))
    foto = recorte(quadro, cx, cy, alt, 700, 720, 330, 300).convert("RGBA")
    # funde a borda esquerda da foto no grafite
    mask = Image.new("L", foto.size, 255)
    dm = ImageDraw.Draw(mask)
    for i in range(220):
        dm.line((i, 0, i, 720), fill=int(255 * (i / 220) ** 1.2))
    fundo.paste(foto, (580, 0), mask)
    logo(fundo, 96, 34, 30)
    if txt_tag:
        tag(fundo, txt_tag, 150, 52, tam=26, al="la")
    # bloco de frase à esquerda, centrado na vertical
    tam = 150
    blk = Image.new("RGBA", (1280, 720))
    h, _, _ = escreve_bloco(blk, linhas, 330, 0, 600, tam)
    off = max(150, (720 - h) // 2 + 30)
    fundo.paste(blk, (0, off), blk)
    d = ImageDraw.Draw(fundo, "RGBA")
    d.rectangle((200, off + h + 20, 460, off + h + 30), fill=LIMA)  # centrado na coluna do texto (x = 330)
    return fundo


def folha_feed(v, y, dst):
    """Como a capa aparece pequena: vertical a 320 e 160 px de largura, YouTube a 320 e 160."""
    f = Image.new("RGB", (320 + 160 + 360 + 200 + 50, 600), (15, 15, 15))
    f.paste(v.resize((320, 569), Image.LANCZOS), (10, 10))
    f.paste(v.resize((160, 284), Image.LANCZOS), (340, 10))
    f.paste(y.resize((320, 180), Image.LANCZOS), (520, 10))
    f.paste(y.resize((160, 90), Image.LANCZOS), (860, 10))
    f.save(dst, quality=88)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quadro", required=True)
    ap.add_argument("--rosto", required=True, help="x,y,altura_da_cabeça em px do quadro")
    ap.add_argument("--frase", required=True)
    ap.add_argument("--aspas", action="store_true")
    ap.add_argument("--tag", default="")
    ap.add_argument("--titulo", default="", help="o título do topo do vídeo (vai ao lado do logo, como no vídeo)")
    ap.add_argument("--saida", required=True)
    a = ap.parse_args()
    q = Image.open(a.quadro).convert("RGB")
    rosto = [float(x) for x in a.rosto.split(",")]
    linhas = linhas_da_frase(a.frase, a.aspas)
    os.makedirs(os.path.dirname(os.path.abspath(a.saida)), exist_ok=True)
    v = vertical(q, rosto, linhas, a.tag, a.titulo)
    y = youtube(q, rosto, linhas, a.tag)
    v.save(a.saida + "-vertical-1080x1920.jpg", quality=92)
    y.save(a.saida + "-youtube-1280x720.jpg", quality=92)
    folha_feed(v, y, a.saida + "-feed.jpg")
    print("capa:", a.saida + "-vertical-1080x1920.jpg", "·", a.saida + "-youtube-1280x720.jpg")


if __name__ == "__main__":
    main()
