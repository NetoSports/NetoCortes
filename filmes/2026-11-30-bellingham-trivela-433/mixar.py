"""Som do telestrator: groove sintetizado de ~120 BPM que PARA nas congeladas (stab + tímpano + obturador, só chimbal),
torcida sintetizada, rabisco de marcador, whoosh nos wipes, fita voltando e o rugido do gol. Narração por cima com
ducking. -> saida/mix.wav (+ faixas separadas)"""
import json
import os
import sys
import wave

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, "F:/NetoCortes")
from motor import sons, util  # noqa: E402

SR = 48000
# voz nova (Will, 30/11): os eventos continuam no tempo da voz antiga (timeline-daniel.json) e são levados pro
# tempo novo pelo warp.json (palavra a palavra), igual ao index.html.
A = json.load(open(os.path.join(AQUI, "timeline-daniel.json"), encoding="utf-8"))["ancoras"]
_WP = json.load(open(os.path.join(AQUI, "warp.json"), encoding="utf-8"))
_NOVO = np.array([p[0] for p in _WP["novo_para_antigo"]]); _ANT = np.array([p[1] for p in _WP["novo_para_antigo"]])
Wi = lambda x: float(np.interp(x, _ANT, _NOVO)) if x <= _ANT[-1] else float(_NOVO[-1] + x - _ANT[-1])  # noqa: E731
W = lambda x: float(np.interp(x, _NOVO, _ANT))  # noqa: E731
L = A["linhas"]
DUR = _WP["dur_novo"] + 0.4
N = int(DUR * SR)
t = np.arange(N) / SR
rng = np.random.default_rng(9)


def le_wav(p):
    return util.le_audio(p, sr=SR).astype(np.float64)


voz = le_wav(os.path.join(AQUI, "narracao", "narracao.wav"))
voz = np.pad(voz, (0, max(0, N - len(voz))))[:N]

CORTES = [3.72, 9.42, 16.6, 20.3, 40.62, 43.47, 54.55]
CONGELA = [(0.0, A["h_isso"]), (A["f1_area"], A["f2_primeira"]), (A["f2_toque"], A["f2_levantar"]), (32.66, 36.78)]
VOLTA = (25.82, 26.42)
GOLS = [A["h_isso"] + .62, A["g_trave"]]


def parado(x):
    return any(a - .02 <= x < b for a, b in CONGELA) or VOLTA[0] <= x < VOLTA[1]


def env(n, k):
    return np.exp(-np.arange(n) / SR * k)


def media_movel(x, n):
    n = max(1, int(n)); c = np.cumsum(np.concatenate([np.zeros(1), x]))
    y = (c[n:] - c[:-n]) / n
    pad = n // 2
    return np.concatenate([np.full(pad, y[0]), y, np.full(len(x) - len(y) - pad, y[-1])])


def ruido(n):
    return rng.standard_normal(n)


def passa_baixa(x, a):
    try:
        from scipy.signal import lfilter
        return lfilter([a], [1, a - 1], x)
    except ImportError:  # sem scipy: média móvel aproximada
        return media_movel(x, 1 / a)


def soma(buf, sinal, onde, ganho):  # onde no tempo antigo
    soma_n(buf, sinal, Wi(onde), ganho)


def si(x):  # tempo antigo -> índice de amostra no tempo novo
    return max(0, min(N, int(Wi(x) * SR)))


def soma_n(buf, sinal, onde, ganho):  # onde no tempo novo
    i = int(onde * SR)
    if i >= N or i + len(sinal) <= 0:
        return
    if i < 0:
        sinal, i = sinal[-i:], 0
    j = min(N, i + len(sinal))
    buf[i:j] += ganho * sinal[:j - i]


hz = lambda m: 440 * 2 ** ((m - 69) / 12)  # noqa: E731

# ---------------------------------------------------------------- instrumentos
nk = int(.32 * SR)
kick = np.sin(2 * np.pi * np.cumsum(48 + 110 * env(nk, 30)) / SR) * env(nk, 10)
ns = int(.2 * SR)
caixa = (ruido(ns) * env(ns, 22) * .7 + np.sin(2 * np.pi * 190 * np.arange(ns) / SR) * env(ns, 30) * .5)
nh = int(.045 * SR)
hat = np.diff(ruido(nh) * env(nh, 110), prepend=0)


def metal(notas, dur, ataque=.012, brilho=6):
    n = int(dur * SR); tt = np.arange(n) / SR; x = np.zeros(n)
    for m in notas:
        f = hz(m)
        for h in range(1, brilho + 1):
            x += np.sin(2 * np.pi * f * h * tt + h) / h ** 1.1
    e = np.minimum(1, tt / ataque) * np.exp(-tt * 3.2)
    return x * e / len(notas) * .35


def timpano(m=40, dur=1.2):
    n = int(dur * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * hz(m) * tt) + .5 * np.sin(2 * np.pi * hz(m) * 1.5 * tt)) * np.exp(-tt * 3.5) * .7


def baixo_nota(m, dur):
    n = int(dur * SR); tt = np.arange(n) / SR
    return np.tanh(2.2 * np.sin(2 * np.pi * hz(m) * tt)) * np.minimum(1, tt / .005) * np.exp(-tt * 4) * .5


obturador = np.concatenate([ruido(int(.012 * SR)) * .9, np.zeros(int(.03 * SR)), ruido(int(.02 * SR)) * env(int(.02 * SR), 80) * .7])

# ---------------------------------------------------------------- groove (120 BPM, Ré menor: Dm Bb F C)
BPM = 120
bt = 60 / BPM
PROG = [38, 34, 41, 36]
mus = np.zeros(N)
fim = DUR - .8
b = 0
while b * bt < fim:
    xn = b * bt  # batida no tempo novo (andamento constante); as condições olham o tempo antigo
    x = W(xn)
    if x >= .0 and not parado(x):
        board = 3.72 <= x < 20.3 or 40.62 <= x < 54.55
        soma_n(mus, kick, xn, .55 if b % 4 in (0, 2) or not board else .35)
        if b % 2 == 1:
            soma_n(mus, caixa, xn, .32)
        soma_n(mus, hat, xn + bt / 2, .16)
        soma_n(mus, hat, xn, .1)
        raiz = PROG[(b // 8) % 4]
        soma_n(mus, baixo_nota(raiz, bt * .9), xn, .5)
        if b % 2 == 1:
            soma_n(mus, baixo_nota(raiz + 12, bt * .4), xn + bt / 2, .3)
        if b % 8 == 0 and not board:
            soma_n(mus, metal([raiz + 24, raiz + 27, raiz + 31], .35), xn, .35)  # stab de metais
    elif parado(x):
        soma_n(mus, hat, xn + bt / 2, .12)  # só o chimbal fechado
    b += 1
# congeladas: stab + tímpano + pancada grave + obturador
for a, _ in CONGELA:
    soma(mus, metal([62, 65, 69, 74], .9, brilho=8), a, .6)
    soma(mus, timpano(38), a, .55)
    soma(mus, kick, a, .7)
    soma(mus, obturador, a + .01, .5)
# gols: acorde grande + prato + "glockenspiel"
for gx in GOLS:
    soma(mus, metal([50, 57, 62, 66, 69], 2.2, brilho=9), gx, .9)
    nc = int(2.0 * SR); soma(mus, np.diff(ruido(nc), prepend=0) * env(nc, 2.5), gx, .35)
    for k, m in enumerate((86, 90, 93, 98)):
        nn = int(.6 * SR); tt = np.arange(nn) / SR; soma(mus, np.sin(2 * np.pi * hz(m) * tt) * np.exp(-tt * 6) * .3, gx + .08 * k, 1)
# placar 5x1 no fim
soma(mus, metal([50, 57, 62, 66], 1.6, brilho=8), A["d_5"], .7)
# fade no fim
f0 = int((DUR - .4 - 2.2) * SR)
mus[f0:] *= np.linspace(1, 0, N - f0) ** 1.5

# ---------------------------------------------------------------- torcida (só nas cenas de campo)
# vozes sintetizadas (torcida.py): murmúrio, rugido nos gols e "uuuh" nas defesas. Antes era ruído (soava chiado).
sys.path.insert(0, AQUI)
import torcida as TC  # noqa: E402
rt = np.random.default_rng(5)
mur = TC.murmurio(DUR, rt)
mur = np.pad(mur, (0, max(0, N - len(mur))))[:N]
camp = np.zeros(N)
for a, b2 in ((0, 3.72), (20.3, 40.62), (54.55, 1e9)):
    camp[si(a):si(b2)] = 1
camp = media_movel(camp, .3 * SR)
nivel = np.full(N, 1.0)
for a, b2 in CONGELA:  # na congelada a torcida baixa (vira fundo)
    nivel[si(a):si(b2)] = .45
nivel = media_movel(nivel, 2400)
tor = mur * .32 * nivel
for gx in GOLS:
    soma(tor, TC.rugido(3.6, rt), gx - .05, 1.0)
for x in (21.9, 24.62):  # "uuuh" dos chutes defendidos
    soma(tor, TC.uuuh(1.5, rt), x, .5)
tor = tor * camp * .78

# ---------------------------------------------------------------- ducking da música
blk = int(.05 * SR); nb = N // blk
ev = np.sqrt((voz[:nb * blk].reshape(nb, blk) ** 2).mean(1)); ev = ev / (ev.max() + 1e-9)
ev = np.convolve(ev, np.ones(6) / 6, mode="same")
duck = np.interp(np.arange(N), np.arange(nb) * blk + blk / 2, 1 - .45 * np.clip(ev * 2.2, 0, 1))
mus *= duck * .34
tor *= (duck * .5 + .5)

# ---------------------------------------------------------------- efeitos
S = sons.garantir()
fx = np.zeros(N)


def efeito(nome, onde, ganho):
    soma(fx, le_wav(os.path.join(S, nome)) if isinstance(nome, str) else nome, onde, ganho)


def rabisco(dur):
    n = int(dur * SR); x = ruido(n)
    x = np.diff(np.diff(x, prepend=0), prepend=0)  # agudo (2-5 kHz aproximado)
    flutter = .6 + .4 * np.sin(2 * np.pi * 38 * np.arange(n) / SR)
    return x * flutter * np.minimum(1, np.arange(n) / 400) * np.minimum(1, (n - np.arange(n)) / 1200) * .25


def fita(dur):
    n = int(dur * SR); tt = np.arange(n) / SR
    f = 900 - 650 * tt / dur
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * .35 * np.minimum(1, tt / .03) + ruido(n) * .05


for c in CORTES:
    efeito("whoosh-curto.wav", c - .2, .5)
efeito(fita(.6), VOLTA[0], .6)
for x, d in ((A["f1_area"] + .55, .7), (A["f2_toque"] + .2, .55), (A["f3_direito"], .8), (A["f3_23"] - .15, .6), (A["d_bell"] - .1, .6), (A["d_bell"] + .2, .5)):
    efeito(rabisco(d), x, .9)
for x in (.2, A["f1_area"] + .15, 32.75):
    efeito("pop.wav", x, .45)
for x in (.55, A["f1_area"] + .9, A["f2_toque"] + .5, A["f3_trivela"], A["l_60"]):
    efeito("clique.wav", x, .45)
for x in (A["m_psv"], A["e_valv"], A["s_bell"], A["c_nao"], A["d_atrop"], A["x_comenta"], A["x_433"]):
    efeito("impacto.wav", x, .4)
for x in (A["d_mbappe"], A["d_75"], A["d_vini"]):
    efeito("pop.wav", x, .4)
efeito("impacto.wav", A["f3_23"] + .25, .45)
# chutes (batida seca na bola)
nb2 = int(.06 * SR); chute = (np.sin(2 * np.pi * 120 * np.arange(nb2) / SR) + ruido(nb2) * .5) * env(nb2, 60)
chute *= np.minimum(1, np.arange(nb2) / (.004 * SR))  # ataque de 4 ms (sem isso o AAC estoura o pico)
for x in (21.9, 24.62, A["f2_levantar"] + 1.0):
    efeito(chute, x, .7)

mix = voz * 1.0 + mus + tor + fx * .7
mix = mix / (np.abs(mix).max() + 1e-9) * .89
st = np.stack([mix, mix], 1)
os.makedirs(os.path.join(AQUI, "saida"), exist_ok=True)
with wave.open(os.path.join(AQUI, "saida", "mix.wav"), "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype("<i2").tobytes())
for nome, x in (("voz", voz), ("trilha", mus), ("torcida", tor), ("efeitos", fx * .7)):
    with wave.open(os.path.join(AQUI, "saida", f"faixa-{nome}.wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())
print(f"saida/mix.wav · {DUR:.1f} s")
