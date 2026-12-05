"""Biblioteca: todos os vídeos prontos (cortes de live e filmes do zero), separados por canal, com estado de postagem,
pendências, legenda .srt, capas e textos pra postar organizados por seção.

Estado de cada vídeo fica em `<pasta do vídeo>/estado.json` ({"<arquivo.mp4>": {"postado": {"youtube": "2026-12-05"},
"validade": "2026-12-06 21:30", "arquivado": false, "notas": ""}}). Um registro (`cache/biblioteca-registro.json`)
guarda o que já passou pela Biblioteca: se a pasta for apagada, o vídeo continua no histórico (sem os arquivos).
"""
import os
import re
import time

from . import util

FILMES = os.path.join(util.RAIZ, "filmes")
REGISTRO = os.path.join(util.RAIZ, "cache", "biblioteca-registro.json")
PLATAFORMAS = [("youtube-shorts", "YouTube Shorts"), ("youtube", "YouTube"), ("tiktok", "TikTok"), ("reels", "Reels"),
               ("instagram", "Instagram"), ("facebook", "Facebook"), ("kwai", "Kwai")]
PEND_CREDITO = re.compile(r"a preencher|preencher|autor\s*\?|\?\?|TODO|em branco|sem autor", re.I)


def rel(p):
    return os.path.relpath(p, util.RAIZ).replace("\\", "/")


def _formato(nome, caminho):
    if "vertical" in nome:
        return "vertical"
    if "horizontal" in nome:
        return "horizontal"
    try:
        w, h = util.tamanho_video(caminho)
        return "vertical" if h > w else "horizontal"
    except Exception:  # noqa: BLE001
        return "?"


# ---------------------------------------------------------------- canais
def _canais():
    cs = {c["id"]: c for c in util.lista_canais()}
    return cs


def canal_do_filme(P):
    f = util.le_json(os.path.join(P, "filme.json")) or {}
    m = f.get("canal") or f.get("marca")
    mapa = {"433": "classico-433", "neto-sports": "neto-sports", "10-e-faixa": "10-e-faixa"}
    if m:
        return mapa.get(m, m)
    tema = os.path.join(P, "tema.js")
    if os.path.isfile(tema):
        t = open(tema, encoding="utf-8", errors="replace").read()
        if "window.TNS" in t:
            return "neto-sports"
        if "window.T10F" in t:
            return "10-e-faixa"
        if "window.T433" in t:
            return "classico-433"
    for nome in ("publicacao.md", "publicacao.json", "CREDITOS.md"):
        a = os.path.join(P, nome)
        if os.path.isfile(a):
            t = open(a, encoding="utf-8", errors="replace").read().lower()
            if "neto.sports" in t or "neto sports" in t:
                return "neto-sports"
            if "10efaixa" in t or "10 e faixa" in t:
                return "10-e-faixa"
            if "oclassico" in t or "433" in t:
                return "classico-433"
    return "neto-sports" if "neto-sports" in os.path.basename(P) else "classico-433"


# ---------------------------------------------------------------- textos pra postar
def _limpa(t):
    t = re.sub(r"\*\*(.+?)\*\*", r"\1", t)
    t = re.sub(r"`([^`]+)`", r"\1", t)
    return t.strip()


def _plataforma(titulo):
    t = titulo.lower()
    if "short" in t:
        return "youtube-shorts"
    for pid, nome in PLATAFORMAS:
        if nome.lower() in t or pid in t:
            return pid
    if "insta" in t:
        return "reels"
    return None


def secoes_md(md):
    """publicacao.md -> [{plataforma, titulo, campos: [{rot, texto}]}]; campos = '**Rótulo:** texto' ou o bloco todo."""
    if not md:
        return []
    partes = re.split(r"^#{1,3}\s+(.+)$", md, flags=re.M)
    out = []
    herdada = None  # rede citada num título geral ("Publicação · YouTube") vale pras seções seguintes sem rede
    cabecalho = partes[0].strip()
    if cabecalho:
        out.append({"plataforma": None, "titulo": "Resumo", "campos": [{"rot": "Notas", "texto": _limpa(cabecalho)}]})
    for i in range(1, len(partes), 2):
        titulo, corpo = partes[i].strip(), partes[i + 1].strip()
        if _plataforma(titulo) and not corpo:
            herdada = _plataforma(titulo)
        if not corpo:
            continue
        campos = []
        rotulos = list(re.finditer(r"^\*\*([^*\n]{2,40}?):\*\*\s*", corpo, flags=re.M))
        if rotulos:
            antes = corpo[:rotulos[0].start()].strip()
            if antes:
                campos.append({"rot": titulo, "texto": _limpa(antes)})
            for k, m in enumerate(rotulos):
                fim = rotulos[k + 1].start() if k + 1 < len(rotulos) else len(corpo)
                campos.append({"rot": m.group(1).strip(), "texto": _limpa(corpo[m.end():fim])})
        else:
            campos.append({"rot": titulo, "texto": _limpa(corpo)})
        out.append({"plataforma": _plataforma(titulo) or herdada, "titulo": _limpa(titulo), "campos": campos})
    return out


def secoes_json(textos):
    """publicacao/<corte>.json (cortes de live) -> mesmo formato das seções."""
    if not textos:
        return []
    rot = {"titulo": "Título", "descricao": "Descrição", "legenda": "Legenda", "tags": "Tags", "hashtags": "Hashtags"}
    out = []
    for pid, nome in PLATAFORMAS:
        t = textos.get(pid)
        if isinstance(t, dict):
            campos = [{"rot": rot.get(k, k.capitalize()), "texto": (", ".join(v) if isinstance(v, list) else str(v))}
                      for k, v in t.items() if v and k in rot]
            if campos:
                out.append({"plataforma": pid, "titulo": nome, "campos": campos})
    return out


# ---------------------------------------------------------------- estado e pendências
def _estado_arq(P):
    return os.path.join(P, "estado.json")


def estado(P, video):
    return (util.le_json(_estado_arq(P), {}) or {}).get(os.path.basename(video), {})


def gravar_estado(item_id, dados):
    """item_id = 'live/<projeto>/<arquivo>' ou 'filme/<pasta>/<arquivo>'."""
    tipo, pasta, arq = item_id.split("/", 2)
    base = util.PROJETOS if tipo == "live" else FILMES
    P = os.path.join(base, pasta)
    if not os.path.isdir(P) or "/" in arq or ".." in pasta:
        util.falha("vídeo não encontrado")
    tudo = util.le_json(_estado_arq(P), {}) or {}
    e = tudo.get(arq, {})
    for k in ("postado", "validade", "arquivado", "notas", "agendado"):
        if k in dados:
            e[k] = dados[k]
    e["mudou"] = time.strftime("%Y-%m-%d %H:%M")
    tudo[arq] = e
    util.grava_json(_estado_arq(P), tudo)
    reg = util.le_json(REGISTRO, {}) or {}
    if item_id in reg:
        reg[item_id]["estado"] = e
        util.grava_json(REGISTRO, reg)
    return e


def _pendencias(it, P):
    p = []
    if not any("srt" in a["url"] for a in it["arquivos"]):
        p.append("sem legenda .srt")
    if not it["capas"]:
        p.append("sem capa")
    if not it["secoes"]:
        p.append("sem textos")
    cred = os.path.join(P, "CREDITOS.md")
    if os.path.isfile(cred) and PEND_CREDITO.search(open(cred, encoding="utf-8", errors="replace").read()):
        p.append("créditos incompletos")
    v = it["estado"].get("validade")
    if v and not it["estado"].get("postado"):
        try:
            if time.mktime(time.strptime(v[:16], "%Y-%m-%d %H:%M" if len(v) > 10 else "%Y-%m-%d")) < time.time():
                p.append("passou da validade")
        except ValueError:
            pass
    return p


# ---------------------------------------------------------------- itens
def itens():
    cs = _canais()
    out = []
    # cortes de live
    if os.path.isdir(util.PROJETOS):
        for p in sorted(os.listdir(util.PROJETOS)):
            P = os.path.join(util.PROJETOS, p)
            saida, pub = os.path.join(P, "saida"), os.path.join(P, "publicacao")
            if not os.path.isdir(saida):
                continue
            canal = (util.le_json(os.path.join(P, "projeto.json"), {}) or {}).get("canal") or "classico-433"
            for f in sorted(os.listdir(saida)):
                if not f.endswith(".mp4") or re.search(r"rascunho|parcial", f):
                    continue
                corte = re.sub(r"-(vertical|horizontal)$", "", f[:-4])
                arqs = [{"rot": "Vídeo", "url": rel(os.path.join(saida, f))}]
                for s in (f"{f[:-4]}.srt", f"{corte}.srt"):
                    if os.path.isfile(os.path.join(saida, s)):
                        arqs.append({"rot": "Legenda (.srt)", "url": rel(os.path.join(saida, s))})
                        break
                capas = [rel(os.path.join(pub, c)) for c in sorted(os.listdir(pub)) if c.startswith(corte + "-capa") and c.endswith(".jpg")] if os.path.isdir(pub) else []
                textos = util.le_json(os.path.join(pub, f"{corte}.json")) if os.path.isdir(pub) else None
                cam = os.path.join(saida, f)
                out.append({"id": f"live/{p}/{f}", "titulo": corte.replace("-", " "), "origem": "Corte de live", "projeto": p,
                            "href": f"#/p/{p}", "video": rel(cam), "formato": _formato(f, cam), "mudou": os.path.getmtime(cam),
                            "tamanho_mb": round(os.path.getsize(cam) / 1e6, 1), "arquivos": arqs, "capas": capas,
                            "secoes": secoes_json(textos), "canal": canal, "estado": estado(P, f), "_P": P})
    # filmes do zero
    if os.path.isdir(FILMES):
        for d in sorted(os.listdir(FILMES)):
            P = os.path.join(FILMES, d)
            if not os.path.isdir(P) or d.startswith("_"):  # _pastas = modelos/testes, fora da Biblioteca
                continue
            canal = canal_do_filme(P)
            mp4s = []
            for r, ds, fs in os.walk(P):
                ds[:] = [x for x in ds if x not in ("node_modules", "frames", ".hypit", "material", "gol-real", "quadros", "fontes", "a1", "a2") and not x.startswith(".")]
                mp4s += [os.path.join(r, f) for f in fs if f.endswith(".mp4") and not re.search(r"rascunho|parcial|imagem|amostra|fundo", f)]
            capas = []
            for r, _, fs in os.walk(P):
                if os.path.basename(r) in ("capas", "capa"):
                    capas += [rel(os.path.join(r, f)) for f in sorted(fs) if f.endswith((".jpg", ".png")) and not f.startswith("_")]
            srts = [os.path.join(r, f) for r, _, fs in os.walk(P) for f in fs if f.endswith(".srt")]
            md = None
            for nome in ("publicacao.md", "legenda.txt"):
                if os.path.isfile(os.path.join(P, nome)):
                    md = open(os.path.join(P, nome), encoding="utf-8").read()
                    break
            pj = util.le_json(os.path.join(P, "publicacao.json"))
            secoes = secoes_json(pj) if isinstance(pj, dict) and any(k in pj for k, _ in PLATAFORMAS) else secoes_md(md)
            for cam in mp4s:
                base = os.path.basename(cam)[:-4]
                srt = next((s for s in srts if os.path.basename(s)[:-4] == base), None) or \
                    next((s for s in srts if base.startswith(os.path.basename(s)[:-4]) or os.path.basename(s)[:-4].startswith(base)), None) or \
                    (srts[0] if len(srts) == 1 else None)
                arqs = [{"rot": "Vídeo", "url": rel(cam)}] + ([{"rot": "Legenda (.srt)", "url": rel(srt)}] if srt else [])
                for extra, rot in (("CREDITOS.md", "Créditos"), ("roteiro.md", "Roteiro"), ("fontes.md", "Fontes dos fatos")):
                    if os.path.isfile(os.path.join(P, extra)):
                        arqs.append({"rot": rot, "url": rel(os.path.join(P, extra))})
                titulo = re.sub(r"^\d{4}-\d{2}-\d{2}-", "", d).replace("-", " ")
                if len(mp4s) > 1:
                    titulo += " · " + base.replace("-", " ")
                out.append({"id": f"filme/{d}/{os.path.basename(cam)}", "titulo": titulo, "origem": "Vídeo do zero", "projeto": d,
                            "href": "#/zero", "video": rel(cam), "formato": _formato(base, cam), "mudou": os.path.getmtime(cam),
                            "tamanho_mb": round(os.path.getsize(cam) / 1e6, 1), "arquivos": arqs, "capas": capas,
                            "secoes": secoes, "canal": canal, "estado": estado(P, cam), "_P": P})
    for it in out:
        it["pendencias"] = _pendencias(it, it.pop("_P"))
        c = cs.get(it["canal"], {})
        it["canal_nome"] = c.get("nome", it["canal"])
        it["canal_cor"] = (c.get("paleta") or {}).get("destaque") or c.get("destaque")
    # registro: guarda o que passou por aqui; o que sumiu do disco aparece como "apagado"
    reg = util.le_json(REGISTRO, {}) or {}
    vistos = set()
    for it in out:
        vistos.add(it["id"])
        reg[it["id"]] = {k: it[k] for k in ("id", "titulo", "origem", "projeto", "canal", "canal_nome", "formato", "mudou", "estado")}
    apagados = []
    for k, r in reg.items():
        if k not in vistos:
            apagados.append({**r, "apagado": True, "arquivos": [], "capas": [], "secoes": [], "pendencias": [], "video": None,
                             "tamanho_mb": 0, "href": None, "canal_cor": (cs.get(r.get("canal"), {}).get("paleta") or {}).get("destaque")})
    util.grava_json(REGISTRO, reg)
    return sorted(out, key=lambda i: -i["mudou"]) + sorted(apagados, key=lambda i: -i.get("mudou", 0))
