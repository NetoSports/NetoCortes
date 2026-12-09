"""Abertura padrão da marca: vinheta depois do gancho (vídeo 16:9) e overlay de "inscreva-se" na fala do pedido.

    py cortes.py abertura <pasta> [--marca=433] [--video=saida/imagem.mp4] [--mix=saida/mix.wav] [--nome=<saída>]
                                  [--pedido=03]

Config da marca em marca/<marca>/abertura/abertura.json (hoje só a 433). Marca sem esse arquivo: nada muda.
Regra (marca/433/MARCA.md, "Abertura padrão"):
  16:9  gancho → vinheta (imagem + som) → fala do pedido de inscrição com o overlay por cima → resto.
        A .srt anda o tempo da vinheta depois do corte (a original fica como <nome>-sem-vinheta.srt).
  9:16  sem vinheta: o overlay entra na fala do pedido; a legenda some enquanto ele está na tela
        (o kit lê `ancoras.sem_legenda` do timeline.json; filme com index.html próprio precisa respeitar o mesmo campo).
A fala do pedido é a do filme.json "abertura": {"pedido": "03"}; sem isso, a primeira fala com "inscrev" no
narracao.json. "abertura": false desliga. O corte da vinheta cai no meio do respiro entre a fala anterior e a do pedido.

Quem chama: `filme final` (kit) faz tudo sozinho; filmes com montagem própria rodam `py cortes.py abertura <pasta>`
no fim (ele também faz o loudnorm -14 e grava saida/<nome>.mp4).
"""
import json
import os
import re
import subprocess
import unicodedata
import wave

from . import util

SR = 48000


def config(marca):
    if not marca:
        return None
    base = os.path.join(util.RAIZ, "marca", str(marca), "abertura")
    c = util.le_json(os.path.join(base, "abertura.json"))
    if not c:
        return None
    for lado in ("horizontal", "vertical"):
        for k, v in list((c.get(lado) or {}).items()):
            if isinstance(v, str) and k != "_leia":
                c[lado][k] = os.path.join(base, v)
    return c


def _norm(s):
    return unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()


def fala_do_pedido(P, F, C):
    ab = (F or {}).get("abertura")
    if ab is False:
        return None
    if isinstance(ab, dict) and ab.get("pedido"):
        return str(ab["pedido"])
    nar = util.le_json(os.path.join(P, "narracao.json"), {}) or {}
    for f in nar.get("falas", []):
        if any(p in _norm(f.get("fala") or f.get("tela")) for p in C.get("pedido_palavras", ["inscrev"])):
            return str(f["id"])
    return None


def tempos(P, F, C, fps=30, linhas=None):
    """(corte, entrada do overlay, id da fala) a partir de timeline.json → ancoras.linhas."""
    pid = fala_do_pedido(P, F, C)
    if not pid:
        return None
    L = linhas or ((util.le_json(os.path.join(P, "timeline.json"), {}) or {}).get("ancoras") or {}).get("linhas") or {}
    if pid not in L:
        util.falha(f"Abertura: a fala do pedido ({pid}) não está no timeline.json. Rode `filme preparar` ou ajuste \"abertura\".")
    ids = sorted(L, key=lambda k: L[k][0])
    i = ids.index(pid)
    antes = L[ids[i - 1]][1] if i > 0 else L[pid][0]
    corte = round((antes + L[pid][0]) / 2 * fps) / fps
    return corte, L[pid][0] + float(C.get("overlay_atraso", 0.2)), pid


def _sonda(video):
    r = subprocess.run([util.ffprobe(), "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate",
                        "-of", "json", video], capture_output=True, text=True)
    s = json.loads(r.stdout)["streams"][0]
    n, d = s["r_frame_rate"].split("/")
    return s["width"], s["height"], round(int(n) / int(d)) or 30


def _le(arq):
    import numpy as np
    r = subprocess.run([util.ffmpeg(), "-v", "error", "-i", arq, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True)
    if r.returncode != 0:
        util.falha(f"Não li o som de {arq}")
    return np.frombuffer(r.stdout, "<f4").reshape(-1, 2).astype(float)


def _grava(arq, y):
    import numpy as np
    y = y / max(1.0, float(np.abs(y).max()) / 0.95)
    with wave.open(arq, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((y * 32767).astype("<i2").tobytes())


def _dur(arq):
    return util.duracao(arq)


def _desloca_srt(srt, corte, d):
    if not os.path.isfile(srt):
        return None
    base = srt[:-4] + "-sem-vinheta.srt"
    if not os.path.exists(base):
        os.replace(srt, base)

    def s2t(s):
        h, m, r = s.split(":")
        sec, ms = r.split(",")
        return int(h) * 3600 + int(m) * 60 + int(sec) + int(ms) / 1000

    def t2s(x):
        ms = int(round(x * 1000))
        return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
    txt = open(base, encoding="utf-8").read()
    txt = re.sub(r"(\d\d:\d\d:\d\d,\d\d\d) --> (\d\d:\d\d:\d\d,\d\d\d)",
                 lambda m: " --> ".join(t2s(s2t(x) + (d if s2t(x) >= corte else 0)) for x in m.groups()), txt)
    open(srt, "w", encoding="utf-8").write(txt)
    return srt


def aplicar(P, F, marca, video, mix, srt=None):
    """Monta a abertura em cima de imagem + som do filme. Devolve (video, mix, resumo) novos, ou None se não se aplica."""
    import numpy as np
    C = config(marca)
    if not C:
        return None
    w, h, fps = _sonda(video)
    lado = "horizontal" if w > h else "vertical"
    A = C.get(lado) or {}
    t = tempos(P, F, C, fps)
    if not t:
        print(f"AVISO abertura {marca}: nenhuma fala pede inscrição (\"inscrev\"). O vídeo sai sem vinheta/overlay. "
              "Ponha a fala do pedido no roteiro ou \"abertura\": {\"pedido\": \"NN\"} no filme.json.", flush=True)
        return None
    corte, ov0, pid = t
    vin_v, vin_a = A.get("vinheta_imagem"), A.get("vinheta_som")
    vd = _dur(vin_v) if vin_v else 0.0
    S = os.path.join(P, "saida")
    out_v, out_a = os.path.join(S, "imagem-abertura.mp4"), os.path.join(S, "mix-abertura.wav")

    # som: filme + (vinheta no corte) + overlay na fala do pedido
    vol = C.get("volume", {})
    m = _le(mix)
    ov = _le(A["overlay_som"]) * float(vol.get("overlay", 0.55)) if A.get("overlay_som") else np.zeros((0, 2))
    if vd:
        i = int(corte * SR)
        vin = _le(vin_a) if vin_a else np.zeros((0, 2))
        vin = np.pad(vin, ((0, max(0, int(vd * SR) - len(vin))), (0, 0)))[:int(vd * SR)] * float(vol.get("vinheta", 0.8))
        B = m[i:].copy()
        o = int((ov0 - corte) * SR)
        if 0 <= o < len(B):
            B[o:o + len(ov)] += ov[:len(B) - o]
        y = np.concatenate([m[:i], vin, B])
    else:
        y = m.copy()
        o = int(ov0 * SR)
        if o < len(y):
            y[o:o + len(ov)] += ov[:len(y) - o]
    _grava(out_a, y)

    # imagem
    ovs = f"[{'2' if vd else '1'}:v]scale={w}:{h},format=yuva420p,setpts=PTS-STARTPTS+{(ov0 - corte) if vd else ov0}/TB[ov]"
    if vd:
        fc = (f"[0:v]trim=0:{corte},setpts=PTS-STARTPTS,fps={fps},format=yuv420p[a];"
              f"[1:v]scale={w}:{h},fps={fps},format=yuv420p,setpts=PTS-STARTPTS[v];"
              f"[0:v]trim=start={corte},setpts=PTS-STARTPTS,fps={fps}[b0];{ovs};"
              f"[b0][ov]overlay=0:0:eof_action=pass,format=yuv420p[b];[a][v][b]concat=n=3:v=1:a=0[out]")
        ins = ["-i", video, "-i", vin_v, "-i", A["overlay"]]
    else:
        fc = f"{ovs};[0:v][ov]overlay=0:0:eof_action=pass,format=yuv420p[out]"
        ins = ["-i", video, "-i", A["overlay"]]
    util.roda([*ins, "-filter_complex", fc, "-map", "[out]", "-an", "-c:v", "libx264", "-crf", "18", "-preset", "medium",
               "-pix_fmt", "yuv420p", out_v])
    novo_srt = _desloca_srt(srt, corte, vd) if (vd and srt) else None
    resumo = (f"abertura {marca} ({lado}): " + (f"vinheta {vd:.1f} s no corte {corte:.2f} s, " if vd else "sem vinheta, ")
              + f"overlay em {ov0 + vd:.2f} s (fala {pid})" + (", .srt deslocada" if novo_srt else ""))
    print(resumo, flush=True)
    return out_v, out_a, resumo


def main(args, opcao):
    from . import filme
    if not args:
        print(__doc__)
        return
    P = filme.pasta(args[0])
    F = util.le_json(os.path.join(P, "filme.json"), {}) or {}
    marca = opcao("marca") or F.get("marca")
    if not marca:
        util.falha("Diga a marca: --marca=433")
    if opcao("pedido"):
        F = {**F, "abertura": {"pedido": opcao("pedido")}}
    nome = opcao("nome") or filme.nome_saida(P, F)
    video = _abs(P, opcao("video") or "saida/imagem.mp4")
    mix = _abs(P, opcao("mix") or "saida/mix.wav")
    r = aplicar(P, F, marca, video, mix, os.path.join(P, "saida", nome + ".srt"))
    if not r:
        util.falha(f"A marca {marca} não tem abertura configurada ou nenhuma fala pede inscrição.")
    return filme.final(P, r[0], nome, mix=r[1], abertura=False)


def _abs(P, p):
    return p if os.path.isabs(p) else os.path.join(P, p)
