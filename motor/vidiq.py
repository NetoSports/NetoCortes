"""vidIQ da O CLÁSSICO 433 pelo servidor MCP (https://mcp.vidiq.com/mcp), com a chave VIDIQ_API_KEY do .env.

Título, descrição/SEO, tags e capa de todo vídeo da 433 passam por aqui (regra desde 21/12/2026):
    py cortes.py vidiq saldo
    py cortes.py vidiq palavra "<termo>" [--pasta=filmes/x]                 volume e concorrência no Brasil (5 créditos)
    py cortes.py vidiq titulos <pasta> "<ideia ou título de trabalho>" [--tipo=short|long] [--n=10]
                                                                           títulos gerados e pontuados (5 créditos)
    py cortes.py vidiq nota-titulo <pasta> "<título>" ["<título>" ...] [--tipo=short|long]   nota 0-100 (5 cada)
    py cortes.py vidiq descartar <pasta> "<título>" "<motivo>"   título de nota alta que não serve (fato errado, spoiler)
    py cortes.py vidiq nota-capa <pasta> <capa.jpg> ["<capa2.jpg>" ...] --titulo="<título>" [--video=<id>]
                                                                           nota 0-100 e comentários (5 cada)
Cada resultado fica em <pasta>/vidiq.json; `py cortes.py publicacao` confere se o título e a capa escolhidos
são os de maior nota.
"""
import base64
import io
import json
import os
import re
import sys
import time
import urllib.request

from . import util

URL = "https://mcp.vidiq.com/mcp"
CANAL = "UCj8iM_6q6ZJsObhF-LRobHQ"  # O Clássico 433
_sessao = {}


def _chave():
    k = util.env().get("VIDIQ_API_KEY") or os.environ.get("VIDIQ_API_KEY")
    if not k:
        util.falha("Falta VIDIQ_API_KEY no .env (chave em vidIQ > Account Settings > MCP).")
    return k


def _post(corpo, sid=None):
    h = {"Authorization": "Bearer " + _chave(), "Content-Type": "application/json",
         "Accept": "application/json, text/event-stream"}
    if sid:
        h["Mcp-Session-Id"] = sid
    req = urllib.request.Request(URL, data=json.dumps(corpo).encode(), headers=h, method="POST")
    with urllib.request.urlopen(req, timeout=240) as r:
        bruto = r.read().decode("utf-8", "replace")
        sid2 = r.headers.get("Mcp-Session-Id")
    msgs = [json.loads(l[5:]) for l in bruto.splitlines() if l.startswith("data:") and l[5:].strip()]
    if not msgs and bruto.strip().startswith("{"):
        msgs = [json.loads(bruto)]
    return msgs, sid2


def _sid():
    if "sid" not in _sessao:
        _, sid = _post({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
            "protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "neto-cortes", "version": "1"}}})
        _sessao["sid"] = sid
        if sid:
            _post({"jsonrpc": "2.0", "method": "notifications/initialized"}, sid)
    return _sessao["sid"]


def _guarda(ferramenta, args, r):
    """Cópia crua de cada resposta paga em cache/vidiq-respostas.jsonl (nada se perde se algo falhar depois)."""
    try:
        os.makedirs(os.path.join(util.RAIZ, "cache"), exist_ok=True)
        a = {k: (v[:60] + "...") if isinstance(v, str) and v.startswith("data:") else v for k, v in args.items()}
        with open(os.path.join(util.RAIZ, "cache", "vidiq-respostas.jsonl"), "a", encoding="utf-8") as f:
            f.write(json.dumps({"quando": time.strftime("%Y-%m-%d %H:%M:%S"), "ferramenta": ferramenta, "args": a,
                                "resposta": r}, ensure_ascii=False) + "\n")
    except Exception:
        pass


def chamar(ferramenta, **args):
    """Chama uma ferramenta do vidIQ e devolve o JSON do resultado (ou o texto)."""
    msgs, _ = _post({"jsonrpc": "2.0", "id": int(time.time()), "method": "tools/call",
                     "params": {"name": ferramenta, "arguments": args}}, _sid())
    for m in msgs:
        if "error" in m:
            util.falha(f"vidIQ ({ferramenta}): {m['error'].get('message')}")
        r = m.get("result")
        _guarda(ferramenta, args, r)
        if r is None:
            continue
        txt = "".join(c.get("text", "") for c in r.get("content", []) if c.get("type") == "text")
        if r.get("isError"):
            util.falha(f"vidIQ ({ferramenta}): {txt[:500]}")
        if r.get("structuredContent"):
            return r["structuredContent"]
        try:
            return json.loads(txt)
        except ValueError:
            return txt
    util.falha(f"vidIQ ({ferramenta}): resposta vazia")


def _registro(pasta):
    return os.path.join(util.RAIZ, pasta, "vidiq.json") if pasta and not os.path.isabs(pasta) else (
        os.path.join(pasta, "vidiq.json") if pasta else None)


def registrar(pasta, secao, **dados):
    arq = _registro(pasta)
    if not arq:
        return
    d = util.le_json(arq, {}) or {}
    dados["quando"] = time.strftime("%Y-%m-%d %H:%M")
    d.setdefault(secao, []).append(dados)
    util.grava_json(arq, d)


def ler(pasta):
    arq = _registro(pasta)
    return (util.le_json(arq, {}) or {}) if arq and os.path.isfile(arq) else {}


def _creditos(r):
    return (r.get("_credits") or {}).get("used") if isinstance(r, dict) else None


def titulos_do_canal(n=15):
    """Títulos recentes do canal pelo RSS público (grátis), para o vidIQ não repetir fórmulas."""
    try:
        x = urllib.request.urlopen(f"https://www.youtube.com/feeds/videos.xml?channel_id={CANAL}", timeout=20).read().decode()
        return [re.sub(r"&amp;", "&", t) for t in re.findall(r"<media:title>([^<]+)", x)][:n]
    except Exception:
        return []


def videos_do_canal():
    """[(id, título)] dos vídeos recentes, pelo RSS (grátis)."""
    try:
        x = urllib.request.urlopen(f"https://www.youtube.com/feeds/videos.xml?channel_id={CANAL}", timeout=20).read().decode()
        return re.findall(r"<yt:videoId>([^<]+)</yt:videoId>\s*<yt:channelId>[^<]*</yt:channelId>\s*<title>([^<]+)", x)
    except Exception:
        return []


def saldo():
    r = chamar("vidiq_balance")
    print(f"vidIQ 433: {r.get('totalCredits')} créditos ({r.get('renewableCredits')} renováveis, renovam em "
          f"{str(r.get('renewableResetsAt', ''))[:10]}; {r.get('addOnCredits')} extras)")
    return r


def palavra(termo, pasta=None):
    r = chamar("vidiq_keyword_research", keyword=termo, country="BR", limit=15)
    linhas = (r.get("keywords") or r.get("results") or r.get("data") or []) if isinstance(r, dict) else []
    print(f"Palavra-chave \"{termo}\" (Brasil):")
    if isinstance(r, str):
        print(r.split("\nNote:")[0].replace("\n\n", "\n"))
        registrar(pasta, "palavras", termo=termo, resultado=r.split("\nNote:")[0])
        return r
    if not linhas:
        print(json.dumps(r, ensure_ascii=False, indent=1)[:3000])
    for k in linhas[:15]:
        print(f"  {k.get('keyword') or k.get('term')}: volume {k.get('volume') or k.get('searchVolume')}, "
              f"concorrência {k.get('competition')}, nota {k.get('overall') or k.get('score')}")
    registrar(pasta, "palavras", termo=termo, resultado=linhas[:15] or r)
    return r


def titulos(pasta, ideia, tipo="short", n=10):
    r = chamar("vidiq_generate_titles", title=ideia, type=tipo, numTitles=int(n), language="pt-BR", regionCode="BR",
               previousTitles=titulos_do_canal())
    sug = []
    for s in (r.get("suggestions") or r.get("titles") or []) if isinstance(r, dict) else []:
        t = s.get("title") if isinstance(s, dict) else s
        nota = s.get("score") if isinstance(s, dict) else None
        sug.append({"titulo": t, "nota": nota, "tipo": tipo, "origem": "gerado"})
    if not sug:
        print(json.dumps(r, ensure_ascii=False, indent=1)[:3000])
    for s in sorted(sug, key=lambda s: -(s["nota"] or 0)):
        print(f"  {s['nota']:>5}  {s['titulo']}")
        registrar(pasta, "titulos", **s)
    print(f"(créditos usados: {_creditos(r)})")
    return sug


def nota_titulo(pasta, lista, tipo="short"):
    out = []
    for t in lista:
        r = chamar("vidiq_score_title", title=t, type=tipo, channelId=CANAL)
        nota = r.get("score") if isinstance(r, dict) else None
        print(f"  {nota:>5}  {t}")
        registrar(pasta, "titulos", titulo=t, nota=nota, tipo=tipo, origem="nosso")
        out.append((nota, t))
    return out


def _data_uri(arq):
    from PIL import Image
    im = Image.open(arq).convert("RGB")
    if im.width > 1280:
        im = im.resize((1280, round(im.height * 1280 / im.width)), Image.LANCZOS)
    b = io.BytesIO()
    im.save(b, "JPEG", quality=85)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


def nota_capa(pasta, capas, titulo, video=None):
    """Nota da capa. O vidIQ pede um vídeo do canal como contexto: sem --video, usa o mais recente do mesmo formato."""
    if not video:
        vs = videos_do_canal()
        curto = any("shorts" in c.lower() or "vertical" in c.lower() or "1080x1920" in c for c in capas)
        vs = [v for v in vs if ("#shorts" in v[1].lower()) == curto] or vs
        if not vs:
            util.falha("Não achei vídeo do canal para dar contexto; passe --video=<id do YouTube>.")
        video = vs[0][0]
    out = []
    for c in capas:
        arq = c if os.path.isabs(c) else os.path.join(util.RAIZ, pasta or "", c)
        if not os.path.isfile(arq):
            arq = os.path.join(util.RAIZ, c)
        r = chamar("vidiq_score_thumbnail", videoId=video, title=titulo, image=_data_uri(arq))
        nota = r.get("score") if isinstance(r, dict) else None
        fb = (r.get("feedback") or {}) if isinstance(r, dict) else {}
        bons = [x.get("message") for x in fb.get("strengths", []) if isinstance(x, dict)]
        melhorar = [(x.get("message") or "") + (f" → {x['tip']}" if x.get("tip") else "") + f" ({x.get('pointImpact')})"
                    for x in fb.get("improvements", []) if isinstance(x, dict)]
        print(f"\n  {nota}  {util.relativo(arq)}  {fb.get('summary', '')}")
        for x in bons:
            print(f"    + {x}")
        for x in melhorar:
            print(f"    - {x}")
        if nota is None:
            print(json.dumps(r, ensure_ascii=False, indent=1)[:2000])
        registrar(pasta, "capas", arquivo=os.path.basename(arq), titulo=titulo, nota=nota, video_contexto=video,
                  pontos_fortes=bons, melhorar=melhorar)
        out.append((nota, arq))
    return out


def descartar(pasta, titulo, motivo):
    """Marca um título com nota alta que não pode ser usado (fato errado, entrega a resposta do mistério...)."""
    arq = _registro(pasta)
    d = ler(pasta)
    n = 0
    for x in d.get("titulos", []):
        if _norm(x.get("titulo")) == _norm(titulo):
            x["descartado"] = motivo
            n += 1
    if not n:
        d.setdefault("titulos", []).append({"titulo": titulo, "nota": None, "descartado": motivo})
    util.grava_json(arq, d)
    print(f"descartado ({motivo}): {titulo}")


def _norm(t):
    t = re.sub(r"(?i)#\w+", "", t or "")
    t = re.sub(r"^\s*\d+[.)]\s*", "", t)
    return re.sub(r"[^\w$%]+", " ", t.lower()).strip()


def conferir(pasta, escolhidos, nome_pasta):
    """Avisos da regra do vidIQ (filmes da 433 criados a partir de 21/12/2026): o título escolhido tem nota e é o de
    maior nota entre os não descartados; toda capa em capas/ tem nota; houve pesquisa de palavra-chave."""
    m = re.match(r"(\d{4}-\d{2}-\d{2})", nome_pasta)
    if not m or m.group(1) < "2026-12-21":
        return []
    d, av = ler(pasta), []
    if not d:
        return ["sem notas do vidIQ (vidiq.json): rode `py cortes.py vidiq palavra/titulos/nota-titulo/nota-capa`"]
    ts = [x for x in d.get("titulos", []) if x.get("nota") is not None]
    notas = {}
    for x in ts:
        notas[_norm(x["titulo"])] = max(notas.get(_norm(x["titulo"]), 0), x["nota"])
    usados = [notas.get(_norm(t)) for t in escolhidos]
    for t, n in zip(escolhidos, usados):
        if n is None:
            av.append(f"título sem nota do vidIQ: {t} (`py cortes.py vidiq nota-titulo`)")
    validos = [x for x in ts if not x.get("descartado")]
    if validos and any(n is not None for n in usados):
        melhor = max(validos, key=lambda x: x["nota"])
        if melhor["nota"] > max(n for n in usados if n is not None) and _norm(melhor["titulo"]) not in map(_norm, escolhidos):
            av.append(f"há título com nota maior ({melhor['nota']}): {melhor['titulo']}. Use-o ou descarte com motivo "
                      f"(`py cortes.py vidiq descartar <pasta> \"<título>\" \"<motivo>\"`)")
    capas_dir = os.path.join(pasta, "capas")
    arqs = sorted(f for f in os.listdir(capas_dir) if f.lower().endswith((".jpg", ".jpeg", ".png"))) if os.path.isdir(capas_dir) else []
    com_nota = {x.get("arquivo"): x.get("nota") for x in d.get("capas", []) if x.get("nota") is not None}
    sem = [f for f in arqs if f not in com_nota]
    if sem:
        av.append("capa sem nota do vidIQ: " + ", ".join(sem) + " (`py cortes.py vidiq nota-capa`)")
    if not d.get("palavras"):
        av.append("sem pesquisa de palavra-chave no vidIQ (`py cortes.py vidiq palavra \"<termo>\"`): base das tags e da descrição")
    return av


def main(a, opcao):
    if not a or a[0] == "saldo":
        return saldo()
    cmd, resto = a[0], a[1:]
    if cmd == "palavra" and resto:
        return palavra(resto[0], opcao("pasta"))
    if cmd == "titulos" and len(resto) >= 2:
        return titulos(resto[0], resto[1], opcao("tipo", "short"), opcao("n", 10))
    if cmd == "nota-titulo" and len(resto) >= 2:
        return nota_titulo(resto[0], resto[1:], opcao("tipo", "short"))
    if cmd == "descartar" and len(resto) >= 3:
        return descartar(resto[0], resto[1], resto[2])
    if cmd == "nota-capa" and len(resto) >= 2 and opcao("titulo"):
        return nota_capa(resto[0], resto[1:], opcao("titulo"), opcao("video"))
    print(__doc__)
