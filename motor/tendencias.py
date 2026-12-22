"""Radar de tendências sem chave nem login:

    google      assuntos em alta no Google agora (Google Trends, por país)
    youtube     vídeos de um termo publicados no período, ordenados por visualização (Shorts marcados)
    canal       os vídeos de um canal comparados com a mediana do próprio canal (outliers: o que estourou)

Com o vidIQ conectado no Claude, a skill `tendencias` vai além (outliers por nicho, TikTok/Instagram, palavras-chave).
"""
import concurrent.futures
import datetime
import os
import re
import statistics
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

from . import util

PASTA = os.path.join(util.RAIZ, "tendencias")
PERIODO = {"hoje": "EgIIAg%3D%3D", "semana": "EgIIAw%3D%3D", "mes": "EgIIBA%3D%3D", "ano": "EgIIBQ%3D%3D"}


def _salva(tipo, chave, dados):
    os.makedirs(PASTA, exist_ok=True)
    nome = f"{datetime.date.today().isoformat()}-{tipo}-{re.sub(r'[^a-z0-9]+', '-', chave.lower())[:40].strip('-')}.json"
    util.grava_json(os.path.join(PASTA, nome), dados)
    return nome


def google(geo="BR"):
    url = f"https://trends.google.com/trending/rss?geo={urllib.parse.quote(geo)}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (estudio-de-cortes)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        raiz = ET.fromstring(r.read())
    ns = {"ht": "https://trends.google.com/trending/rss"}
    itens = []
    for it in raiz.iter("item"):
        noticias = [{"titulo": n.findtext("ht:news_item_title", "", ns), "fonte": n.findtext("ht:news_item_source", "", ns),
                     "link": n.findtext("ht:news_item_url", "", ns)} for n in it.findall("ht:news_item", ns)]
        itens.append({"assunto": it.findtext("title", ""), "buscas": it.findtext("ht:approx_traffic", "", ns),
                      "quando": it.findtext("pubDate", ""), "noticias": noticias[:3]})
    dados = {"tipo": "google", "geo": geo, "em": datetime.datetime.now().isoformat(timespec="minutes"), "itens": itens}
    arq = _salva("google", geo, dados)
    print(f"PRONTO. {len(itens)} assuntos em alta ({geo}) · tendencias/{arq}")
    for i in itens[:20]:
        print(f"  {i['buscas']:>8}  {i['assunto']}")
    return dados


def _flat(url, n, lang="pt"):
    try:
        import yt_dlp
    except ImportError:
        util.falha("Falta o yt-dlp. Instale com: py -m pip install --user yt-dlp")
    with yt_dlp.YoutubeDL({"quiet": True, "extract_flat": "in_playlist", "playlistend": n, "skip_download": True,
                           "noprogress": True, "http_headers": {"Accept-Language": "pt-BR,pt;q=0.9" if lang == "pt" else "en-US,en;q=0.9"},
                           "extractor_args": {"youtube": {"lang": [lang]}}}) as y:
        info = y.extract_info(url, download=False)
    return info.get("entries") or []


def _video(e):
    dur = e.get("duration") or 0
    url = e.get("url") or f"https://www.youtube.com/watch?v={e.get('id')}"
    return {"titulo": e.get("title"), "canal": e.get("channel") or e.get("uploader"), "views": e.get("view_count") or 0,
            "duracao": dur, "short": bool(dur and dur <= 180) or "/shorts/" in url, "link": url, "id": e.get("id")}


def youtube(termo, periodo="semana", n=40):
    sp = PERIODO.get(periodo, PERIODO["semana"])
    url = f"https://www.youtube.com/results?search_query={urllib.parse.quote(termo)}&sp={sp}"
    vids = sorted((_video(e) for e in _flat(url, n)), key=lambda v: -v["views"])
    dados = {"tipo": "youtube", "termo": termo, "periodo": periodo,
             "em": datetime.datetime.now().isoformat(timespec="minutes"), "itens": vids}
    arq = _salva("youtube", termo, dados)
    print(f"PRONTO. {len(vids)} vídeos de \"{termo}\" ({periodo}) · tendencias/{arq}")
    for v in vids[:20]:
        print(f"  {v['views']:>10,}  {'SHORT ' if v['short'] else ''}{v['titulo']}  ·  {v['canal']}")
    return dados


def _flat_canal(url, n):
    """Lista de um canal: título em português, views pela lista em inglês.
    Em português o yt-dlp lê "99 mil visualizações" como 99; em inglês "99K" vira 99000."""
    with concurrent.futures.ThreadPoolExecutor(2) as ex:
        pt, en = ex.submit(_flat, url, n), ex.submit(_flat, url, n, "en")
        pt, views = pt.result(), {e.get("id"): e.get("view_count") for e in en.result()}
    for e in pt:
        e["view_count"] = views.get(e.get("id"))
    return pt


def canal(url, n=60):
    url = url.rstrip("/")
    if not re.search(r"/(videos|shorts|streams)$", url):
        abas = [url + "/videos", url + "/shorts"]
    else:
        abas = [url]
    vids = []
    for a in abas:
        try:
            vids += [_video(e) for e in _flat_canal(a, n)]
        except Exception as ex:  # noqa: BLE001
            print(f"  (não consegui ler {a}: {ex})", file=sys.stderr)
    for grupo in (True, False):
        vs = [v for v in vids if v["short"] == grupo and v["views"]]
        if vs:
            med = statistics.median(v["views"] for v in vs) or 1
            for v in vs:
                v["outlier"] = round(v["views"] / med, 1)
    vids.sort(key=lambda v: -(v.get("outlier") or 0))
    dados = {"tipo": "canal", "canal": url, "em": datetime.datetime.now().isoformat(timespec="minutes"), "itens": vids}
    arq = _salva("canal", url.split("/")[-1] if "@" not in url else url.split("@")[-1], dados)
    print(f"PRONTO. {len(vids)} vídeos · tendencias/{arq}  (outlier = views ÷ mediana do canal)")
    for v in vids[:15]:
        print(f"  {v.get('outlier', 0):>5}x  {v['views']:>10,}  {'SHORT ' if v['short'] else ''}{v['titulo']}")
    return dados
