"""Filme do zero com o KIT (kit/kit.js): cada etapa é um comando, e `tudo` faz render + som + final + capas de uma vez.

    py cortes.py filme novo <pasta> [--marca=433|neto-sports|10-e-faixa]   cria a pasta a partir de kit/modelo
    py cortes.py filme preparar <pasta>                         copia kit/marca/fontes, gera timeline.json e o .srt
    py cortes.py filme quadros <pasta> 1 5.5 10 ... [--q=real=1]  quadros soltos + quadros/folha.jpg (uma imagem só)
    py cortes.py filme render <pasta> [--q=...] [--saida=imagem.mp4]
    py cortes.py filme som <pasta>                              trilha + efeitos sintetizados + voz -> saida/mix.wav
    py cortes.py filme final <pasta> [--sem-abertura]           abertura da marca + loudnorm -14 -> saida/<nome>.mp4
    py cortes.py filme capas <pasta>                            capas A/B (vertical e 1280x720) a partir do filme.json
    py cortes.py filme tudo <pasta>                             preparar + render(versões) + som + final + capas + custo

<pasta> = nome dentro de filmes/ ou caminho. Tudo é guiado pelo filme.json (ver kit/LEIA-ME.md).
Saídas curtas de propósito: cada linha que volta pro chat custa tokens.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import wave

from . import util

RAIZ = util.RAIZ
KIT = os.path.join(RAIZ, "kit")
LEMO = os.path.join(RAIZ, "terceiros", "lemo-opuscar")
BROWSERS = os.path.join(RAIZ, ".programas", "ms-playwright")


def pasta(p):
    if os.path.isabs(p) or os.path.isdir(p):
        return os.path.abspath(p)
    return os.path.join(RAIZ, "filmes", p)


def cfg(P):
    f = util.le_json(os.path.join(P, "filme.json"))
    if not f:
        util.falha(f"Falta {os.path.join(P, 'filme.json')}")
    return f


def nome_saida(P, F):
    return F.get("nome") or re.sub(r"^\d{4}-\d{2}-\d{2}-", "", os.path.basename(P))


# ---------------------------------------------------------------- novo / preparar
def novo(p, marca="433"):
    P = pasta(p)
    if os.path.exists(os.path.join(P, "filme.json")):
        util.falha(f"{P} já tem filme.json")
    os.makedirs(P, exist_ok=True)
    for f in os.listdir(os.path.join(KIT, "modelo")):
        shutil.copy(os.path.join(KIT, "modelo", f), os.path.join(P, f))
    F = util.le_json(os.path.join(P, "filme.json"))
    F["marca"] = marca
    util.grava_json(os.path.join(P, "filme.json"), F)
    print(f"criado {util.relativo(P)} (marca {marca}). Próximo: roteiro.md, narracao.json, `cortes.py narrar`, `filme preparar`.")


def preparar(p):
    P = pasta(p)
    F = cfg(P)
    shutil.copy(os.path.join(KIT, "kit.js"), os.path.join(P, "kit.js"))
    shutil.copy(os.path.join(RAIZ, "marca", F.get("marca", "433"), "tema.js"), os.path.join(P, "tema.js"))
    os.makedirs(os.path.join(P, "fontes"), exist_ok=True)
    for f in os.listdir(os.path.join(KIT, "fontes")):
        if os.path.isdir(os.path.join(KIT, "fontes", f)):
            continue
        shutil.copy(os.path.join(KIT, "fontes", f), os.path.join(P, "fontes", f))
    if not os.path.isfile(os.path.join(P, "cenas.js")):
        open(os.path.join(P, "cenas.js"), "w", encoding="utf-8").write("// cenas próprias deste filme: K.cena(\"nome\", async (t, cena) => { ... });\n")
    N = os.path.join(P, "narracao")
    if os.path.isfile(os.path.join(N, "tempos.json")):
        n = timeline(P, F)
        print(f"timeline.json: {n[0]} blocos de legenda, {n[1]} âncoras, {n[2]} s · saida/{nome_saida(P, F)}.srt")
    elif not os.path.isfile(os.path.join(P, "timeline.json")):
        dur = F.get("duracao", 15)
        util.grava_json(os.path.join(P, "timeline.json"), {"ancoras": {"dur": dur, "linhas": {}}, "legendas": []})
        print(f"sem narração: timeline.json mínimo ({dur} s)")
    print("kit, marca e fontes copiados.")


def _norm(s):
    return re.sub(r"[^\wÀ-ÿšćčžğıłńśźżº%€$]+", "", s.lower())


def timeline(P, F):
    """Narração -> legendas (grafia real, cores) + âncoras. filme.json "texto":
    {"trocas": [["fala", "tela"], ...], "destaque": ["palavra", ...], "apoio": [...], "aspas": "09",
     "ancoras": {"nome": "palavra@linha" | "palavra@linha>ancoraAnterior"}, "folga_fim": 0.9}"""
    N = os.path.join(P, "narracao")
    tempos = util.le_json(os.path.join(N, "tempos.json"))
    pal = util.le_json(os.path.join(N, "palavras.json"))
    X = F.get("texto", {})
    regras = sorted([(a.split(), b) for a, b in X.get("trocas", [])], key=lambda r: -len(r[0]))
    ws, i = [], 0
    while i < len(pal):
        for ks, v in regras:
            n = len(ks)
            pont = ks[-1][-1] if ks[-1][-1] in ".,:;?!" else None
            if i + n <= len(pal) and all(_norm(pal[i + j][2]) == _norm(ks[j]) for j in range(n)) \
                    and (pont is None or pal[i + n - 1][2].endswith(pont)):
                partes, a, b = v.split(), pal[i][0], pal[i + n - 1][1]
                passo = (b - a) / len(partes)
                ws += [[round(a + k * passo, 3), round(a + (k + 1) * passo, 3), pt, pal[i][3]] for k, pt in enumerate(partes)]
                i += n
                break
        else:
            ws.append(list(pal[i]))
            i += 1
    if X.get("aspas"):
        q = [w for w in ws if w[3] == X["aspas"]]
        k0 = next((k for k, w in enumerate(q) if w[2].endswith(":")), -1) + 1
        if q:
            q[k0][2] = "“" + q[k0][2][:1].upper() + q[k0][2][1:]
            q[-1][2] += "”"
    dest = {_norm(x) for x in X.get("destaque", [])}
    apoio = {_norm(x) for x in X.get("apoio", [])}
    cor = lambda w: "destaque" if _norm(w) in dest else "apoio" if _norm(w) in apoio else None  # noqa: E731
    blocos, gr = [], []
    for w in ws:
        larg = sum(len(x[2]) + 1 for x in gr) + len(w[2])
        if gr and (len(gr) >= 3 or larg > 18 or w[3] != gr[-1][3] or w[0] - gr[-1][1] > 0.35):
            blocos.append(gr)
            gr = []
        gr.append(w)
        if w[2][-1] in ".?!:”":
            blocos.append(gr)
            gr = []
    if gr:
        blocos.append(gr)
    leg = []
    for k, b in enumerate(blocos):
        fim = blocos[k + 1][0][0] if k + 1 < len(blocos) else b[-1][1] + 0.4
        leg.append({"t0": b[0][0], "t1": round(min(fim, b[-1][1] + 0.5), 3),
                    "palavras": [{"t0": w[0], "t1": w[1], "txt": w[2], "cor": cor(w[2])} for w in b]})
    A = {"dur": round(tempos["duracao"] + X.get("folga_fim", 0.9), 3),
         "linhas": {f["id"]: [f["inicio"], f["fim"]] for f in tempos["falas"]}}
    vertical = int(F.get("tamanho", "1080x1920").split("x")[0]) < int(F.get("tamanho", "1080x1920").split("x")[1])
    from . import abertura
    C = abertura.config(F.get("marca"))
    if C and vertical and (C.get("vertical") or {}).get("esconde_legenda"):
        t = abertura.tempos(P, F, C, F.get("fps", 30), A["linhas"])
        if t:  # a legenda some enquanto o overlay de inscrição está na tela (o kit lê sem_legenda)
            A["sem_legenda"] = [[round(t[1], 3), round(t[1] + util.duracao(C["vertical"]["overlay"]), 3)]]
    for nome, spec in X.get("ancoras", {}).items():
        m = re.match(r"(.+?)@(\w+)(?:>(\w+))?$", spec)
        if not m:
            util.falha(f"âncora mal escrita: {nome}: {spec} (use palavra@linha ou palavra@linha>anterior)")
        depois = A.get(m.group(3), 0) if m.group(3) else 0
        t = next((w[0] for w in ws if w[3] == m.group(2) and w[0] >= depois and _norm(w[2]) == _norm(m.group(1))), None)
        if t is None:
            util.falha(f"âncora {nome}: não achei '{m.group(1)}' na fala {m.group(2)}")
        A[nome] = t
    util.grava_json(os.path.join(P, "timeline.json"), {"ancoras": A, "legendas": leg})
    os.makedirs(os.path.join(P, "saida"), exist_ok=True)
    with open(os.path.join(P, "saida", nome_saida(P, F) + ".srt"), "w", encoding="utf-8") as f:
        for k, b in enumerate(leg, 1):
            f.write(f"{k}\n{_srt(b['t0'])} --> {_srt(b['t1'])}\n"
                    f"{' '.join(p['txt'] for p in b['palavras'])}\n\n")
    return len(leg), len(A) - 2, A["dur"]


def _srt(x):
    ms = int(round(x * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


# ---------------------------------------------------------------- quadros / render
def _node(args, cwd=LEMO):
    env = dict(os.environ, PLAYWRIGHT_BROWSERS_PATH=BROWSERS)
    r = subprocess.run(["node", *args], cwd=cwd, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        util.falha((r.stderr or r.stdout)[-1500:])
    return r.stdout


def quadros(p, tempos, q=""):
    P = pasta(p)
    pre = "q_" if not q else "q_" + re.sub(r"\W+", "", q) + "_"
    out = os.path.join(P, "quadros")
    os.makedirs(out, exist_ok=True)
    args = ["core/render/still.mjs", P, *[str(t) for t in tempos], "--size", "1080x1920", "--out", out, "--prefix", pre]
    if q:
        args += ["--q", q]
    _node(args)
    arqs = [os.path.join(out, f"{pre}{t}.jpg") for t in tempos]
    arqs = [a for a in arqs if os.path.isfile(a)]
    folha = os.path.join(out, "folha.jpg")
    n = len(arqs)
    cols = min(n, 8)
    ent = []
    for a in arqs:
        ent += ["-i", a]
    fonte = os.path.join(util.pasta_fontes(), "inter-latin-800-normal.ttf").replace("\\", "/").replace(":", "\\:")
    fg = "".join(f"[{k}:v]scale=240:-1,drawtext=fontfile='{fonte}':text='{tempos[k]}':x=6:y=6:fontsize=22:fontcolor=yellow:box=1:boxcolor=black[v{k}];"
                 for k in range(n))
    linhas = (n + cols - 1) // cols
    fg += "".join(f"[v{k}]" for k in range(n)) + f"xstack=inputs={n}:layout=" + "|".join(
        f"{(k % cols) * 240}_{(k // cols) * 427}" for k in range(n)) + f":fill=black[o]" if n > 1 else "[v0]null[o]"
    util.roda([*ent, "-filter_complex", fg, "-map", "[o]", "-frames:v", "1", folha])
    print(f"{n} quadros · folha: {util.relativo(folha)} ({cols}x{linhas})")
    return folha


def render(p, q="", saida=None):
    P = pasta(p)
    F = cfg(P)
    saida = saida or ("imagem" + ("-" + re.sub(r"\W+", "", q) if q else "") + ".mp4")
    destino = os.path.join(P, "saida", saida)
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    args = ["core/render/video.mjs", P, "--fps", str(F.get("fps", 30)), "--workers", "3", "--size", F.get("tamanho", "1080x1920"), "--out", destino]
    if q:
        args += ["--q", q]
    _node(args)
    print(f"render: {util.relativo(destino)} ({util.duracao(destino):.1f} s)")
    return destino


# ---------------------------------------------------------------- som (trilha + efeitos sintetizados, sem música de terceiros)
def som(p):
    import numpy as np
    from . import sons
    P = pasta(p)
    F = cfg(P)
    tl = util.le_json(os.path.join(P, "timeline.json"))
    A = tl["ancoras"]
    L = A.get("linhas", {})

    def T(x):
        if isinstance(x, (int, float)):
            return float(x)
        m = re.match(r"^(linha:|fim:)?([\w.]+?)([+-][\d.]+)?$", str(x))
        v = L[m.group(2)][0] if m.group(1) == "linha:" else L[m.group(2)][1] if m.group(1) == "fim:" else \
            float(m.group(2)) if re.match(r"^[\d.]+$", m.group(2)) else A[m.group(2)]
        return v + (float(m.group(3)) if m.group(3) else 0)

    SR = 48000
    dur = A["dur"] + 0.4
    N = int(dur * SR)
    rng = np.random.default_rng(9)
    vozw = os.path.join(P, "narracao", "narracao.wav")
    voz = util.le_audio(vozw, sr=SR).astype(np.float64) if os.path.isfile(vozw) else np.zeros(N)
    voz = np.pad(voz, (0, max(0, N - len(voz))))[:N]
    Sm = F.get("som", {})
    cortes = [T(x) for x in F.get("cortes", [])]
    congelas = [(T(s["de"]), T(s["ate"])) for s in F.get("filmagem", []) if s.get("congela")] + [(T(a), T(b)) for a, b in Sm.get("congelas", [])]
    voltas = [(T(s["de"]), T(s["ate"])) for s in F.get("filmagem", []) if s.get("volta")]
    gols = [T(x) for x in Sm.get("gols", [])]
    cartoes = [(T(c["de"]), T(c["ate"])) for c in F.get("cenas", []) if c.get("tipo") == "cartao"]
    campo = [(T(c["de"]), T(c["ate"])) for c in F.get("cenas", []) if c.get("tipo") == "filmagem"] if Sm.get("torcida", True) else []

    def env(n, k):
        return np.exp(-np.arange(n) / SR * k)

    def soma(buf, x, onde, ganho):
        i = int(onde * SR)
        if i >= N or i + len(x) <= 0:
            return
        if i < 0:
            x, i = x[-i:], 0
        j = min(N, i + len(x))
        buf[i:j] += ganho * x[:j - i]

    def mm(x, n):
        n = max(1, int(n))
        c = np.cumsum(np.concatenate([[0.0], x]))
        y = (c[n:] - c[:-n]) / n
        pad = n // 2
        return np.concatenate([np.full(pad, y[0]), y, np.full(len(x) - len(y) - pad, y[-1])])

    hz = lambda m: 440 * 2 ** ((m - 69) / 12)  # noqa: E731
    nk = int(.32 * SR)
    kick = np.sin(2 * np.pi * np.cumsum(48 + 110 * env(nk, 30)) / SR) * env(nk, 10)
    ns = int(.2 * SR)
    caixa = rng.standard_normal(ns) * env(ns, 22) * .7 + np.sin(2 * np.pi * 190 * np.arange(ns) / SR) * env(ns, 30) * .5
    nh = int(.045 * SR)
    hat = np.diff(rng.standard_normal(nh) * env(nh, 110), prepend=0)

    def metal(notas, d, brilho=6):
        n = int(d * SR)
        tt = np.arange(n) / SR
        x = sum(np.sin(2 * np.pi * hz(m) * h * tt + h) / h ** 1.1 for m in notas for h in range(1, brilho + 1))
        return x * np.minimum(1, tt / .012) * np.exp(-tt * 3.2) / len(notas) * .35

    def baixo(m, d):
        n = int(d * SR)
        tt = np.arange(n) / SR
        return np.tanh(2.2 * np.sin(2 * np.pi * hz(m) * tt)) * np.minimum(1, tt / .005) * np.exp(-tt * 4) * .5

    def timp(m=38, d=1.2):
        n = int(d * SR)
        tt = np.arange(n) / SR
        return (np.sin(2 * np.pi * hz(m) * tt) + .5 * np.sin(2 * np.pi * hz(m) * 1.5 * tt)) * np.exp(-tt * 3.5) * .7

    parado = lambda x: any(a - .02 <= x < b for a, b in congelas + voltas)  # noqa: E731
    leve = lambda x: any(a <= x < b for a, b in cartoes)  # noqa: E731
    bpm = Sm.get("bpm", 120)
    bt = 60 / bpm
    PROG = Sm.get("acordes", [38, 34, 41, 36])
    mus = np.zeros(N)
    b = 0
    while b * bt < A["dur"] - .4:
        x = b * bt
        if not parado(x):
            soma(mus, kick, x, .35 if leve(x) and b % 4 not in (0, 2) else .55)
            if b % 2 == 1:
                soma(mus, caixa, x, .32)
            soma(mus, hat, x + bt / 2, .16)
            soma(mus, hat, x, .1)
            r = PROG[(b // 8) % len(PROG)]
            soma(mus, baixo(r, bt * .9), x, .5)
            if b % 2 == 1:
                soma(mus, baixo(r + 12, bt * .4), x + bt / 2, .3)
            if b % 8 == 0 and not leve(x):
                soma(mus, metal([r + 24, r + 27, r + 31], .35), x, .35)
        else:
            soma(mus, hat, x + bt / 2, .12)
        b += 1
    obt = np.concatenate([rng.standard_normal(int(.012 * SR)) * .9, np.zeros(int(.03 * SR)), rng.standard_normal(int(.02 * SR)) * .5])
    for a, _ in congelas:
        soma(mus, metal([62, 65, 69, 74], .9, 8), a, .6)
        soma(mus, timp(), a, .55)
        soma(mus, kick, a, .7)
        soma(mus, obt, a + .01, .5)
    for gx in gols:
        soma(mus, metal([50, 57, 62, 66, 69], 2.2, 9), gx, .9)
        nc = int(2 * SR)
        soma(mus, np.diff(rng.standard_normal(nc), prepend=0) * env(nc, 2.5), gx, .35)
    f0 = int((A["dur"] - 2.2) * SR)
    mus[f0:] *= np.linspace(1, 0, N - f0) ** 1.5
    # torcida sintetizada nas cenas de jogo, abafada na congelada, rugido no gol
    tor = np.zeros(N)
    if campo:
        tor = mm(rng.standard_normal(N), 16) * 2.5 + .3 * mm(rng.standard_normal(N), 4)
        cm = np.zeros(N)
        for a, b2 in campo:
            cm[int(a * SR):int(b2 * SR)] = 1
        cm = mm(cm, .3 * SR)
        nv = np.full(N, .10)
        for a, b2 in congelas:
            nv[int(a * SR):int(b2 * SR)] = .05
        for gx in gols:
            i0 = int(gx * SR)
            n2 = min(N - i0, int(3 * SR))
            nv[i0:i0 + n2] += .45 * np.exp(-np.arange(n2) / SR * 1.1) * np.minimum(1, np.arange(n2) / (.08 * SR))
        tor = tor * mm(nv, 2400) * cm
    # ducking pela voz
    blk = int(.05 * SR)
    nb = N // blk
    ev = np.sqrt((voz[:nb * blk].reshape(nb, blk) ** 2).mean(1))
    ev = mm(ev / (ev.max() + 1e-9), 6)
    duck = np.interp(np.arange(N), np.arange(nb) * blk + blk / 2, 1 - .45 * np.clip(ev * 2.2, 0, 1))
    mus *= duck * Sm.get("volume_trilha", .34)
    tor *= duck * .5 + .5
    # efeitos
    S = sons.garantir()
    fx = np.zeros(N)
    cache = {}

    def ef(nome, onde, ganho=.45):
        if nome not in cache:
            cache[nome] = util.le_audio(os.path.join(S, nome if nome.endswith(".wav") else nome + ".wav"), sr=SR).astype(np.float64)
        soma(fx, cache[nome], onde, ganho)

    for c in cortes:
        ef("whoosh-curto", c - .2, .5)
    for a, b2 in voltas:
        n = int((b2 - a) * SR)
        tt = np.arange(n) / SR
        soma(fx, np.sin(2 * np.pi * np.cumsum(900 - 650 * tt / max(.01, b2 - a)) / SR) * .35, a, .6)
    for d in F.get("desenhos", []):
        if d.get("tipo") in ("seta", "curva"):
            n = int(.6 * SR)
            x = np.diff(np.diff(rng.standard_normal(n), prepend=0), prepend=0) * (.6 + .4 * np.sin(2 * np.pi * 38 * np.arange(n) / SR)) * .25
            soma(fx, x * np.minimum(1, np.arange(n) / 400), T(d["de"]), .9)
        elif d.get("tipo") == "anel":
            ef("pop", T(d["de"]), .45)
        elif d.get("tipo") in ("etiqueta", "tag"):
            ef("clique", T(d["de"]), .45)
    for item in Sm.get("efeitos", []):
        ef(item[1], T(item[0]), item[2] if len(item) > 2 else .45)
    mix = voz + mus + tor + fx * .7
    mix = mix / (np.abs(mix).max() + 1e-9) * .89
    os.makedirs(os.path.join(P, "saida"), exist_ok=True)
    with wave.open(os.path.join(P, "saida", "mix.wav"), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.stack([mix, mix], 1) * 32767).astype("<i2").tobytes())
    print(f"som: saida/mix.wav · {dur:.1f} s · {len(congelas)} congeladas, {len(gols)} gols, {len(cortes)} cortes")


# ---------------------------------------------------------------- final (loudnorm 2 passadas) e capas
def final(p, video=None, nome=None, mix=None, abertura=True):
    P = pasta(p)
    F = util.le_json(os.path.join(P, "filme.json"), {}) or {}
    nome = nome or nome_saida(P, F)
    video = video or os.path.join(P, "saida", "imagem.mp4")
    mix = mix or os.path.join(P, "saida", "mix.wav")
    if abertura:  # vinheta / overlay de inscrição da marca (marca/<marca>/abertura/abertura.json)
        from . import abertura as ab
        r = ab.aplicar(P, F, F.get("marca"), video, mix, os.path.join(P, "saida", nome + ".srt"))
        if r:
            video, mix = r[0], r[1]
    r = subprocess.run([util.ffmpeg(), "-hide_banner", "-i", mix, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    m = json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1])
    ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
          f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=48000")
    out = os.path.join(P, "saida", nome + ".mp4")
    util.roda(["-i", video, "-i", mix, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", ln, "-c:a", "aac", "-b:a", "192k",
               "-shortest", "-movflags", "+faststart", out])
    r = subprocess.run([util.ffmpeg(), "-hide_banner", "-i", out, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    lufs = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
    print(f"final: {util.relativo(out)} · {util.duracao(out):.1f} s · {lufs[-1] if lufs else '?'} LUFS · {os.path.getsize(out) / 1e6:.0f} MB")
    return out


def _ttf(nome_woff):
    dst = os.path.join(KIT, "fontes", "ttf", nome_woff.replace(".woff2", ".ttf"))
    if not os.path.isfile(dst):
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        pac = "barlow-condensed" if nome_woff.startswith("barlow-condensed") else nome_woff.split("-latin")[0]
        src = os.path.join(RAIZ, "node_modules", "@fontsource", pac, "files", nome_woff.replace(".woff2", ".woff"))
        util.woff_pra_ttf(src, dst)  # o conversor lê WOFF (não WOFF2): usa o .woff do @fontsource
    return dst


def canal_da_marca(marca):
    """O canal.json cujo "marca" aponta pra marca/<marca> (433 → classico-433, neto-sports, 10-e-faixa...)."""
    alvo = f"marca/{marca}"
    pasta_canais = os.path.join(RAIZ, "canais")
    for c in sorted(os.listdir(pasta_canais)):
        j = util.le_json(os.path.join(pasta_canais, c, "canal.json")) or {}
        if str(j.get("marca", "")).replace("\\", "/").rstrip("/") == alvo:
            return j
    return {}


def capas(p):
    """filme.json "capas": [{"id": "a", "t": 36.3, "q": "real=1", "escurece": [y0, y1],
       "textos": [[txt, x, y, tam, "destaque"|"texto"|"apoio"|"preto", "fundo"?(cor), "fonte"?("titulo"|"frase")]],
       "youtube": {"recorte": [x, y, w, h], "textos": [...]}}]"""
    from PIL import Image, ImageDraw, ImageFont
    P = pasta(p)
    F = cfg(P)
    marca = canal_da_marca(F.get("marca", "433"))
    pal = marca.get("paleta", {})
    hexrgb = lambda h: tuple(int(h.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))  # noqa: E731
    CORES = {"destaque": hexrgb(pal.get("destaque", "#C8FF1F")), "apoio": hexrgb(pal.get("apoio", "#B5AFA6")),
             "base": hexrgb(pal.get("base", "#1E2227")), "texto": (244, 242, 238), "preto": (8, 12, 14)}
    fontes = {"titulo": _ttf("barlow-condensed-latin-900-italic.woff2"), "frase": _ttf("inter-latin-900-normal.woff2")}
    os.makedirs(os.path.join(P, "capas"), exist_ok=True)
    feitas = []
    for c in F.get("capas", []):
        quadros(p, [c["t"]], q=("limpo=1&" + c.get("q", "")).strip("&"))
        pre = "q_" + re.sub(r"\W+", "", ("limpo=1&" + c.get("q", "")).strip("&")) + "_"
        img = Image.open(os.path.join(P, "quadros", f"{pre}{c['t']}.jpg")).convert("RGB")

        def escreve(im, textos, esc=None):
            d = ImageDraw.Draw(im)
            if esc:
                d.rectangle((0, esc[0], im.width, esc[1]), fill=CORES["preto"])
            for tx in textos:
                txt, x, y, tam, cr = tx[:5]
                fundo = tx[5] if len(tx) > 5 else None
                f = ImageFont.truetype(fontes[tx[6] if len(tx) > 6 else "titulo"], tam)
                if fundo:
                    bb = d.textbbox((x, y), txt, font=f)
                    d.rectangle((bb[0] - 20, bb[1] - 12, bb[2] + 20, bb[3] + 14), fill=CORES.get(fundo, fundo))
                d.text((x, y), txt, font=f, fill=CORES.get(cr, cr))
            return im

        v = escreve(img.copy(), c.get("textos", []), c.get("escurece"))
        v.save(os.path.join(P, "capas", f"capa-{c['id']}-vertical-1080x1920.jpg"), quality=92)
        feitas.append(f"capa-{c['id']}-vertical")
        if c.get("youtube"):
            x, y, w, h = c["youtube"]["recorte"]
            yt = img.crop((x, y, x + w, y + h)).resize((1280, 720), Image.LANCZOS)
            escreve(yt, c["youtube"].get("textos", []), c["youtube"].get("escurece")).save(
                os.path.join(P, "capas", f"capa-{c['id']}-youtube-1280x720.jpg"), quality=92)
            feitas.append(f"capa-{c['id']}-youtube")
    print("capas: " + ", ".join(feitas) if feitas else "capas: nenhuma definida no filme.json")


# ---------------------------------------------------------------- tudo
def tudo(p):
    P = pasta(p)
    F = cfg(P)
    preparar(p)
    versoes = F.get("versoes") or [{"nome": nome_saida(P, F), "q": ""}]
    som(p)
    for v in versoes:
        q = v.get("q", "")
        img = render(p, q)
        final(p, img, v["nome"])
    capas(p)
    if os.path.isfile(os.path.join(P, "publicacao.md")):
        from . import publicar
        publicar.conferir([P])
    try:
        from . import custos
        r = custos.resumo(P)
        print(f"custo até aqui: US$ {r['usd_total']:.2f} (R$ {r['brl_total']:.2f})")
    except Exception:  # noqa: BLE001
        pass


def main(args, opcao):
    if not args:
        print(__doc__)
        return
    cmd, resto = args[0], args[1:]
    if cmd == "novo":
        return novo(resto[0], opcao("marca", "433"))
    if cmd == "preparar":
        return preparar(resto[0])
    if cmd == "quadros":
        return quadros(resto[0], [float(x) if "." in x else int(x) for x in resto[1:]], opcao("q", ""))
    if cmd == "render":
        return render(resto[0], opcao("q", ""), opcao("saida"))
    if cmd == "som":
        return som(resto[0])
    if cmd == "final":
        return final(resto[0], opcao("video"), opcao("nome"), abertura="--sem-abertura" not in sys.argv)
    if cmd == "capas":
        return capas(resto[0])
    if cmd == "tudo":
        return tudo(resto[0])
    print(__doc__)
