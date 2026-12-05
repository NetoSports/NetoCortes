"""Ícone da NETO SPORTS (o "N" de 4 lâminas) redesenhado em vetor a partir da arte original (quadro 1254x1254),
e as versões estilizadas na paleta da loja. Rode: py marca/neto-sports/logo/icone.py
Saídas aqui na pasta: icone-marfim.png (N navy em placa marfim), icone-navy.png (N marfim em placa navy com cetim),
n-marfim.png / n-navy.png (só o N, fundo transparente), logo-empilhado-marfim.png / -navy.png (N + NETO SPORTS)."""
import os

from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
NAVY, NAVY_ESC, MARFIM, BRANCO = (22, 26, 53), (14, 17, 36), (201, 198, 214), (245, 244, 250)  # Abyss Indigo, índigo escuro, Silver Lilac, branco
# geometria em coordenadas da arte original (1254x1254); ("r", x, y) = canto arredondado (raio 30)
PECAS = [
    [(465, 538), (362, 633), (362, 952), (465, 876)],                                  # lâmina esquerda
    [("r", 467, 396), (763, 619), (763, 737), (467, 515)],                             # diagonal de cima
    [(493, 571), (782, 790), ("r", 782, 908), (493, 690)],                             # diagonal de baixo
    [(792, 381), (894, 305), (894, 640), (792, 738)],                                  # lâmina direita
]
CX, CY, ALT = 628, 628.5, 647  # centro e altura do desenho


def _arredonda(pts, raio=30, passos=10):
    out = []
    n = len(pts)
    for i, p in enumerate(pts):
        if p[0] != "r":
            out.append(p); continue
        c = (p[1], p[2]); a = pts[i - 1]; b = pts[(i + 1) % n]
        a = (a[-2], a[-1]); b = (b[-2], b[-1])
        import math
        va = (a[0] - c[0], a[1] - c[1]); vb = (b[0] - c[0], b[1] - c[1])
        la, lb = math.hypot(*va), math.hypot(*vb)
        ua, ub = (va[0] / la, va[1] / la), (vb[0] / lb, vb[1] / lb)
        ang = math.acos(ua[0] * ub[0] + ua[1] * ub[1])
        d = raio / math.tan(ang / 2)
        p0 = (c[0] + ua[0] * d, c[1] + ua[1] * d); p1 = (c[0] + ub[0] * d, c[1] + ub[1] * d)
        for k in range(passos + 1):  # bezier quadrática com o canto como controle
            t = k / passos
            out.append(((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * c[0] + t * t * p1[0],
                        (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * c[1] + t * t * p1[1]))
    return out


def desenha_n(lado, cor, altura_rel=.62, fundo=(0, 0, 0, 0)):
    """N centralizado num quadrado de `lado` px, ocupando `altura_rel` da altura."""
    k = 4; L = lado * k
    im = Image.new("RGBA", (L, L), fundo)
    d = ImageDraw.Draw(im)
    esc = L * altura_rel / ALT
    for peca in PECAS:
        pts = _arredonda(peca)
        d.polygon([((x - CX) * esc + L / 2, (y - CY) * esc + L / 2) for x, y in pts], fill=cor)
    return im.resize((lado, lado), Image.LANCZOS)


def placa(lado, cor, raio_rel=.22, textura=None):
    k = 4; L = lado * k
    mask = Image.new("L", (L, L), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, L - 1, L - 1), radius=int(L * raio_rel), fill=255)
    mask = mask.resize((lado, lado), Image.LANCZOS)
    base = Image.new("RGBA", (lado, lado), cor + (255,))
    if textura:
        t = Image.open(textura).convert("RGB")
        s = max(lado / t.width, lado / t.height) * 1.6
        t = t.resize((int(t.width * s), int(t.height * s)), Image.LANCZOS)
        x, y = (t.width - lado) // 2, (t.height - lado) // 3
        base = t.crop((x, y, x + lado, y + lado)).convert("RGBA")
    base.putalpha(mask)
    return base


def recolore(im, cor):
    im = im.convert("RGBA")
    a = im.getchannel("A")
    out = Image.new("RGBA", im.size, cor + (255,)); out.putalpha(a)
    return out


if __name__ == "__main__":
    LADO = 1024
    amostra = os.path.join(AQUI, "..", "amostras", "cetim_limpo_2.jpg")
    # 1) N navy em placa marfim
    p = placa(LADO, MARFIM); p.alpha_composite(desenha_n(LADO, NAVY)); p.save(os.path.join(AQUI, "icone-marfim.png"))
    # 2) N marfim em placa navy com o cetim da marca
    p = placa(LADO, NAVY, textura=amostra if os.path.exists(amostra) else None)
    p.alpha_composite(desenha_n(LADO, MARFIM)); p.save(os.path.join(AQUI, "icone-navy.png"))
    # 3) só o N
    desenha_n(LADO, MARFIM, .9).save(os.path.join(AQUI, "n-marfim.png"))
    desenha_n(LADO, NAVY, .9).save(os.path.join(AQUI, "n-navy.png"))
    # 4) logo empilhado: N + NETO SPORTS (palavra do site, recolorida)
    palavra = os.path.join(AQUI, "neto-sports-palavra.png")
    if os.path.exists(palavra):
        w = Image.open(palavra).convert("RGBA"); w = w.crop(w.getchannel("A").getbbox())
        for nome, cor in (("marfim", BRANCO), ("navy", NAVY)):
            W = 1200; ww = recolore(w, cor).resize((W, int(W * w.height / w.width)), Image.LANCZOS)
            n = desenha_n(700, cor, .98); n = n.crop(n.getchannel("A").getbbox())
            H = n.height + 90 + ww.height
            out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            out.alpha_composite(n, ((W - n.width) // 2, 0)); out.alpha_composite(ww, (0, n.height + 90))
            out.save(os.path.join(AQUI, f"logo-empilhado-{nome}.png"))
    print("ícones prontos em", AQUI)
