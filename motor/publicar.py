"""Sugestão automática de cortes (sem IA) e o pacote de publicação de cada corte: textos por plataforma e capas.

Com o Diretor (Claude) ligado, as skills `cortes-virais` e `publicar` escrevem estes mesmos arquivos com muito mais
critério. Isto aqui é o plano B: funciona sempre, sem custo, e serve de ponto de partida.
"""
import os
import re
import unicodedata
from collections import Counter

from . import util

PARADAS = set("""a o e é as os um uma uns umas de do da dos das no na nos nas em por pra pro pras pros para com sem que
se não nao sim mas mais menos muito muita muitos já ja só so lá la aí ai aqui isso isto esse essa este esta ele ela eles
elas eu tu você voce vocês voces nós nos meu minha seu sua ser ter tem tá ta foi era vai vou tô to né ne então entao
quando como onde porque pq qual quem ou até ate também tambem ainda agora depois antes cara mano tipo assim coisa gente
lo la le me te lhe fala falar falou olha vamos vem ver vi deu dá da fazer fez faz pode tudo nada bom boa aqui ali sobre
""".split())


def slug(t, n=5):
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    p = [w for w in re.findall(r"[a-z0-9]+", t) if w not in PARADAS][:n]
    return "-".join(p)[:40].strip("-") or "corte"


def gancho_de(frase):
    frase = re.sub(r"[\"“”]", "", frase).strip()
    pedacos = [p.strip() for p in re.split(r"[.!?;:]", frase) if len(p.split()) >= 2]
    palavras = (pedacos[0] if pedacos else frase).rstrip(",").split()
    if not palavras:
        return ""
    curta = palavras[:7]
    while len(curta) > 2 and curta[-1].lower().strip(",") in PARADAS:
        curta.pop()
    # destaca a palavra mais longa que não é de ligação
    alvo = max((w for w in curta if w.lower().strip(",.!?") not in PARADAS), key=len, default=curta[-1])
    out = []
    feito = False
    for w in curta:
        if w == alvo and not feito:
            out.append(f"*{w.upper().strip(',.')}*")
            feito = True
        else:
            out.append(w.upper())
    txt = " ".join(out)
    if len(txt) > 22 and len(curta) > 3:
        meio = len(out) // 2
        txt = " ".join(out[:meio]) + "|" + " ".join(out[meio:])
    return txt


def sugerir(nome, quantos=6):
    P, proj = util.projeto(nome)
    m = util.le_json(os.path.join(P, "momentos.json"))
    if not m:
        util.falha("Ache os momentos antes de sugerir os cortes.")
    can = util.canal(proj.get("canal"))
    atual = util.le_json(os.path.join(P, "cortes.json")) or {}
    nomes = {c["nome"] for c in atual.get("cortes", [])}
    novos = []
    for mo in m["momentos"][:quantos]:
        base = slug(mo.get("frase_forte") or mo["texto"]) or mo["id"]
        n, k = base, 2
        while n in nomes:
            n, k = f"{base}-{k}", k + 1
        nomes.add(n)
        novos.append({"nome": n, "de": mo["de"], "ate": mo["ate"], "momento": mo["id"],
                      "gancho": gancho_de(mo.get("frase_forte") or "") or "OLHA *ISSO*",
                      "abertura": "flash", "flash": mo["flash"], "zoom": [mo["pico"]],
                      "origem": "automatico", "aprovado": False})
    cfg = {"formato": atual.get("formato") or can.get("formato", "os-dois"),
           "enquadrar": atual.get("enquadrar") or can.get("enquadrar", "faixa"),
           "legenda": atual.get("legenda") or can.get("legenda", "destaque"),
           "tirar_pausas": atual.get("tirar_pausas", True), "bipar": atual.get("bipar", can.get("bipar", False)),
           "correcoes": atual.get("correcoes", {}), **{k: v for k, v in atual.items() if k not in ("cortes",)},
           "cortes": atual.get("cortes", []) + novos}
    util.grava_json(os.path.join(P, "cortes.json"), cfg)
    print(f"PRONTO. {len(novos)} cortes sugeridos (automático: revise os ganchos antes de montar).")
    for c in novos:
        print(f"  {c['nome']}  {util.hms(c['de'])}–{util.hms(c['ate'])}  ·  {c['gancho']}")


# ---------------------------------------------------------------- textos por plataforma

def palavras_chave(texto, n=8):
    ws = [w for w in re.findall(r"[a-zà-ÿ0-9]{4,}", texto.lower()) if w not in PARADAS]
    return [w for w, _ in Counter(ws).most_common(n)]


def textos(proj, can, c, texto):
    limpo = re.sub(r"\s+", " ", c.get("gancho", "").replace("*", "").replace("|", " ")).strip()
    titulo = c.get("titulo_post") or (limpo.capitalize() if limpo else "Olha isso")
    kws = palavras_chave(texto)
    fixas = [h if h.startswith("#") else "#" + h for h in can.get("hashtags", [])]
    tags_kw = ["#" + re.sub(r"\W", "", k) for k in kws[:4]]
    credito = ""
    if proj.get("autor_original"):
        credito = f"Corte da live de {proj['autor_original']}"
        if proj.get("link"):
            credito += f": {proj['link']}"
    yt_tags = []
    for t in kws + [w.strip("#") for w in fixas] + ["cortes", "melhores momentos", "live"]:
        if t not in yt_tags and len(", ".join(yt_tags + [t])) <= 480:
            yt_tags.append(t)
    out = {
        "youtube-shorts": {"titulo": f"{titulo[:90]} #shorts", "descricao": "\n".join(x for x in [
            titulo, credito, " ".join(fixas[:3] + tags_kw[:2])] if x)},
        "tiktok": {"legenda": " ".join(x for x in [titulo, *fixas[:3], *tags_kw[:2], "#fyp"] if x)[:2200]},
        "reels": {"legenda": "\n\n".join(x for x in [titulo, credito, " ".join(fixas[:3] + tags_kw[:2])] if x)},
        "youtube": {"titulo": titulo[:95], "descricao": "\n".join(x for x in [
            titulo, "", credito, "", f"Inscreva-se: {can.get('arroba', '')}", "", " ".join(fixas[:3])] if x is not None),
            "tags": ", ".join(yt_tags)},
        "origem": "automatico",
    }
    for d in out.values():
        if isinstance(d, dict):
            for k, v in d.items():
                d[k] = re.sub(r"\n{3,}", "\n\n", v).strip()
    return out


def capa(src, t, texto, cor, dst, vertical):
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    import subprocess
    tmp = dst + ".png"
    subprocess.run([util.ffmpeg(), "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", src, "-frames:v", "1", tmp],
                   capture_output=True)
    if not os.path.isfile(tmp):
        return None
    im = Image.open(tmp).convert("RGB")
    W, H = (1080, 1920) if vertical else (1280, 720)
    if vertical:
        fundo = im.resize((W, int(im.height * W / im.width) * 3)).crop((0, 0, W, H)).filter(ImageFilter.GaussianBlur(24))
        meio = im.resize((W, int(im.height * W / im.width)))
        fundo.paste(meio, (0, (H - meio.height) // 2))
        im = fundo
    else:
        im = im.resize((W, H))
    d = ImageDraw.Draw(im, "RGBA")
    d.rectangle((0, int(H * 0.55), W, H), fill=(0, 0, 0, 120))
    util.pasta_fontes()
    fonte = ImageFont.truetype(os.path.join(util.FONTES, "anton-latin-400-normal.ttf"), 120 if vertical else 96)
    linhas = [l.strip() for l in texto.upper().split("|")] if "|" in texto else [texto.upper()]
    y = int(H * (0.66 if vertical else 0.62))
    for linha in linhas[:3]:
        x = 50
        for parte in re.split(r"(\*[^*]+\*)", linha):
            if not parte:
                continue
            dest = parte.startswith("*")
            p = parte.strip("*")
            d.text((x, y), p, font=fonte, fill=cor if dest else (255, 255, 255), stroke_width=6, stroke_fill=(0, 0, 0))
            x += d.textlength(p, font=fonte)
        y += int(fonte.size * 1.1)
    im.save(dst, quality=90)
    os.remove(tmp)
    return dst


def publicar(nome, so=None):
    P, proj = util.projeto(nome)
    cfg = util.le_json(os.path.join(P, "cortes.json")) or {}
    can = util.canal(proj.get("canal"))
    tr = util.le_json(os.path.join(P, "transcricao.json")) or {"falas": []}
    src = util.fonte_video(P, proj)
    cor = tuple(int(can.get("destaque", "#7CFF5B").lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
    pasta = os.path.join(P, "publicacao")
    os.makedirs(pasta, exist_ok=True)
    feitos = 0
    for c in cfg.get("cortes", []):
        if so and c["nome"] not in so:
            continue
        faixas = [(util.seg(t[0]), util.seg(t[1])) for t in c.get("trechos") or []] or [(util.seg(c["de"]), util.seg(c["ate"]))]
        de, ate = faixas[0][0], faixas[0][1]
        texto = " ".join(f[2] for f in tr["falas"] if any(f[1] >= a and f[0] <= b for a, b in faixas))
        arq = os.path.join(pasta, f"{c['nome']}.json")
        atual = util.le_json(arq)
        if atual and atual.get("origem") != "automatico" and not so:
            continue  # já escrito pelo Diretor: não sobrescreve
        pub = textos(proj, can, c, texto)
        caps = os.path.join(P, "saida", f"{c['nome']}-capitulos.txt")
        if os.path.isfile(caps):  # corte longo: os capítulos vão pra descrição do YouTube
            pub["youtube"]["descricao"] += "\n\nCapítulos:\n" + open(caps, encoding="utf-8").read().strip()
        util.grava_json(arq, pub)
        t = util.seg(c.get("zoom", [de + (ate - de) / 2])[0]) if c.get("zoom") else de + (ate - de) / 2
        g = c.get("texto_capa") or c.get("gancho") or ""
        capa(src, t, g, cor, os.path.join(pasta, f"{c['nome']}-capa-vertical.jpg"), True)
        capa(src, t, g, cor, os.path.join(pasta, f"{c['nome']}-capa-horizontal.jpg"), False)
        feitos += 1
    print(f"PRONTO. Textos e capas de {feitos} corte(s) em publicacao/.")
