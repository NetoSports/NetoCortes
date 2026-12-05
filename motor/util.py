"""Miudezas do estúdio: caminhos, FFmpeg, áudio, tempos, canais."""
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import zlib

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJETOS = os.path.join(RAIZ, "projetos")
CANAIS = os.path.join(RAIZ, "canais")
SONS = os.path.join(RAIZ, "sons")
FONTES = os.path.join(RAIZ, "fontes")

try:
    sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass


class Falha(Exception):
    pass


def falha(msg):
    raise Falha(msg)


# ---------------------------------------------------------------- tempo

def seg(x):
    """90 | "1:30" | "1:02:03.5" -> segundos."""
    if isinstance(x, (int, float)):
        return float(x)
    s = str(x).strip().replace(",", ".")
    t = 0.0
    for v in s.split(":"):
        t = t * 60 + float(v)
    return t


def hms(t, cent=False):
    t = max(0.0, float(t))
    h, r = divmod(t, 3600)
    m, s = divmod(r, 60)
    if cent:
        return f"{int(h)}:{int(m):02d}:{s:05.2f}"
    return f"{int(h)}:{int(m):02d}:{int(s):02d}" if h else f"{int(m):02d}:{int(s):02d}"


# ---------------------------------------------------------------- programas

def ffmpeg():
    p = shutil.which("ffmpeg")
    if not p:
        falha("Não achei o FFmpeg. Instale com: winget install Gyan.FFmpeg")
    return p


def ffprobe():
    p = shutil.which("ffprobe")
    if not p:
        falha("Não achei o ffprobe (vem junto com o FFmpeg).")
    return p


def roda(args, cwd=None):
    r = subprocess.run([ffmpeg(), "-nostdin", "-hide_banner", "-v", "error", "-y", *[str(a) for a in args]],
                       cwd=cwd, capture_output=True)
    if r.returncode != 0:
        falha("O FFmpeg não conseguiu terminar:\n" + r.stderr.decode(errors="replace")[-1500:])


def sonda(arq):
    r = subprocess.run([ffprobe(), "-v", "error", "-print_format", "json", "-show_format", "-show_streams", arq],
                       capture_output=True)
    if r.returncode != 0:
        falha(f"Não consegui ler o vídeo: {arq}")
    return json.loads(r.stdout.decode("utf-8", "replace"))


def duracao(arq):
    return float(sonda(arq)["format"].get("duration") or 0)


def tamanho_video(arq):
    for s in sonda(arq)["streams"]:
        if s.get("codec_type") == "video":
            return int(s["width"]), int(s["height"])
    return 1920, 1080


def tem_audio(arq):
    return any(s.get("codec_type") == "audio" for s in sonda(arq)["streams"])


def le_audio(arq, sr=16000, ss=None, to=None):
    """Áudio mono float32 entre ss e to (segundos)."""
    import numpy as np
    a = [ffmpeg(), "-nostdin", "-v", "error"]
    if ss is not None:
        a += ["-ss", f"{ss:.3f}"]
    if to is not None:
        a += ["-t", f"{max(0.01, to - (ss or 0)):.3f}"]
    a += ["-i", arq, "-vn", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"]
    r = subprocess.run(a, capture_output=True)
    if r.returncode != 0:
        falha("Não consegui ler o áudio:\n" + r.stderr.decode(errors="replace")[-800:])
    return np.frombuffer(r.stdout, dtype=np.float32)


# ---------------------------------------------------------------- projetos e canais

def nome_valido(nome):
    return bool(re.match(r"^[a-z0-9][a-z0-9-]{0,60}$", nome or ""))


def pasta_projeto(nome):
    if not nome_valido(nome):
        falha(f"Nome de projeto inválido: {nome!r} (minúsculas, números e hífen).")
    p = os.path.join(PROJETOS, nome)
    if not os.path.isdir(p):
        falha(f"Não achei o projeto {nome}.")
    return p


def le_json(arq, padrao=None):
    if not os.path.isfile(arq):
        return padrao
    try:
        with open(arq, encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError as e:
        falha(f"{relativo(arq)} tem um erro de escrita perto da linha {e.lineno}: {e.msg}")


def grava_json(arq, dados):
    os.makedirs(os.path.dirname(arq), exist_ok=True)
    tmp = arq + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)
    os.replace(tmp, arq)


def relativo(p):
    try:
        return os.path.relpath(p, RAIZ).replace("\\", "/")
    except ValueError:
        return p


def projeto(nome):
    P = pasta_projeto(nome)
    return P, le_json(os.path.join(P, "projeto.json"), {})


def fonte_video(P, proj=None):
    proj = proj if proj is not None else le_json(os.path.join(P, "projeto.json"), {})
    f = proj.get("video") or ""
    f = f if os.path.isabs(f) else os.path.join(P, f)
    if not f or not os.path.isfile(f):
        falha("O projeto ainda não tem o vídeo da live. Baixe pelo link ou aponte o arquivo.")
    return f


def canal(cid=None):
    cid = cid or "padrao"
    c = le_json(os.path.join(CANAIS, cid, "canal.json"))
    if c is None:
        c = le_json(os.path.join(CANAIS, "padrao", "canal.json"), {})
    base = {"nome": "MEU CANAL", "arroba": "@meucanal", "destaque": "#7CFF5B", "alerta": "#E53935",
            "legenda": "destaque", "chamada": True, "texto_chamada": "SE INSCREVE", "hashtags": [],
            "plataformas": ["youtube-shorts", "tiktok", "reels", "youtube"], "idioma": "pt"}
    return {**base, **c, "id": cid}


def lista_canais():
    out = []
    if os.path.isdir(CANAIS):
        for d in sorted(os.listdir(CANAIS)):
            if os.path.isfile(os.path.join(CANAIS, d, "canal.json")):
                out.append(canal(d))
    return out


# ---------------------------------------------------------------- fontes (o libass não abre .woff: vira .ttf)

FONTES_USADAS = {
    "League Gothic": ("league-gothic", "league-gothic-latin-400-normal.woff"),
    "Anton": ("anton", "anton-latin-400-normal.woff"),
    "Montserrat Black": ("montserrat", "montserrat-latin-900-normal.woff"),
    "Montserrat ExtraBold": ("montserrat", "montserrat-latin-800-normal.woff"),
    "Inter": ("inter", "inter-latin-800-normal.woff"),
}


def woff_pra_ttf(src, dst):
    d = open(src, "rb").read()
    sig, sabor, _, n = struct.unpack(">4sIIH", d[:14])
    if sig != b"wOFF":
        raise ValueError("não é WOFF")
    tabs = []
    for i in range(n):
        tag, off, clen, olen, ck = struct.unpack(">4sIIII", d[44 + 20 * i:64 + 20 * i])
        bruto = d[off:off + clen]
        tabs.append((tag, ck, zlib.decompress(bruto) if clen < olen else bruto))
    tabs.sort()
    es = max(i for i in range(16) if 2 ** i <= n)
    sr = 16 * 2 ** es
    cab = struct.pack(">IHHHH", sabor, n, sr, es, n * 16 - sr)
    pos, corpo = 12 + 16 * n, b""
    for tag, ck, dados in tabs:
        cab += struct.pack(">4sIII", tag, ck, pos + len(corpo), len(dados))
        corpo += dados + b"\0" * ((4 - len(dados) % 4) % 4)
    with open(dst, "wb") as f:
        f.write(cab + corpo)


def pasta_fontes():
    os.makedirs(FONTES, exist_ok=True)
    base = os.path.join(RAIZ, "node_modules", "@fontsource")
    for pac, arq in FONTES_USADAS.values():
        dst = os.path.join(FONTES, arq.replace(".woff", ".ttf"))
        if not os.path.isfile(dst):
            src = os.path.join(base, pac, "files", arq)
            if not os.path.isfile(src):
                falha("Faltam as fontes. Rode `npm install` na pasta do estúdio.")
            woff_pra_ttf(src, dst)
    return FONTES


def fonte_pil(tam):
    from PIL import ImageFont
    pasta_fontes()
    return ImageFont.truetype(os.path.join(FONTES, "inter-latin-800-normal.ttf"), tam)


def env():
    d = {}
    arq = os.path.join(RAIZ, ".env")
    if os.path.isfile(arq):
        for linha in open(arq, encoding="utf-8"):
            linha = linha.strip()
            if linha and not linha.startswith("#") and "=" in linha:
                k, v = linha.split("=", 1)
                d[k.strip()] = v.strip().strip('"').strip("'")
    return d
