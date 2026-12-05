"""Monta os cortes do cortes.json: vertical (Shorts, Reels, TikTok) e/ou horizontal (YouTube).

A linha do tempo de um corte:

    [QUADRO]   opcional: um quadro parado, escurecido, com o gancho grande (e narrado, se tiver voz)
    [FLASH]    opcional: 1 a 3 s do auge do corte, mostrados antes, com o gancho por cima ("olha o que vem")
    MOMENTO    o trecho, com as pausas cortadas, legenda palavra por palavra, zooms, selos, título e barra
    [CARTÃO]   opcional: cartão final "SE INSCREVE" (o padrão é a chamada sobreposta, que não alonga o vídeo)

Campos de um corte (tempos da live: 90, "1:30" ou "1:02:03.5"):
    nome, de, ate                      obrigatórios (ou "trechos" no lugar de de/ate)
    trechos       [["0:10:00", "0:12:30", "O começo"], ...]  corte longo: vários trechos em sequência, com capítulos
    gancho        "ELE NÃO *ACREDITOU*"   *palavra* na cor de destaque; | quebra a linha
    gancho_y      altura do gancho (px) quando o padrão do enquadramento cobre o rosto
    abertura      flash | quadro | direto (padrão: flash se houver "flash", senão direto)
    flash         ["1:02:40", "1:02:42.5"]  o auge que abre o vídeo
    titulo        fica no alto durante o corte (vertical)
    formato       vertical | horizontal | os-dois
    enquadrar     faixa | cheio | dividido  (dividido = câmera em cima, jogo embaixo)
    centro        0 a 1, onde fica o recorte no "cheio" e no jogo do "dividido"
    planos        [["0:00", "0:10.4", 540], ...]  no "cheio": x do rosto (px, quadro 1920) em cada trecho da live
    aperto        no "cheio": 1 = recorte 608x1080; 1.2 fecha mais o close (amplia)
    altura        no "cheio" com aperto: 0 a 1, faixa vertical do recorte (0 = topo)
    camera        [x, y, largura, altura] da câmera do streamer na tela (0 a 1), pro "dividido"
    legenda       destaque | palavra | caixa | classica | nenhuma
    tirar_pausas  true: corta silêncios maiores que 0,6 s (padrão true)
    remover       [["1:02:20", "1:02:24"]]  trechos que saem
    zoom          ["1:02:31"]  zoom de impacto nesses segundos
    selos         [["1:02:12", "1:02:16", "GOL DO PALMEIRAS"]]
    bipar         true: bipa palavrão (bom pra monetizar)
    chamada       sobreposta | cartao | nenhuma
    narrar        true: narra o gancho no modo quadro (precisa da chave do ElevenLabs no .env)
"""
import hashlib
import json
import os
import re
import urllib.request

from . import sons, transcrever, util

FPS = 30
PALAVROES = ["caralho", "porra", "puta", "merda", "foda", "foder", "fodeu", "fdp", "pqp", "cacete", "buceta",
             "arrombado", "desgraçado", "cu", "bosta", "vsf", "vtnc", "otário", "otario", "piranha"]

LAYOUT = {
    "faixa": dict(W=1080, H=1920, leg_y=1400, tit_y=470, gan_y=430, gan_y_quadro=960, selo=(40, 676),
                  marca=(1050, 1300), cta_y=1700, faixa=(656, 608)),
    "cheio": dict(W=1080, H=1920, leg_y=1310, tit_y=290, gan_y=520, gan_y_quadro=960, selo=(50, 470),
                  marca=(1040, 1640), cta_y=1640),
    "dividido": dict(W=1080, H=1920, leg_y=772, tit_y=None, gan_y=772, gan_y_quadro=960, selo=(40, 820),
                     marca=(1040, 1880), cta_y=1640),
    "horizontal": dict(W=1920, H=1080, leg_y=905, tit_y=None, gan_y=170, gan_y_quadro=540, selo=(60, 60),
                       marca=(1880, 1050), cta_y=150),
}

LOGO = (40, 150, 130)  # logo do canal no vertical (x, y do topo, largura): o título fica ao lado dele
APERTA = 0.9  # chamada sobreposta: segundos até o botão "SE INSCREVE" ser apertado (vira INSCRITO, com clique)

ESTILOS_LEGENDA = {
    # fonte, tamanho vertical, tamanho horizontal, palavras por grupo, máx. letras por linha
    "destaque": ("League Gothic", 120, 100, 3, 17),
    "palavra": ("Anton", 140, 118, 1, 14),
    "caixa": ("Montserrat Black", 74, 64, 3, 18),
    "classica": ("Montserrat ExtraBold", 62, 54, 7, 30),
}


# ---------------------------------------------------------------- texto e cores

def cor_ass(hexa, alfa="00"):
    h = hexa.lstrip("#")
    return f"&H{alfa}{h[4:6]}{h[2:4]}{h[0:2]}".upper()


def esc(t):
    return str(t).replace("\\", "").replace("{", "(").replace("}", ")")


def marcacao(t, cor):
    t = esc(t).replace("|", "\\N")
    return re.sub(r"\*([^*]+)\*", lambda m: "{\\c" + cor + "&}" + m.group(1) + "{\\c&HFFFFFF&}", t)


def limpa(t):
    return re.sub(r"\s+", " ", str(t).replace("*", "").replace("|", " ")).strip()


def t_ass(t):
    t = max(0.0, t)
    h, r = divmod(t, 3600)
    m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def t_srt(t):
    t = max(0.0, t)
    h, r = divmod(t, 3600)
    m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int((s % 1) * 1000):03d}"


def eh_palavrao(w):
    n = re.sub(r"[^\wÀ-ÿ]", "", w.lower())
    return n in PALAVROES or n.startswith(("caralh", "porr", "fod", "put"))


def palavra_legenda(w, bipar):
    w = w.strip().strip("\"“”'‘’()[]")
    w = re.sub(r"[.,;:…]+$", "", w)
    if bipar and eh_palavrao(w):
        w = w[0] + "*" * max(2, len(w) - 1)
    return w.upper()


def corrige(ws, cor):
    if not cor:
        return ws
    norm = lambda s: re.sub(r"[^\wÀ-ÿ]+", "", s.lower())  # noqa: E731
    regras = sorted(((k.split(), v) for k, v in cor.items()), key=lambda r: -len(r[0]))
    out, i = [], 0
    while i < len(ws):
        for ks, v in regras:
            n = len(ks)
            if i + n <= len(ws) and all(norm(ws[i + j][2]) == norm(ks[j]) for j in range(n)):
                ult = ws[i + n - 1][2]
                pont = ult[-1] if ult[-1:] in ".,?!" else ""
                if v:
                    out.append([ws[i][0], ws[i + n - 1][1], v + pont])
                i += n
                break
        else:
            out.append(ws[i])
            i += 1
    return out


def grupos(ws, por_grupo, maxc):
    out, g = [], []
    for a, b, t in ws:
        if not t:
            continue
        largura = sum(len(x[2]) + 1 for x in g) + len(t)
        if g and (len(g) >= por_grupo or a - g[-1][1] > 0.5 or largura > maxc):
            out.append(g)
            g = []
        g.append([a, b, t])
        if por_grupo > 1 and t[-1:] in ".?!":
            out.append(g)
            g = []
    if g:
        out.append(g)
    return out


# ---------------------------------------------------------------- linha do tempo

def segmentos(de, ate, ws, tirar_pausas, remover):
    """Trechos da live que ficam no momento, já sem as pausas e os pedaços removidos."""
    keep = [[de, ate]]
    cortes = [[util.seg(a), util.seg(b)] for a, b in remover]
    if tirar_pausas and ws:
        ult = de
        for a, b, _ in ws:
            if a - ult > 0.6:
                cortes.append([ult + 0.15, a - 0.12])
            ult = max(ult, b)
        if ate - ult > 0.9:
            cortes.append([ult + 0.3, ate])
    for c0, c1 in sorted(cortes):
        novo = []
        for k0, k1 in keep:
            if c1 <= k0 or c0 >= k1:
                novo.append([k0, k1])
                continue
            if c0 > k0:
                novo.append([k0, c0])
            if c1 < k1:
                novo.append([c1, k1])
        keep = novo
    return [[round(a, 3), round(b, 3)] for a, b in keep if b - a >= 0.25]


class Mapa:
    """Converte tempo da live -> tempo do corte pronto."""

    def __init__(self, segs, inicio):
        self.partes = []
        t = inicio
        for a, b in segs:
            self.partes.append((a, b, t))
            t += b - a
        self.fim = t

    def __call__(self, x):
        for a, b, t in self.partes:
            if a <= x <= b:
                return t + (x - a)
        return None

    def perto(self, x):
        """Como __call__, mas um tempo que caiu num pedaço cortado vai pro começo do próximo trecho."""
        for a, b, t in self.partes:
            if x <= b:
                return t + max(0.0, x - a)
        return self.fim


# ---------------------------------------------------------------- voz do gancho (opcional)

def voz(texto, P):
    e = util.env()
    chave, vid = e.get("ELEVENLABS_API_KEY"), e.get("ELEVENLABS_VOZ")
    if not chave or not vid:
        print("  (sem ELEVENLABS_API_KEY/ELEVENLABS_VOZ no .env: gancho sem narração)")
        return None
    d = os.path.join(util.RAIZ, "cache", "voz")
    os.makedirs(d, exist_ok=True)
    vel = float(e.get("ELEVENLABS_VELOCIDADE") or 1.05)
    p = os.path.join(d, hashlib.md5(f"{vid}|{vel}|{texto}".encode()).hexdigest()[:16] + ".mp3")
    if os.path.isfile(p) and os.path.getsize(p) > 1000:
        return p
    corpo = json.dumps({"text": texto, "model_id": e.get("ELEVENLABS_MODELO") or "eleven_multilingual_v2",
                        "voice_settings": {"stability": 0.45, "similarity_boost": 0.8, "style": 0.3, "speed": vel}})
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{vid}?output_format=mp3_44100_128",
                                 data=corpo.encode(), method="POST",
                                 headers={"xi-api-key": chave, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            open(p, "wb").write(r.read())
    except Exception as ex:  # noqa: BLE001
        print(f"  (a narração falhou: {ex}; segue sem voz)")
        return None
    from . import custos
    custos.registrar(P, {"tipo": "elevenlabs", "descricao": "gancho narrado", "caracteres": len(texto),
                         "usd": round(custos.usd_elevenlabs(len(texto)), 4)})
    return p


# ---------------------------------------------------------------- legenda e grafismos (ASS)

def gera_ass(arq, lay, can, c, est, partes, ws_out, selos_out, ocultar_out):
    W, H = lay["W"], lay["H"]
    hor = W > H
    vg = cor_ass(can.get("destaque") or "#7CFF5B")
    verm = cor_ass(can.get("alerta") or "#E53935")
    Hq, Lf, Lm, D = partes["quadro"], partes["flash"], partes["momento"], partes["cartao"]
    m0, m1 = Hq + Lf, Hq + Lf + Lm
    total = m1 + D
    G = "League Gothic"
    fonte_leg, tam_v, tam_h, _, _ = ESTILOS_LEGENDA.get(est, ESTILOS_LEGENDA["destaque"])
    tam = tam_h if hor else tam_v
    caixa = est == "caixa"
    base_pal = (can.get("paleta") or {}).get("base")  # caixa do gancho na cor-base da marca (senão, preta)
    caixa_gan = cor_ass(base_pal, "18") if base_pal else "&H28000000"
    estilos = [
        f"Leg,{fonte_leg},{tam},&H00FFFFFF,&H00FFFFFF,{'&H00101010' if caixa else '&H00000000'},&H90000000,0,0,0,0,100,100,"
        f"{1 if est != 'classica' else 0},0,{3 if caixa else 1},{14 if caixa else (5 if est == 'classica' else 7)},"
        f"{0 if caixa else 3},5,40,40,0,1",
        f"Tit,{G},{96},&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,0,0,0,0,100,100,1,0,1,6,3,5,60,60,0,1",
        f"Gan,{G},{150 if not hor else 128},&H00FFFFFF,&H00FFFFFF,&H00000000,&HA0000000,0,0,0,0,100,100,1,0,1,9,4,5,60,60,0,1",
        f"GanBox,{G},{132 if not hor else 112},&H00FFFFFF,&H00FFFFFF,{caixa_gan},&H00000000,0,0,0,0,100,100,1,0,3,22,0,5,60,60,0,1",
        f"Selo,{G},62,&H00101010,&H00101010,{vg},&H00000000,0,0,0,0,100,100,2,0,3,12,0,7,0,0,0,1",
        f"Tag,{G},54,&H00101010,&H00101010,{vg},&H00000000,0,0,0,0,100,100,3,0,3,12,0,5,0,0,0,1",
        f"Marca,Inter ExtraBold,30,&H50FFFFFF,&H50FFFFFF,&H90000000,&H00000000,0,0,0,0,100,100,0,0,1,2,0,3,0,0,0,1",
        f"Cta,Inter ExtraBold,44,&H00FFFFFF,&H00FFFFFF,{verm},&H00000000,0,0,0,0,100,100,1,0,3,20,0,5,0,0,0,1",
        f"Cta1,{G},{200 if not hor else 170},{vg},{vg},&H00000000,&H90000000,0,0,0,0,100,100,2,0,1,9,4,5,0,0,0,1",
        f"Cta2,{G},{120 if not hor else 100},&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,0,0,0,0,100,100,1,0,1,7,3,5,0,0,0,1",
        f"Btn,Inter ExtraBold,60,&H00FFFFFF,&H00FFFFFF,{verm},&H00000000,0,0,0,0,100,100,1,0,3,26,0,5,0,0,0,1",
        f"Btn2,Inter ExtraBold,60,&H00FFFFFF,&H00FFFFFF,&H00505050,&H00000000,0,0,0,0,100,100,1,0,3,26,0,5,0,0,0,1",
        f"Draw,Inter ExtraBold,20,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1",
    ]
    ev = []

    def e(t0, t1, estilo, txt, camada=1):
        if t1 - t0 > 0.01:
            ev.append(f"Dialogue: {camada},{t_ass(t0)},{t_ass(t1)},{estilo},,0,0,0,,{txt}")

    def ret(t0, t1, x, y, w, h, cor, alfa="00", extra="", camada=0):
        e(t0, t1, "Draw", f"{{\\an7\\pos({x},{y})\\p1\\bord0\\shad0\\c{cor}&\\alpha&H{alfa}&{extra}}}"
                          f"m 0 0 l {w} 0 {w} {h} 0 {h}{{\\p0}}", camada)

    pop = "\\fscx55\\fscy55\\t(0,170,\\fscx106\\fscy106)\\t(170,260,\\fscx100\\fscy100)"
    gancho = c.get("gancho") or ""
    # ---- gancho
    if gancho and Hq:
        ret(0, Hq, 0, 0, W, H, "&H000000", "50", "\\fad(0,120)", 3)
        linhas = gancho.count("|") + 1
        tag_y = int(lay["gan_y_quadro"] - linhas * 150 * 0.55 - 80)
        e(0, Hq, "Tag", f"{{\\an5\\pos({W // 2},{tag_y})\\fad(80,120)}}{esc(can['nome'])}", 4)
        e(0, Hq, "Gan", f"{{\\an5\\pos({W // 2},{lay['gan_y_quadro']})\\fad(0,120){pop}}}{marcacao(gancho, vg)}", 4)
    fim_gancho = m0 if Lf else (Hq if Hq else min(m1, m0 + 2.8))
    if gancho and not Hq:
        e(0, fim_gancho, "GanBox", f"{{\\an5\\pos({W // 2},{int(c.get('gancho_y', lay['gan_y']))})\\fad(0,150){pop}}}"
                                   f"{marcacao(gancho, vg)}", 4)
    if Lf:
        # "volta" do flash pro começo: um piscar branco
        ret(m0 - 0.05, m0 + 0.12, 0, 0, W, H, "&HFFFFFF", "30", "\\fad(0,110)", 5)
    # ---- faixa: filetes na cor de destaque
    if lay.get("faixa"):
        fy, fh = lay["faixa"]
        ret(0, m1, 0, fy - 6, W, 6, vg)
        ret(0, m1, 0, fy + fh, W, 6, vg)
    if c.get("enquadrar") == "dividido" and not hor:
        ret(0, m1, 0, 765, W, 6, vg)
    # ---- título (vertical)
    tit = c.get("titulo")
    tem_logo = bool(can.get("logo")) and os.path.isfile(os.path.join(util.RAIZ, can["logo"])) \
        and not hor and c.get("enquadrar") in ("faixa", "cheio")
    if lay["tit_y"] and tit and tem_logo:
        # título na mesma linha do logo, à direita dele, centrado na altura do logo
        x_t, y_t = LOGO[0] + LOGO[2] + 26, LOGO[1] + LOGO[2] // 2
        tam_t = 96
        try:
            from PIL import ImageFont
            ft = ImageFont.truetype(os.path.join(util.pasta_fontes(), "league-gothic-latin-400-normal.ttf"), 96)
            larg = ft.getlength(limpa(tit)) + 12
            tam_t = min(96, int(96 * (W - x_t - 40) / larg)) if larg > W - x_t - 40 else 96
        except Exception:  # noqa: BLE001  (sem PIL: fica no tamanho padrão)
            pass
        e(fim_gancho, m1, "Tit", f"{{\\an4\\pos({x_t},{y_t})\\fs{tam_t}\\fad(150,0)}}{marcacao(tit, vg)}")
    elif lay["tit_y"] and tit:
        e(fim_gancho, m1, "Tit", f"{{\\an5\\pos({W // 2},{lay['tit_y']})\\fad(150,0)}}{marcacao(tit, vg)}")
    # ---- marca e barra de progresso (o vídeo inteiro)
    mx, my = lay["marca"]
    modo = c.get("chamada", can.get("chamada_modo", "sobreposta"))
    t_cta = m1 - 2.6 if (modo == "sobreposta" and Lm > 8) else total
    if hor:
        e(0, total, "Marca", f"{{\\an3\\pos({mx},{my})\\1a&HA0&\\3a&HD8&}}{esc(can.get('arroba', ''))}")
    else:  # vertical: centralizado, bem transparente (marca d'água); sai quando a chamada entra
        e(0, t_cta, "Marca", f"{{\\an2\\pos({W // 2},{my})\\1a&HA8&\\3a&HE0&\\4a&HFF&}}{esc(can.get('arroba', ''))}")
    by, bh = (H - 12, 12) if hor else (0, 12)
    ret(0, total, 0, by, W, bh, "&H000000", "80")
    ms = int(total * 1000)
    e(0, total, "Draw", f"{{\\an7\\pos(0,{by})\\p1\\bord0\\shad0\\c{vg}&\\clip(0,{by},1,{by + bh})"
                        f"\\t(0,{ms},\\clip(0,{by},{W},{by + bh}))}}m 0 0 l {W} 0 {W} {bh} 0 {bh}{{\\p0}}", 1)
    # ---- legenda
    if est != "nenhuma":
        _, _, _, por, maxc = ESTILOS_LEGENDA.get(est, ESTILOS_LEGENDA["destaque"])
        if hor:
            maxc = int(maxc * 1.7)
        gr = grupos(ws_out, por, maxc)
        for gi, g in enumerate(gr):
            prox = gr[gi + 1][0][0] if gi + 1 < len(gr) else 1e9
            fim_g = min(g[-1][1] + 0.4, prox)
            for j, (a, b, _) in enumerate(g):
                if any(o0 <= a < o1 for o0, o1 in ocultar_out):
                    continue
                if gancho and not Hq and lay["gan_y"] == lay["leg_y"] and a < fim_gancho:
                    continue
                f = g[j + 1][0] if j + 1 < len(g) else fim_g
                if est == "classica":
                    txt = " ".join(esc(t) for _, _, t in g)
                    if j:
                        continue
                    f = fim_g
                    e(max(m0, a), min(m1, f), "Leg", f"{{\\an5\\pos({W // 2},{lay['leg_y']})}}{txt}", 2)
                    continue
                pedacos = []
                for k, (_, _, t) in enumerate(g):
                    if k == j:
                        pedacos.append("{\\c" + vg + "&\\fscx112\\fscy112}" + esc(t) + "{\\r}")
                    else:
                        pedacos.append(esc(t))
                pp = "\\fscx80\\fscy80\\t(0,90,\\fscx100\\fscy100)" if j == 0 else ""
                e(max(m0, a), min(m1, f), "Leg", f"{{\\an5\\pos({W // 2},{lay['leg_y']}){pp}}}" + " ".join(pedacos), 2)
    # ---- selos
    sx, sy = lay["selo"]
    for s0, s1, txt in selos_out:
        e(max(m0, s0), min(m1, s1), "Selo", f"{{\\an7\\move({sx - 70},{sy},{sx},{sy},0,160)\\fad(0,150)}}{esc(txt).upper()}", 3)
    # ---- chamada
    if modo == "sobreposta" and Lm > 8:
        # o botão aparece e, em APERTA s, é "apertado" (encolhe, fica cinza: INSCRITO) com o som de clique de mouse
        t0 = m1 - 2.6
        arroba = esc(can.get("arroba", ""))
        e(t0, t0 + APERTA, "Cta", f"{{\\an5\\pos({W // 2},{lay['cta_y']}){pop}}}{esc(can.get('texto_chamada', 'SE INSCREVE'))}  ▶  {arroba}", 4)
        e(t0 + APERTA, m1, "Cta", f"{{\\an5\\pos({W // 2},{lay['cta_y']})\\3c&H505050&\\fscx90\\fscy90"
                                  f"\\t(0,130,\\fscx100\\fscy100)}}INSCRITO  ✓  {arroba}", 4)
    if D:
        t0, t1 = m1, m1 + D
        ret(t0, t1, 0, 0, W, H, "&H000000", "38", "\\fad(180,0)", 3)
        cy = H // 2 - (250 if not hor else 170)
        e(t0, t1, "Cta1", f"{{\\an5\\pos({W // 2},{cy}){pop}}}{esc(can.get('texto_chamada', 'SE INSCREVE'))}", 4)
        e(t0 + 0.15, t1, "Cta2", f"{{\\an5\\pos({W // 2},{cy + 160}){pop}}}{esc(can['nome']).upper()}", 4)
        by2 = cy + 330
        aperta = min(1.45, D * 0.5)
        e(t0 + 0.4, t0 + aperta, "Btn", f"{{\\an5\\pos({W // 2},{by2}){pop}}}INSCREVER-SE", 4)
        e(t0 + aperta, t1, "Btn2", f"{{\\an5\\pos({W // 2},{by2})\\fscx92\\fscy92\\t(0,120,\\fscx100\\fscy100)}}INSCRITO", 4)
    with open(arq, "w", encoding="utf-8") as f:
        f.write("[Script Info]\nScriptType: v4.00+\nWrapStyle: 0\nScaledBorderAndShadow: yes\n"
                f"PlayResX: {W}\nPlayResY: {H}\n\n[V4+ Styles]\n"
                "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
                "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, "
                "MarginR, MarginV, Encoding\n" + "\n".join("Style: " + s for s in estilos) +
                "\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n" +
                "\n".join(ev) + "\n")


def gera_srt_youtube(arq, ws, offset=0.0):
    """Legenda pra subir no YouTube (busca e acessibilidade): texto como foi falado, com pontuação e nomes
    corrigidos (escreva os valores de "correcoes" com maiúsculas normais: "Cherki", "panelinha"), blocos de até
    2 linhas que quebram no fim da frase e nunca se sobrepõem."""
    blocos, g = [], []
    # palavra cortada pela borda do trecho (fim antes do início, ou presa no mesmo instante da seguinte) sai
    ws = [w for i, w in enumerate(ws) if w[1] > w[0] or (w[1] == w[0] and (i + 1 == len(ws) or ws[i + 1][0] > w[0]))]
    for w in ws:
        g.append(w)
        txt = " ".join(x[2] for x in g)
        if w[2][-1:] in ".?!" and len(txt) > 18 or len(txt) > 70:
            blocos.append(g)
            g = []
    if g:
        blocos.append(g)
    with open(arq, "w", encoding="utf-8") as f:
        for i, b in enumerate(blocos, 1):
            fim = b[-1][1] + 0.3
            if i < len(blocos):
                fim = min(fim, blocos[i][0][0] - 0.04)
            fim = max(fim, b[0][0] + 0.3)
            txt = " ".join(x[2] for x in b)
            if i == 1 or blocos[i - 2][-1][2][-1:] in ".?!":  # maiúscula só no começo de frase
                txt = txt[0].upper() + txt[1:]
            if len(txt) > 38:  # duas linhas equilibradas
                ws_ = txt.split()
                meio = min(range(1, len(ws_)), key=lambda k: abs(len(" ".join(ws_[:k])) - len(txt) / 2))
                txt = " ".join(ws_[:meio]) + "\n" + " ".join(ws_[meio:])
            f.write(f"{i}\n{t_srt(b[0][0] - offset)} --> {t_srt(fim - offset)}\n{txt}\n\n")


def gera_srt(arq, ws_out, offset=0.0):
    gr = grupos(ws_out, 7, 42)
    with open(arq, "w", encoding="utf-8") as f:
        for i, g in enumerate(gr, 1):
            f.write(f"{i}\n{t_srt(g[0][0] - offset)} --> {t_srt(g[-1][1] + 0.2 - offset)}\n"
                    f"{' '.join(t for _, _, t in g)}\n\n")


# ---------------------------------------------------------------- vídeo e som (FFmpeg)

def zoom_expr(zooms):
    T = f"(in/{FPS})"
    termos = []
    for tz in zooms:
        x = f"({T}-{tz:.3f})"
        termos.append(f"if(between({x},0,0.12),{x}/0.12,if(between({x},0.12,1.5),1,if(between({x},1.5,1.9),(1.9-{x})/0.4,0)))")
    return "1" if not termos else "1+0.16*min(1," + "+".join(termos) + ")"


def quadro(src, t, dst):
    util.roda(["-ss", f"{max(0.0, t):.3f}", "-i", src, "-frames:v", "1", "-update", "1", dst])


def montar_um(P, proj, cfg, c, formato, rascunho=False):
    can = util.canal(proj.get("canal"))
    src = util.fonte_video(P, proj)
    nome = c["nome"]
    # um corte é um trecho (de/ate) ou vários (trechos: [[de, ate, "capítulo"], ...]) pro corte longo
    trechos = [[util.seg(t[0]), util.seg(t[1]), (t[2] if len(t) > 2 else "")] for t in c.get("trechos") or []]         or [[util.seg(c["de"]), util.seg(c["ate"]), ""]]
    for a, b, _ in trechos:
        if b <= a + 1:
            util.falha(f"O corte {nome}: o fim precisa vir depois do começo ({util.hms(a)}).")
    de, ate = trechos[0][0], trechos[-1][1]
    trab = os.path.join(P, "_trab", nome)
    os.makedirs(trab, exist_ok=True)
    pega = lambda k, padrao=None: c.get(k, cfg.get(k, can.get(k, padrao)))  # noqa: E731
    enq = pega("enquadrar", "faixa")
    lay = dict(LAYOUT["horizontal" if formato == "horizontal" else enq if enq in LAYOUT else "faixa"])
    W, H = lay["W"], lay["H"]
    est = pega("legenda", "destaque")
    if formato == "horizontal" and est in ("palavra",):
        est = "destaque"
    bipar = bool(pega("bipar", False))

    ws_raw, segs, capitulos = [], [], []
    for a, b, cap in trechos:
        ws_t = corrige(transcrever.palavras(P, a, b), {**cfg.get("correcoes", {}), **c.get("correcoes", {})})
        sg = segmentos(a, b, ws_t, bool(pega("tirar_pausas", True)), c.get("remover", []))
        if sg:
            capitulos.append((sg[0][0], cap))
        ws_raw += ws_t
        segs += sg
    if not segs:
        util.falha(f"O corte {nome} ficou vazio depois de tirar as pausas.")

    # partes
    abertura = c.get("abertura") or ("flash" if c.get("flash") else "direto")
    gancho = c.get("gancho") or ""
    Hq, vq = 0.0, None
    if abertura == "quadro" and gancho:
        if pega("narrar", False):
            vq = voz(c.get("fala_gancho") or limpa(gancho).capitalize(), P)
        Hq = max(2.2, util.duracao(vq) + 0.4) if vq else 2.4
    flash = None
    if abertura == "flash" and c.get("flash"):
        fa, fb = util.seg(c["flash"][0]), util.seg(c["flash"][1])
        if fb - fa > 0.4:
            flash = [fa, min(fb, fa + 3.5)]
    Lf = (flash[1] - flash[0]) if flash else 0.0
    mapa = Mapa(segs, Hq + Lf)
    Lm = mapa.fim - Hq - Lf
    D = 3.0 if pega("chamada", "sobreposta") == "cartao" else 0.0
    total = Hq + Lf + Lm + D

    ws_out, ws_nat = [], []
    for a, b, t in ws_raw:
        oa = mapa(a)
        if oa is None:
            continue
        ob = mapa(b) or oa + min(0.6, b - a)
        txt = palavra_legenda(t, bipar)
        if txt:
            ws_out.append([oa, ob, txt])
            nat = t.strip()
            if bipar and eh_palavrao(nat):
                nat = nat[0] + "*" * max(2, len(re.sub(r"[^\wÀ-ÿ]", "", nat)) - 1) + (nat[-1] if nat[-1:] in ".,?!" else "")
            ws_nat.append([oa, ob, nat])
    selos = [[mapa.perto(util.seg(a)), mapa.perto(util.seg(b)), t] for a, b, t in c.get("selos", [])]
    ocultar = [[mapa.perto(util.seg(a)), mapa.perto(util.seg(b))] for a, b in c.get("ocultar_legenda", [])]
    zooms = [z for z in (mapa(util.seg(x)) for x in c.get("zoom", [])) if z is not None]
    if len(trechos) > 1:  # corte longo: um selo com o capítulo no começo de cada trecho
        selos += [[mapa.perto(t0), mapa.perto(t0) + 3.5, cap] for t0, cap in capitulos if cap]
    partes = {"quadro": Hq, "flash": Lf, "momento": Lm, "cartao": D}
    cc = dict(c, enquadrar=enq)
    ass = os.path.join(trab, f"legenda-{formato}.ass")
    gera_ass(ass, lay, can, cc, est, partes, ws_out, selos, ocultar)

    # ---- entradas
    ent, fg = [], []
    # cada bloco da live é uma entrada própria (o corte longo pula horas sem decodificar o meio)
    blocos = [[a, b] for a, b, _ in trechos]
    if flash and not any(a - 0.01 <= flash[0] and flash[1] <= b + 0.01 for a, b in blocos):
        blocos.append(list(flash))
    for a, b in blocos:
        ent += ["-ss", f"{max(0.0, a - 0.05):.3f}", "-t", f"{b - a + 0.6:.3f}", "-i", src]

    def bloco_de(a, b):
        for k, (x, y) in enumerate(blocos):
            if x - 0.01 <= a and b <= y + 0.01:
                return k, max(0.0, x - 0.05)
        util.falha("trecho fora dos blocos")
    tem_som = util.tem_audio(src)
    norm = f"scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,setsar=1,fps={FPS},format=yuv420p"
    afmt = "aformat=sample_rates=48000:channel_layouts=stereo"
    pecas = []  # (rótulo v, rótulo a)
    n_in = len(blocos)
    if Hq:
        pg = os.path.join(trab, "gancho.png")
        quadro(src, util.seg(c.get("gancho_quadro", segs[0][0] + 0.1)), pg)
        ent += ["-loop", "1", "-framerate", FPS, "-t", f"{Hq:.3f}", "-i", pg]
        fg.append(f"[{n_in}:v]{norm},trim=duration={Hq:.3f}[vq]")
        fg.append(f"aevalsrc=0:c=stereo:s=48000:d={Hq:.3f}[aq]")
        pecas.append(("[vq]", "[aq]"))
        n_in += 1
    lista = ([flash] if flash else []) + segs
    for k, (a, b) in enumerate(lista):
        bi, base = bloco_de(a, b)
        ra, rb = a - base, b - base
        fg.append(f"[{bi}:v]trim=start={ra:.3f}:end={rb:.3f},setpts=PTS-STARTPTS,{norm}[v{k}]")
        if tem_som:
            fade = f",afade=t=out:st={max(0, b - a - 0.25):.3f}:d=0.25" if (flash and k == 0) else ""
            fg.append(f"[{bi}:a]atrim=start={ra:.3f}:end={rb:.3f},asetpts=PTS-STARTPTS,{afmt}{fade}[a{k}]")
        else:
            fg.append(f"aevalsrc=0:c=stereo:s=48000:d={b - a:.3f}[a{k}]")
        pecas.append((f"[v{k}]", f"[a{k}]"))
    if D:
        pf = os.path.join(trab, "fim.png")
        quadro(src, segs[-1][1] - 0.1, pf)
        ent += ["-loop", "1", "-framerate", FPS, "-t", f"{D:.3f}", "-i", pf]
        fg.append(f"[{n_in}:v]{norm},trim=duration={D:.3f}[vd]")
        fg.append(f"aevalsrc=0:c=stereo:s=48000:d={D:.3f}[ad]")
        pecas.append(("[vd]", "[ad]"))
        n_in += 1
    fg.append("".join(v + a for v, a in pecas) + f"concat=n={len(pecas)}:v=1:a=1[base][acat]")

    # ---- enquadramento
    zp = f"zoompan=z='{zoom_expr(zooms)}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:fps={FPS}"
    cx = max(0.0, min(1.0, float(pega("centro", 0.5))))
    if formato == "horizontal":
        fg.append(f"[base]{zp}:s=1920x1080[v0]")
    elif enq == "cheio":
        # aperto > 1 fecha o close (recorta menos e amplia); altura (0 a 1) escolhe a faixa vertical do recorte
        ap = max(1.0, float(pega("aperto", 1.0)))
        cw, ch = int(608 / ap) // 2 * 2, int(1080 / ap) // 2 * 2
        cy = int((1080 - ch) * max(0.0, min(1.0, float(pega("altura", 0.5)))))
        x_exp = str(int((1920 - cw) * cx))
        if c.get("planos"):  # [[de, ate, x do rosto em px no quadro 1920]]: o recorte segue quem está na tela
            pedacos = ([(Hq, Hq + Lf, flash[0])] if flash else []) + [(t, t + (b - a), a) for a, b, t in mapa.partes]
            termos = []
            for o0, o1, s0 in pedacos:
                for pd, pa, px in c["planos"]:
                    a, b = max(s0, util.seg(pd)), min(s0 + (o1 - o0), util.seg(pa))
                    if b > a:
                        x0 = int(min(max(0, float(px) - cw / 2), 1920 - cw))
                        termos.append((o0 + a - s0, o0 + b - s0, x0))
            for a, b, x0 in reversed(termos):
                x_exp = f"if(between(t,{a:.3f},{b:.3f}),{x0},{x_exp})"
        fg.append(f"[base]crop={cw}:{ch}:'{x_exp}':{cy},scale=608:1080,{zp}:s=1080x1920[v1]")
        logo = os.path.join(util.RAIZ, can["logo"]) if can.get("logo") else None
        if logo and os.path.isfile(logo):
            ent += ["-i", logo]
            fg.append(f"[{n_in}:v]scale={LOGO[2]}:-1:flags=lanczos,format=rgba[lg]")
            n_in += 1
            fg.append(f"[v1][lg]overlay={LOGO[0]}:{LOGO[1]}[v0]")
        else:
            fg.append("[v1]null[v0]")
    elif enq == "dividido":
        cam = c.get("camera") or cfg.get("camera") or can.get("camera") or [0.0, 0.0, 0.3, 0.3]
        x, y, w, h = [float(v) for v in cam]
        cw, ch = max(32, int(1920 * w)), max(32, int(1080 * h))
        fg.append("[base]split=2[c1][c2]")
        fg.append(f"[c1]crop={cw}:{ch}:{int(1920 * x)}:{int(1080 * y)},scale=1080:768:force_original_aspect_ratio=increase,"
                  f"crop=1080:768[cam]")
        gw = int(1080 * 1080 / 1152)
        fg.append(f"[c2]crop={gw}:1080:{int((1920 - gw) * cx)}:0,{zp}:s=1080x1152[jogo]")
        fg.append("[cam][jogo]vstack=inputs=2[v0]")
    else:
        fy, fh = lay["faixa"]
        # canal com marca (canal.json "fundo": vídeo em loop da textura da marca, "logo": png no alto);
        # sem isso, o fundo é a própria live desfocada
        fundo = os.path.join(util.RAIZ, can["fundo"]) if can.get("fundo") else None
        logo = os.path.join(util.RAIZ, can["logo"]) if can.get("logo") else None
        if fundo and os.path.isfile(fundo):
            ent += ["-stream_loop", "-1", "-i", fundo]
            fg.append(f"[{n_in}:v]scale=1080:1920,fps={FPS},format=yuv420p,trim=duration={total:.3f},setpts=PTS-STARTPTS[bg]")
            n_in += 1
            fg.append(f"[base]{zp}:s=1080x{fh}[fg]")
        else:
            fg.append("[base]split=2[b1][b2]")
            fg.append("[b1]scale=270:480:force_original_aspect_ratio=increase,crop=270:480,gblur=sigma=8,"
                      "eq=brightness=-0.18:saturation=0.8,scale=1080:1920[bg]")
            fg.append(f"[b2]{zp}:s=1080x{fh}[fg]")
        if logo and os.path.isfile(logo):
            ent += ["-i", logo]
            fg.append(f"[{n_in}:v]scale={LOGO[2]}:-1:flags=lanczos,format=rgba[lg]")
            n_in += 1
            fg.append(f"[bg][lg]overlay={LOGO[0]}:{LOGO[1]}[bgl]")
            fg.append(f"[bgl][fg]overlay=0:{fy}[v0]")
        else:
            fg.append(f"[bg][fg]overlay=0:{fy}[v0]")
    fontes = os.path.relpath(util.pasta_fontes(), trab).replace("\\", "/")
    final_v = f"[v0]ass=legenda-{formato}.ass:fontsdir={fontes}"
    if rascunho:
        final_v += f",scale={W // 2}:{H // 2}"
    fg.append(final_v + "[v]")

    # ---- som: o trecho + bipe + efeitos + voz
    S = sons.garantir()
    a_base = "[acat]"
    bips = []
    if bipar:
        for a, b, t in ws_raw:
            if eh_palavrao(t):
                oa = mapa(a)
                if oa is not None:
                    bips.append((oa, (mapa(b) or oa + 0.4)))
    if bips:
        cond = "+".join(f"between(t,{a:.3f},{b:.3f})" for a, b in bips)
        fg.append(f"[acat]volume=0:enable='{cond}'[amudo]")
        fg.append(f"aevalsrc='0.18*sin(2*PI*1000*t)*gt({cond},0)':c=stereo:s=48000:d={total:.3f}[abip]")
        a_base = "[amudo]"
    rot = [a_base] + (["[abip]"] if bips else [])
    efeitos = []
    if vq:
        efeitos.append((vq, 0.15, 1.0))
    if Hq:
        efeitos += [(os.path.join(S, "impacto.wav"), 0.0, 0.55), (os.path.join(S, "whoosh-curto.wav"), max(0, Hq - 0.3), 0.5)]
    if Lf:
        efeitos += [(os.path.join(S, "impacto.wav"), Hq, 0.4), (os.path.join(S, "riser.wav"), max(0, Hq + Lf - 1.4), 0.35),
                    (os.path.join(S, "whoosh.wav"), max(0, Hq + Lf - 0.25), 0.5)]
    if gancho and not Hq and not Lf:
        efeitos.append((os.path.join(S, "pop.wav"), 0.05, 0.5))
    for tz in zooms:
        efeitos.append((os.path.join(S, "whoosh-curto.wav"), max(0, tz - 0.08), 0.32))
    for s0, _, _ in selos:
        efeitos.append((os.path.join(S, "clique.wav"), s0, 0.5))
    if c.get("chamada", can.get("chamada_modo", "sobreposta")) == "sobreposta" and Lm > 8:
        t_cta = Hq + Lf + Lm - 2.6
        efeitos += [(os.path.join(S, "pop.wav"), t_cta, 0.3), (os.path.join(S, "clique-mouse.wav"), t_cta + APERTA, 0.9)]
    if D:
        efeitos += [(os.path.join(S, "whoosh.wav"), max(0, Hq + Lf + Lm - 0.2), 0.45),
                    (os.path.join(S, "clique-mouse.wav"), Hq + Lf + Lm + min(1.45, D * 0.5), 0.9)]
    for arq, t, vol in efeitos:
        ent += ["-i", arq]
        fg.append(f"[{n_in}:a]{afmt},volume={vol},adelay=delays={int(t * 1000)}:all=1[e{n_in}]")
        rot.append(f"[e{n_in}]")
        n_in += 1
    fg.append("".join(rot) + f"amix=inputs={len(rot)}:normalize=0:duration=first,"
              f"loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,apad,atrim=0:{total:.3f}[a]")

    script = os.path.join(trab, f"grafo-{formato}.txt")
    with open(script, "w", encoding="utf-8") as f:
        f.write(";\n".join(fg))
    saida = os.path.join(P, "saida")
    os.makedirs(saida, exist_ok=True)
    sufixo = "-rascunho" if rascunho else ""
    out = os.path.join(saida, f"{nome}-{formato}{sufixo}.mp4")
    q = ["-preset", "ultrafast", "-crf", "30"] if rascunho else ["-preset", "medium", "-crf", "20"]
    parcial = out + ".parcial"  # o estúdio só mostra o vídeo quando ele termina
    util.roda([*ent, "-/filter_complex", os.path.basename(script), "-map", "[v]", "-map", "[a]",
               "-t", f"{total:.3f}", "-c:v", "libx264", *q, "-pix_fmt", "yuv420p", "-r", FPS,
               "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-f", "mp4", parcial], cwd=trab)
    os.replace(parcial, out)
    if not rascunho:
        gera_srt(os.path.join(saida, f"{nome}.srt"), ws_out)
        gera_srt_youtube(os.path.join(saida, f"{nome}-youtube.srt"), ws_nat)
        if len(trechos) > 1 and any(cap for _, cap in capitulos):
            with open(os.path.join(saida, f"{nome}-capitulos.txt"), "w", encoding="utf-8") as f:
                for i, (t0, cap) in enumerate(capitulos):
                    rot = cap or f"Parte {i + 1}"
                    f.write(f"{'00:00' if i == 0 else util.hms(mapa(t0) or 0)} {rot}\n")
    util.grava_json(os.path.join(trab, f"tempos-{formato}.json"),
                    {"quadro": Hq, "flash": Lf, "momento": Lm, "cartao": D, "total": total, "zooms": zooms,
                     "cortado": round(sum(b - a for a, b, _ in trechos) - Lm, 1), "segmentos": len(segs)})
    print(f"  {util.relativo(out)}  ·  {total:.1f} s  (abertura {Hq + Lf:.1f} + momento {Lm:.1f} + fim {D:.1f})  ·  "
          f"{sum(b - a for a, b, _ in trechos) - Lm:.1f} s de pausa cortados  ·  {os.path.getsize(out) / 1e6:.0f} MB", flush=True)
    return out


def montar(nome, so=None, rascunho=False):
    P, proj = util.projeto(nome)
    cfg = util.le_json(os.path.join(P, "cortes.json"))
    if not cfg or not cfg.get("cortes"):
        util.falha("O projeto ainda não tem cortes. Sugira os cortes antes de montar.")
    cortes = cfg["cortes"]
    if so:
        cortes = [c for c in cortes if c.get("nome") in so]
        if not cortes:
            util.falha("Nenhum corte com esse nome no cortes.json.")
    can = util.canal(proj.get("canal"))
    feitos = []
    for i, c in enumerate(cortes):
        if not util.nome_valido(c.get("nome", "")):
            util.falha(f"Nome de corte inválido: {c.get('nome')!r} (minúsculas, números e hífen).")
        fmt = c.get("formato", cfg.get("formato", can.get("formato", "vertical")))
        fmts = ["vertical", "horizontal"] if fmt == "os-dois" else [fmt]
        print(f"PROGRESSO {100 * i / len(cortes):.0f}  {c['nome']}", flush=True)
        for f in fmts:
            feitos.append(montar_um(P, proj, cfg, c, f, rascunho))
    print(f"PRONTO. {len(feitos)} vídeo(s) em saida/.")


def folha_quadros(nome, corte):
    from PIL import Image, ImageDraw
    P, _ = util.projeto(nome)
    for formato in ("vertical", "horizontal"):
        v = os.path.join(P, "saida", f"{corte}-{formato}.mp4")
        if not os.path.isfile(v):
            continue
        tp = util.le_json(os.path.join(P, "_trab", corte, f"tempos-{formato}.json"), {})
        T = tp.get("total") or util.duracao(v)
        ts = [0.6, (tp.get("quadro", 0) + tp.get("flash", 0)) + 0.8] + [T * f for f in (0.3, 0.5, 0.7, 0.9)] + [T - 0.3]
        tmp = os.path.join(P, "_trab", corte, "q")
        os.makedirs(tmp, exist_ok=True)
        imgs = []
        for i, t in enumerate(sorted(set(round(x, 2) for x in ts))):
            p = os.path.join(tmp, f"{formato}-{i}.png")
            quadro(v, t, p)
            imgs.append((t, Image.open(p).convert("RGB")))
        w0, h0 = imgs[0][1].size
        k = 300 / w0 if h0 > w0 else 520 / w0
        tw, th = int(w0 * k), int(h0 * k)
        cols = 4 if h0 > w0 else 3
        lin = (len(imgs) + cols - 1) // cols
        folha = Image.new("RGB", (cols * tw + (cols + 1) * 12, lin * (th + 40) + 12), (20, 20, 22))
        d = ImageDraw.Draw(folha)
        f = util.fonte_pil(22)
        for i, (t, im) in enumerate(imgs):
            x, y = 12 + (i % cols) * (tw + 12), 12 + (i // cols) * (th + 40)
            folha.paste(im.resize((tw, th)), (x, y + 28))
            d.text((x, y), f"{t:.1f} s", font=f, fill=(200, 200, 200))
        dst = os.path.join(P, "saida", f"{corte}-{formato}-quadros.jpg")
        folha.save(dst, quality=86)
        print(util.relativo(dst))
