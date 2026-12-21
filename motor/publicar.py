"""Sugestão automática de cortes (sem IA) e o pacote de publicação de cada corte: textos por plataforma e capas.

Com o Diretor (Claude) ligado, as skills `cortes-virais` e `publicar` escrevem estes mesmos arquivos com muito mais
critério. Isto aqui é o plano B: funciona sempre, sem custo, e serve de ponto de partida.
"""
import io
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

def palavras_chave(texto, n=8, minimo=1):
    ws = [w for w in re.findall(r"[a-zà-ÿ0-9]{4,}", texto.lower()) if w not in PARADAS]
    return [w for w, k in Counter(ws).most_common(n) if k >= minimo]


def _sem_acento(t):
    return unicodedata.normalize("NFKD", t or "").encode("ascii", "ignore").decode().lower().strip()


def sem_hashtag(t):
    """Título do YouTube longo: nunca leva #shorts nem outra hashtag (derrubava o alcance dos longos)."""
    return re.sub(r"\s{2,}", " ", re.sub(r"(^|\s)#\w+", " ", t or "")).strip(" -|·")


def _e433(can):
    return "433" in str((can or {}).get("marca", ""))


def limpa_tags(tags, can=None, maximo=None):
    """Tags do YouTube: da mais específica pra mais ampla, sem repetidas (caixa/acento), sem genéricas
    ("youtube shorts", "shorts", "<time> ao vivo", "<time> tv"); na 433 também sem o nome/@ do canal e no máximo 12."""
    if isinstance(tags, str):
        tags = tags.split(",")
    can = can or {}
    marca = {_sem_acento(x).lstrip("@#") for x in [can.get("nome", ""), can.get("arroba", ""),
                                                  *can.get("hashtags", [])[1:]] if x} if _e433(can) else set()
    marca |= {re.sub(r"[^a-z0-9]", "", m) for m in marca}
    nome = _sem_acento(can.get("nome", ""))
    num = {w for w in re.findall(r"[a-z0-9]+", nome) if w.isdigit()} if _e433(can) else set()  # "433"
    marca |= num
    vistos, out = set(), []
    for t in tags:
        t = re.sub(r"\s+", " ", str(t).strip().lstrip("#")).strip()
        k = _sem_acento(t)
        if not k or k in vistos:
            continue
        if k in ("youtube shorts", "shorts", "short", "youtube", "fyp", "viral") or k in marca \
                or re.sub(r"[^a-z0-9]", "", k) in marca or re.search(r"\s(ao vivo|tv)$", k) \
                or num & set(re.findall(r"[a-z0-9]+", k)):
            continue
        vistos.add(k)
        out.append(t)
    return out[:maximo or (12 if _e433(can) else 30)]


def revisar(pub, can=None):
    """Confere o pacote de publicação (do Diretor ou automático): conserta o que dá e devolve os avisos."""
    avisos = []
    yt = pub.get("youtube") or {}
    if yt.get("titulo") and re.search(r"(^|\s)#\w+", yt["titulo"]):
        yt["titulo"] = sem_hashtag(yt["titulo"])
        avisos.append("tirei a hashtag do título do YouTube longo")
    if yt.get("tags"):
        antes = [x.strip() for x in yt["tags"].split(",") if x.strip()]
        depois = limpa_tags(antes, can)
        if depois != antes:
            avisos.append(f"tags: {len(antes)} → {len(depois)} (tirei genéricas, repetidas, o nome do canal e o excesso)")
        yt["tags"] = ", ".join(depois)
        if len(depois) < 8 and _e433(can):
            avisos.append(f"só {len(depois)} tags no YouTube longo (o ideal é 8 a 12)")
    d = yt.get("descricao", "")
    if d:
        if "Neste vídeo:" not in d and _e433(can):
            avisos.append("descrição do longo sem \"Neste vídeo:\"")
        fim = d.strip().splitlines()[-1] if d.strip() else ""
        if len(re.findall(r"#\w+", fim)) > 3:
            avisos.append("mais de 3 hashtags no fim da descrição")
    return avisos


def textos(proj, can, c, texto, capitulos=""):
    limpo = re.sub(r"\s+", " ", c.get("gancho", "").replace("*", "").replace("|", " ")).strip()
    titulo = c.get("titulo_post") or (limpo.capitalize() if limpo else "Olha isso")
    titulo_longo = sem_hashtag(c.get("titulo_longo") or titulo) or "Olha isso"
    kws = palavras_chave(texto, 14, minimo=2)
    fixas = [h if h.startswith("#") else "#" + h for h in can.get("hashtags", [])]
    tags_kw = ["#" + re.sub(r"\W", "", k) for k in kws[:4]]
    credito = ""
    if proj.get("autor_original"):
        credito = f"Corte da live de {proj['autor_original']}"
        if proj.get("link"):
            credito += f": {proj['link']}"
    # tags: o termo do título primeiro (mais específico), depois as palavras da fala, depois as amplas
    termo = " ".join(re.findall(r"[a-zà-ÿ0-9]+", titulo_longo.lower())[:6])
    yt_tags = [t for t in limpa_tags([termo, *(c.get("tags") or []), *kws, *[w.strip("#") for w in fixas],
                                      "cortes de futebol", "futebol"], can)
               if len(t) <= 60]
    while len(", ".join(yt_tags)) > 480:
        yt_tags.pop()
    # descrição do longo: gancho com o termo de busca, "Neste vídeo:", capítulos, fontes com data, créditos, ≤3 hashtags
    caps = [re.sub(r"^\S+\s+", "", x).strip() for x in capitulos.splitlines() if x.strip()]
    topicos = c.get("topicos") or [x for x in caps if not re.match(r"(?i)abertura|in[ií]cio|intro", x)][:3]
    fontes = list(c.get("fontes") or [])
    if credito:
        fontes.append(credito + (f" (live de {proj['data_live']})" if proj.get("data_live") else ""))
    desc_longo = [c.get("descricao_gancho") or titulo_longo, ""]
    if topicos:
        desc_longo += ["Neste vídeo:", *[f"- {t}" for t in topicos[:3]], ""]
    if capitulos.strip():
        desc_longo += ["Capítulos:", capitulos.strip(), ""]
    if fontes:
        desc_longo += ["Fontes:", *fontes, ""]
    desc_longo += [*(c.get("creditos") or []), f"Inscreva-se: {can.get('arroba', '')}", "",
                   " ".join((fixas + tags_kw)[:3])]
    out = {
        "youtube-shorts": {"titulo": f"{sem_hashtag(titulo)[:90]} #shorts", "descricao": "\n".join(x for x in [
            titulo, credito, " ".join(fixas[:3] + tags_kw[:2])] if x)},
        "tiktok": {"legenda": " ".join(x for x in [titulo, *fixas[:3], *tags_kw[:2], "#fyp"] if x)[:2200]},
        "reels": {"legenda": "\n\n".join(x for x in [titulo, credito, " ".join(fixas[:3] + tags_kw[:2])] if x)},
        "youtube": {"titulo": titulo_longo[:95], "descricao": "\n".join(desc_longo), "tags": ", ".join(yt_tags)},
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
            avisos = revisar(atual, can)  # já escrito pelo Diretor: não reescreve, só conserta título/tags
            if avisos:
                util.grava_json(arq, atual)
                print(f"  {c['nome']}: " + "; ".join(avisos))
            continue
        caps = os.path.join(P, "saida", f"{c['nome']}-capitulos.txt")
        capitulos = open(caps, encoding="utf-8").read() if os.path.isfile(caps) else ""  # corte longo
        pub = textos(proj, can, c, texto, capitulos)
        avisos = revisar(pub, can)
        if avisos:
            print(f"  {c['nome']}: " + "; ".join(avisos))
        util.grava_json(arq, pub)
        t = util.seg(c.get("zoom", [de + (ate - de) / 2])[0]) if c.get("zoom") else de + (ate - de) / 2
        g = c.get("texto_capa") or c.get("gancho") or ""
        capa(src, t, g, cor, os.path.join(pasta, f"{c['nome']}-capa-vertical.jpg"), True)
        capa(src, t, g, cor, os.path.join(pasta, f"{c['nome']}-capa-horizontal.jpg"), False)
        feitos += 1
    print(f"PRONTO. Textos e capas de {feitos} corte(s) em publicacao/.")


# ---------------------------------------------------------------- publicacao.md dos filmes (vídeo do zero)
ROTULO = re.compile(r"^\*\*([^*]+?):\*\*\s*")


def _secoes(linhas):
    """[(nome normalizado, início, fim)] das seções "## ..." do publicacao.md."""
    idx = [i for i, l in enumerate(linhas) if l.startswith("## ")] + [len(linhas)]
    return [(_sem_acento(linhas[a][3:]), a + 1, b) for a, b in zip(idx, idx[1:])]


def _campos(L, a, b):
    """Campos "**Rótulo:** texto" de uma seção: {rótulo: (linha inicial, fim, prefixo)}."""
    marcas = [(i, ROTULO.match(L[i])) for i in range(a, b) if ROTULO.match(L[i])]
    out = {}
    for k, (i, m) in enumerate(marcas):
        fim = marcas[k + 1][0] if k + 1 < len(marcas) else b
        out[_sem_acento(m.group(1))] = (i, fim, m.group(0))
    return out


def _pecas(L, vertical):
    """Acha título(s), descrição e tags do longo e do Shorts nos dois formatos de publicacao.md:
    seções "## Títulos / ## Descrição / ## Tags" ou "## YouTube" e "## YouTube Shorts" com campos **Rótulo:**."""
    sec = _secoes(L)
    longo, shorts = {}, {}
    for nome, a, b in sec:
        if nome in ("youtube", "youtube shorts"):
            c, alvo = _campos(L, a, b), (shorts if nome == "youtube shorts" else longo)
            for rot, chave in (("titulo", "titulos"), ("descricao", "desc"), ("tags", "tags")):
                if rot in c:
                    i, fim, pre = c[rot]
                    alvo[chave] = [(i, pre)] if chave == "titulos" else (i, fim, pre)
    if not longo and not shorts:
        alvo = shorts if vertical else longo
        for nome, a, b in sec:
            if nome.startswith("titulo") and "titulos" not in alvo:
                alvo["titulos"] = [(i, "") for i in range(a, b) if L[i].strip()]
            elif nome.startswith("descricao") and "desc" not in alvo:
                alvo["desc"] = (a, b, "")
            elif nome.startswith("tags") and "tags" not in alvo:
                alvo["tags"] = (a, b, "")
    return longo, shorts


def conferir_md(pasta, consertar=False):
    """Confere a publicação de um filme da 433 (publicacao.md e publicacao.json) pelo checklist 2c da skill
    `publicar`. Devolve os avisos; com consertar=True tira hashtag dos títulos do longo, limpa as tags e deixa até
    3 hashtags no fim da descrição (o resto o Diretor ajusta)."""
    from . import filme
    P = filme.pasta(pasta)
    F = util.le_json(os.path.join(P, "filme.json"), {}) or {}
    if str(F.get("marca", "")) != "433" and "433" not in os.path.basename(P):
        return []  # o checklist é da 433
    can = util.canal("classico-433")
    avisos = []
    js = os.path.join(P, "publicacao.json")
    if os.path.isfile(js):
        d = util.le_json(js, {}) or {}
        avisos += [f"publicacao.json: {a}" for a in revisar(d, can)]
        if consertar:
            util.grava_json(js, d)
    arq = os.path.join(P, "publicacao.md")
    if not os.path.isfile(arq):
        return avisos or [f"sem publicacao.md em {util.relativo(P)}"]
    bruto = io.open(arq, encoding="utf-8", newline="").read()
    nl = "\r\n" if "\r\n" in bruto else "\n"
    L = bruto.split(nl)
    m = re.search(r"(\d{3,4})x(\d{3,4})", bruto)
    vertical = (int(m.group(1)) < int(m.group(2))) if m else ("shorts" in os.path.basename(P))
    longo, shorts = _pecas(L, vertical)
    if not re.search(r"(?i)v[ií]deo relacionado", bruto):
        avisos.append("não diz pra ligar Shorts e longo em \"Vídeo relacionado\"")
    if not longo.get("titulos") and not shorts.get("titulos"):
        avisos.append("não achei o título (\"## Título\" ou \"**Título:**\" em \"## YouTube\")")
    for i, pre in shorts.get("titulos", []):
        if len(re.findall(r"(?i)#shorts\b", L[i])) > 1:
            avisos.append(f"#shorts repetido no título do Shorts: {L[i][len(pre):].strip()}")
            if consertar:
                L[i] = re.sub(r"\s*#shorts\b", "", L[i], flags=re.I).rstrip() + " #shorts"
    for i, pre in longo.get("titulos", []):
        t = re.sub(r"^\s*\d+[.)]\s*", "", L[i][len(pre):]).strip()
        if re.search(r"(^|\s)#\w+", t):
            avisos.append(f"título do longo com hashtag: {t}")
            if consertar:
                L[i] = L[i].replace(t, sem_hashtag(t))
                t = sem_hashtag(t)
        if len(t) > 70:
            avisos.append(f"título com {len(t)} caracteres (até ~70): {t}")
    if longo or not vertical:
        if "desc" not in longo:
            avisos.append("não achei a descrição do longo")
        else:
            a, b, pre = longo["desc"]
            desc = nl.join(L[a:b])
            for rot, rx in (("Neste vídeo:", r"(?i)neste v[ií]deo"), ("capítulos", r"(?i)cap[ií]tulos"), ("fontes", r"(?i)fonte")):
                if not re.search(rx, desc):
                    avisos.append(f"descrição do longo sem {rot}")
            ult = max((i for i in range(a, b) if L[i].strip()), default=None)
            hs = re.findall(r"#\w+", L[ult]) if ult is not None else []
            if len(hs) > 3:
                avisos.append(f"{len(hs)} hashtags no fim da descrição (até 3)")
                if consertar:
                    bons = [h for h in hs if limpa_tags([h], can)][:3]
                    L[ult] = (re.sub(r"\s*#\w+", "", L[ult]).rstrip() + " " + " ".join(bons)).strip()
        if "tags" not in longo:
            avisos.append("não achei as tags do longo")
        else:
            a, b, pre = longo["tags"]
            linhas = [i for i in range(a, b) if L[i].strip()]
            antes = [x.strip() for x in " ".join(L[i] for i in linhas)[len(pre):].split(",") if x.strip()]
            validas = limpa_tags(antes, can, maximo=999)
            depois = validas[:12]
            fora = [t for t in antes if _sem_acento(t) not in {_sem_acento(x) for x in validas}]
            if fora:
                avisos.append("tags fora da regra (genérica, repetida ou da marca): " + ", ".join(fora))
            if len(validas) > 12:
                avisos.append(f"{len(validas)} tags (até 12): saem as mais amplas, do fim: " + ", ".join(validas[12:]))
            elif len(validas) < 8:
                avisos.append(f"só {len(validas)} tags (o certo é 8 a 12)")
            if consertar and depois != antes and linhas:
                L[linhas[0]] = pre + ", ".join(depois)
                for i in reversed(linhas[1:]):
                    del L[i]
    from . import vidiq
    escolhidos = [re.sub(r"^\s*\d+[.)]\s*", "", L[i][len(pre):]).strip() for i, pre in longo.get("titulos", []) + shorts.get("titulos", [])]
    avisos += vidiq.conferir(P, escolhidos, os.path.basename(os.path.normpath(P)))
    if consertar:
        novo = nl.join(L)
        if novo != bruto:
            io.open(arq, "w", encoding="utf-8", newline="").write(novo)
    return avisos


def conferir(pastas, consertar=False):
    for p in pastas:
        av = conferir_md(p, consertar)
        print(f"{os.path.basename(os.path.normpath(p))}: " + ("ok, segue o checklist da 433" if not av else ""))
        for a in av:
            print(f"  - {a}")
