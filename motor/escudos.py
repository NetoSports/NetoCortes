"""Escudos de clubes, seleções e ligas do football-logos.cc (catálogo: terceiros/football-logos).

    py cortes.py escudo vasco flamengo "atletico mineiro" [--pais=brazil] [--tam=700] [--pasta=filmes/x/material]
    py cortes.py escudo italy/juventus spain/real-madrid --pasta=...

Baixa o PNG com fundo transparente (64, 128, 256, 512 ou 700 px) como <pasta>/escudo-<slug>.png.
Uso permitido: informativo/editorial/de torcedor (433, 10 e Faixa). NÃO usar como marca, em produto ou de um jeito
que sugira apoio oficial; em anúncio da loja Neto Sports, pense duas vezes. Sempre creditar
"Fonte dos escudos: football-logos.cc" no texto do post e no CREDITOS.md (o comando já anota no CREDITOS.md da pasta).
"""
import os
import re
import subprocess
import time
import unicodedata

from . import util

SITE = "https://football-logos.cc"
UA = "Mozilla/5.0 (NetoCortes estudio local)"
CACHE = os.path.join(util.RAIZ, "cache", "escudos")
PAISES = ["brazil", "spain", "england", "italy", "germany", "france", "portugal", "argentina", "netherlands",
          "saudi-arabia", "usa", "uruguay", "colombia", "chile", "mexico", "turkey", "scotland", "belgium"]
APELIDOS = {"sao paulo": "sao-paulo", "atletico mineiro": "atletico-mineiro", "atletico-mg": "atletico-mineiro",
            "athletico": "athletico-paranaense", "vasco": "vasco-da-gama", "remo": "clube-do-remo",
            "bragantino": "rb-bragantino", "psg": "paris-saint-germain", "bayern": "bayern-munchen",
            "atletico de madrid": "atletico-madrid", "inter de milao": "inter", "man city": "manchester-city",
            "man united": "manchester-united", "spurs": "tottenham", "santos": "santos"}


def _get(url):
    r = subprocess.run(["curl", "-s", "-L", "-A", UA, "--max-time", "40", url], capture_output=True)
    if r.returncode != 0 or not r.stdout:
        util.falha(f"Não consegui abrir {url}")
    return r.stdout


def _slug(txt):
    t = unicodedata.normalize("NFD", txt.lower()).encode("ascii", "ignore").decode()
    t = APELIDOS.get(t.strip(), t)
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


def catalogo(pais):
    """Slugs dos clubes de um país (cache de 7 dias em cache/escudos/<pais>.txt)."""
    os.makedirs(CACHE, exist_ok=True)
    arq = os.path.join(CACHE, pais + ".txt")
    if os.path.isfile(arq) and time.time() - os.path.getmtime(arq) < 7 * 86400:
        return open(arq, encoding="utf-8").read().split()
    html = _get(f"{SITE}/{pais}/").decode("utf-8", "replace")
    slugs = sorted(set(re.findall(rf'href="/{re.escape(pais)}/([a-z0-9-]+)/"', html)) - {"logo-history"})
    open(arq, "w", encoding="utf-8").write("\n".join(slugs))
    return slugs


def achar(termo, pais=None):
    """'vasco' -> ('brazil', 'vasco-da-gama'). Aceita 'pais/slug'."""
    if "/" in termo:
        p, s = termo.strip("/").split("/", 1)
        return p, s
    alvo = _slug(termo)
    for p in ([pais] if pais else PAISES):
        slugs = catalogo(p)
        if alvo in slugs:
            return p, alvo
        parecidos = [s for s in slugs if s.startswith(alvo + "-") or alvo in s.split("-")]
        if len(parecidos) == 1:
            return p, parecidos[0]
        if parecidos and pais:
            util.falha(f"'{termo}' bate com vários em {p}: {', '.join(parecidos[:8])}. Use {p}/<slug>.")
    util.falha(f"Não achei '{termo}'. Tente --pais=<país em inglês> ou pais/slug (ex.: italy/juventus).")


def baixar(termos, pais=None, tam=700, pasta=None):
    pasta = pasta or os.getcwd()
    pasta = pasta if os.path.isabs(pasta) else os.path.join(util.RAIZ, pasta)
    os.makedirs(pasta, exist_ok=True)
    feitos = []
    for termo in termos:
        p, s = achar(termo, pais)
        html = _get(f"{SITE}/{p}/{s}/").decode("utf-8", "replace")
        tams = [tam] + [x for x in (700, 512, 256, 128) if x != tam]
        url = None
        for t in tams:
            m = re.search(rf"https://assets\.football-logos\.cc/logos/{re.escape(p)}/{t}x{t}/{re.escape(s)}\.[0-9a-f]+\.png", html)
            if m:
                url = m.group(0)
                break
        if not url:
            util.falha(f"A página de {p}/{s} não tem PNG (o site pode ter mudado).")
        dst = os.path.join(pasta, f"escudo-{s}.png")
        open(dst, "wb").write(_get(url))
        try:  # PNG paletizado -> RGBA (transparência certa no canvas e no PIL)
            from PIL import Image
            Image.open(dst).convert("RGBA").save(dst)
        except Exception:  # noqa: BLE001
            pass
        feitos.append((s, url, dst))
        print(f"{s}: {util.relativo(dst)} ({t}px)")
        time.sleep(1)  # educado com o site
    cred = os.path.join(pasta if os.path.basename(pasta) not in ("material", "escudos") else os.path.dirname(pasta), "CREDITOS.md")
    linha = "- Escudos: " + ", ".join(s for s, _, _ in feitos) + " — Fonte dos escudos: football-logos.cc (uso editorial; marcas dos clubes).\n"
    with open(cred, "a", encoding="utf-8") as f:
        f.write(linha)
    print(f"crédito anotado em {util.relativo(cred)}. No post: \"Fonte dos escudos: football-logos.cc\".")
    return feitos
