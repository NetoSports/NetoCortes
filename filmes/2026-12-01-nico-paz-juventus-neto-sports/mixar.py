"""Som do telestrator (Nico Paz): groove sintetizado de ~120 BPM que PARA nas congeladas (stab + tímpano + obturador,
só chimbal), torcida sintetizada nas cenas de imagem real, rabisco de marcador, whoosh nos wipes e o rugido dos gols.
Nenhum áudio dos vídeos originais entra. Narração por cima com ducking. -> saida/mix.wav (+ faixas separadas)"""
import json
import os
import sys
import wave

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, "F:/NetoCortes")
from motor import sons, util  # noqa: E402

SR = 48000
A = json.load(open(os.path.join(AQUI, "timeline.json"), encoding="utf-8"))["ancoras"]
L = A["linhas"]
DUR = A["dur"] + 0.4
N = int(DUR * SR)
rng = np.random.default_rng(11)


def le_wav(p):
    return util.le_audio(p, sr=SR).astype(np.float64)


voz = le_wav(os.path.join(AQUI, "narracao", "narracao.wav"))
voz = np.pad(voz, (0, max(0, N - len(voz))))[:N]

# os mesmos cortes do index.html (meio do respiro entre as falas)
meio = lambda a, b: (L[a][1] + L[b][0]) / 2  # noqa: E731
C = {f"c{i}": meio(f"{i:02d}", f"{i + 1:02d}") for i in range(1, 11)}
CORTES = [C[k] for k in ("c1", "c2", "c3", "c5", "c6", "c9", "c10")]
CONGELA = [(0.0, A["h_depois"] - .05), (A["f_area"] - .2, A["f_bate"] + .4), (A["l_mas"], A["l_1"]),
           (A["c_80"], A["c_nico"]), (A["c_levanta"], A["c_cima"] - .1), (A["a_chao"], A["a_espera"]),
           (A["a_ajeita"], A["a_douv"] - .15)]
GOLS = [A["l_1"], A["g_3"]]
REAL = [(0, C["c1"]), (C["c3"], C["c5"]), (C["c6"], C["c9"])]  # cenas com imagem de jogo


def parado(x):
    return any(a - .02 <= x < b for a, b in CONGELA)


def em_cartao(x):
    return not any(a <= x < b for a, b in REAL)


def env(n, k):
    return np.exp(-np.arange(n) / SR * k)


def media_movel(x, n):
    n = max(1, int(n))
    c = np.cumsum(np.concatenate([np.zeros(1), x]))
    y = (c[n:] - c[:-n]) / n
    pad = n // 2
    return np.concatenate([np.full(pad, y[0]), y, np.full(len(x) - len(y) - pad, y[-1])])


def ruido(n):
    return rng.standard_normal(n)


def passa_baixa(x, a):
    try:
        from scipy.signal import lfilter
        return lfilter([a], [1, a - 1], x)
    except ImportError:
        return media_movel(x, 1 / a)


def soma(buf, sinal, onde, ganho):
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

# ---------------------------------------------------------------- groove (120 BPM, Mi menor: Em C G D)
BPM = 120
bt = 60 / BPM
PROG = [40, 36, 43, 38]
mus = np.zeros(N)
fim = A["dur"] - .4
b = 0
while b * bt < fim:
    x = b * bt
    if not parado(x):
        board = em_cartao(x)
        soma(mus, kick, x, .55 if b % 4 in (0, 2) or not board else .35)
        if b % 2 == 1:
            soma(mus, caixa, x, .32)
        soma(mus, hat, x + bt / 2, .16)
        soma(mus, hat, x, .1)
        raiz = PROG[(b // 8) % 4]
        soma(mus, baixo_nota(raiz, bt * .9), x, .5)
        if b % 2 == 1:
            soma(mus, baixo_nota(raiz + 12, bt * .4), x + bt / 2, .3)
        if b % 8 == 0 and not board:
            soma(mus, metal([raiz + 24, raiz + 27, raiz + 31], .35), x, .35)
    else:
        soma(mus, hat, x + bt / 2, .12)
    b += 1
for a, _ in CONGELA:
    soma(mus, metal([64, 67, 71, 76], .9, brilho=8), a, .6)
    soma(mus, timpano(40), a, .55)
    soma(mus, kick, a, .7)
    soma(mus, obturador, a + .01, .5)
for gx in GOLS:
    soma(mus, metal([52, 59, 64, 68, 71], 2.2, brilho=9), gx, .9)
    nc = int(2.0 * SR); soma(mus, np.diff(ruido(nc), prepend=0) * env(nc, 2.5), gx, .35)
    for k, m in enumerate((88, 92, 95, 100)):
        nn = int(.6 * SR); tt = np.arange(nn) / SR; soma(mus, np.sin(2 * np.pi * hz(m) * tt) * np.exp(-tt * 6) * .3, gx + .08 * k, 1)
soma(mus, metal([52, 59, 64, 68], 1.6, brilho=8), A["p_juve"] - .2, .6)  # 3 x 0 no cartão
f0 = int((A["dur"] - 2.2) * SR)
mus[f0:] *= np.linspace(1, 0, N - f0) ** 1.5

# ---------------------------------------------------------------- torcida (só nas cenas de imagem de jogo)
# vozes sintetizadas (torcida.py): murmúrio de estádio, rugido nos gols e "uuuh" nos lances bonitos.
# Antes era ruído filtrado, que soava como chiado.
sys.path.insert(0, AQUI)
import torcida as TC  # noqa: E402
rt = np.random.default_rng(5)
mur = TC.murmurio(DUR, rt)
mur = np.pad(mur, (0, max(0, N - len(mur))))[:N]
camp = np.zeros(N)
for a, b2 in REAL:
    camp[int(a * SR):int(b2 * SR)] = 1
camp = media_movel(camp, .3 * SR)
nivel = np.full(N, 1.0)
for a, b2 in CONGELA:  # na congelada a torcida baixa (vira fundo)
    nivel[int(a * SR):int(b2 * SR)] = .45
nivel = media_movel(nivel, 2400)
tor = mur * .32 * nivel
for gx in GOLS:
    soma(tor, TC.rugido(3.6, rt), gx - .05, 1.0)
for x in (A["c_cima"], A["a_douv"]):  # "uuuh" do chapéu e da cabeçada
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
    x = np.diff(np.diff(x, prepend=0), prepend=0)
    flutter = .6 + .4 * np.sin(2 * np.pi * 38 * np.arange(n) / SR)
    return x * flutter * np.minimum(1, np.arange(n) / 400) * np.minimum(1, (n - np.arange(n)) / 1200) * .25


for c in CORTES:
    efeito("whoosh-curto.wav", c - .2, .5)
for x, d in ((.6, .8), (A["f_cruz"] - .3, .7), (A["f_bate"] - .4, .55), (A["c_levanta"] + .5, .7),
             (A["a_chao"] + .2, .5), (A["a_cabeca"], .6), (A["t_8"] - .1, .6)):
    efeito(rabisco(d), x, .9)
for x in (0.05, A["f_area"] - .2, A["l_mas"] + .05, A["c_80"] + .05, A["c_levanta"] + .05, A["a_chao"] + .05, A["a_ajeita"] + .05):
    efeito("pop.wav", x, .45)
for x in (.3, A["f_acresc"], A["f_area"] + .2, A["l_passado"] - .2, A["c_80"] - .1, A["c_levanta"] + .3, A["a_ajeita"] + .1, A["g_quicar"] - .2):
    efeito("clique.wav", x, .45)
for x in (A["p_juve"] - .2, A["v_kolo"] - .2, A["v_5"] - .1, A["d_douv"] - .1, A["t_como"] - .1, A["t_juve"] - .1,
          A["x_22"] - .1, A["x_usa"] - .1, A["x_comenta"], A["x_433"]):
    efeito("impacto.wav", x, .4)
for x in (A["v_expulso"], A["p_nico"], A["t_8"] + .1):
    efeito("pop.wav", x, .4)
# toques na bola: falta, chapéu (antes da congelada), cabeçada, voleio
nb2 = int(.06 * SR); toque = (np.sin(2 * np.pi * 120 * np.arange(nb2) / SR) + ruido(nb2) * .5) * env(nb2, 60)
toque *= np.minimum(1, np.arange(nb2) / (.004 * SR))  # ataque de 4 ms (sem isso o AAC estoura o pico)
kick_falta = A["f_bate"] + .4 + (10 / 52) * (C["c4"] - A["f_bate"] - .4)
for x, gn in ((kick_falta, .75), (A["c_levanta"] - .03, .45), (A["a_ajeita"] - .03, .4), (A["g_canhota"], .8)):
    efeito(toque, x, gn)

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
