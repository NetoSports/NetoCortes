"""Efeitos sonoros sintetizados aqui mesmo (sem arquivo de terceiros): whoosh, impacto, clique, pop, riser, clique de mouse."""
import os
import wave

from . import util

SR = 48000


def _grava(nome, x):
    import numpy as np
    os.makedirs(util.SONS, exist_ok=True)
    x = np.clip(x / (np.abs(x).max() + 1e-9) * 0.9, -1, 1)
    st = np.stack([x, x], 1)
    with wave.open(os.path.join(util.SONS, nome), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((st * 32767).astype("<i2").tobytes())


def _ruido_filtrado(n, corte_ini, corte_fim, rng):
    """Ruído branco com passa-baixa de 1 polo que varre de corte_ini a corte_fim (Hz)."""
    import numpy as np
    r = rng.standard_normal(n)
    fc = np.geomspace(corte_ini, corte_fim, n)
    a = np.exp(-2 * np.pi * fc / SR)
    y = np.zeros(n)
    acc = 0.0
    for i in range(n):
        acc = a[i] * acc + (1 - a[i]) * r[i]
        y[i] = acc
    return y


def gerar():
    import numpy as np
    rng = np.random.default_rng(7)
    # whoosh: ruído que abre e fecha
    for nome, dur in (("whoosh.wav", 0.55), ("whoosh-curto.wav", 0.28)):
        n = int(SR * dur)
        t = np.linspace(0, 1, n)
        env = np.sin(np.pi * t) ** 2
        _grava(nome, _ruido_filtrado(n, 300, 6000, rng) * env)
    # impacto: grave que desce + estalo
    n = int(SR * 0.7)
    t = np.arange(n) / SR
    f = 110 * np.exp(-t * 6) + 38
    grave = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 5.5)
    estalo = rng.standard_normal(n) * np.exp(-t * 60) * 0.35
    _grava("impacto.wav", grave + estalo)
    # clique
    n = int(SR * 0.06)
    t = np.arange(n) / SR
    _grava("clique.wav", np.sin(2 * np.pi * 2200 * t) * np.exp(-t * 120) + rng.standard_normal(n) * np.exp(-t * 300) * 0.3)
    # pop
    n = int(SR * 0.12)
    t = np.arange(n) / SR
    f = 900 * np.exp(-t * 25) + 300
    _grava("pop.wav", np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 30))
    # riser: ruído + tom subindo, corta seco
    n = int(SR * 1.6)
    t = np.linspace(0, 1, n)
    tom = np.sin(2 * np.pi * np.cumsum(200 + 900 * t ** 2) / SR) * 0.4
    _grava("riser.wav", (_ruido_filtrado(n, 200, 9000, rng) + tom) * t ** 1.8)
    _grava("clique-mouse.wav", _clique_mouse(rng))


def _clique_mouse(rng):
    """Clique de mouse: o aperto (estalo seco com corpo de plástico) e, 85 ms depois, a soltura mais fraca."""
    import numpy as np
    n = int(SR * 0.2)
    x = np.zeros(n)
    for t0, forca in ((0.004, 1.0), (0.089, 0.45)):
        i0 = int(SR * t0)
        m = int(SR * 0.03)
        t = np.arange(m) / SR
        estalo = rng.standard_normal(m) * np.exp(-t * 900)
        corpo = (np.sin(2 * np.pi * 1700 * t) * 0.6 + np.sin(2 * np.pi * 3900 * t) * 0.35) * np.exp(-t * 380)
        baque = np.sin(2 * np.pi * 240 * t) * np.exp(-t * 160) * 0.5
        x[i0:i0 + m] += (estalo * 0.8 + corpo + baque) * forca
    return x


def garantir():
    precisa = ("whoosh.wav", "whoosh-curto.wav", "impacto.wav", "clique.wav", "pop.wav", "riser.wav", "clique-mouse.wav")
    if not all(os.path.isfile(os.path.join(util.SONS, n)) for n in precisa):
        gerar()
    return util.SONS
