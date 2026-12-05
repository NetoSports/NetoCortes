"""Torcida sintetizada "de gente": em vez de ruído filtrado (que soa como chiado), soma muitas vozes humanas
aproximadas: cada voz é um pulso glotal (dente de serra com vibrato e jitter) passando por formantes de vogal
(a, é, ô, u), com sílabas (envelope de 3 a 7 Hz) e respiração. Tudo vai pra uma reverberação de estádio (cauda de
ruído com decaimento, aplicada por FFT) e um passa-baixa em ~3,5 kHz pra não sobrar chiado.

    murmurio(dur, rng)          -> fundo de estádio (vozes soltas, conversa, assobios raros), 48 kHz
    rugido(dur, rng)            -> explosão de gol: vozes subindo pra "ahhh"/"ôôô" sustentado, mais alto
    uuuh(dur, rng)              -> "uuuh" de chance perdida/lance bonito (vogal u, pitch caindo)

Uso: from torcida import murmurio, rugido, uuuh (gera a 16 kHz e sobe pra 48 kHz)."""
import numpy as np
from scipy.signal import butter, fftconvolve, lfilter, resample_poly, sosfilt

SR_IN = 16000
SR = 48000
VOGAIS = {  # (F1, F2, F3) Hz, voz masculina adulta
    "a": (750, 1250, 2500), "e": (500, 1800, 2500), "o": (480, 900, 2400), "u": (330, 800, 2300), "eh": (600, 1650, 2450),
}


def _formante(x, f, bw, sr=SR_IN):
    r = np.exp(-np.pi * bw / sr)
    th = 2 * np.pi * f / sr
    return lfilter([1 - r], [1, -2 * r * np.cos(th), r * r], x)


def _voz(n, rng, f0, vogal, silabas=True, subida=0.0, sr=SR_IN):
    t = np.arange(n) / sr
    vib = 1 + .02 * np.sin(2 * np.pi * rng.uniform(4, 6) * t + rng.uniform(0, 6)) + .01 * rng.standard_normal(n).cumsum() / np.sqrt(n)
    f = f0 * vib * (1 + subida * np.minimum(1, t / max(t[-1], 1e-6)))
    fase = np.cumsum(f) / sr
    glote = 2 * (fase % 1) - 1
    glote = glote + .25 * rng.standard_normal(n)  # soprosidade
    F1, F2, F3 = VOGAIS[vogal]
    k = rng.uniform(.9, 1.15)
    y = _formante(glote, F1 * k, 90) + 1.6 * _formante(glote, F2 * k, 120) + 1.1 * _formante(glote, F3 * k, 170)
    if silabas:  # sílabas: envelope de 3 a 7 Hz, com pausas
        ritmo = rng.uniform(3, 7)
        env = np.clip(np.sin(2 * np.pi * ritmo * t + rng.uniform(0, 6)), 0, None) ** 1.5
        frase = (np.sin(2 * np.pi * rng.uniform(.15, .5) * t + rng.uniform(0, 6)) > -.2).astype(float)
        frase = np.convolve(frase, np.ones(800) / 800, mode="same")  # janela curta (50 ms): ok
        y *= env * frase
    return y


def _estadio(x, rng, cauda=1.6, sr=SR_IN):
    n = int(cauda * sr)
    ir = rng.standard_normal(n) * np.exp(-np.arange(n) / sr * 3.2)
    ir[:int(.02 * sr)] *= np.linspace(0, 1, int(.02 * sr))
    ir /= np.sqrt((ir ** 2).sum())
    molhado = fftconvolve(x, ir)[:len(x)]
    return .45 * x + .9 * molhado


def _final(x):
    x = sosfilt(butter(4, [150, 3800], btype="band", fs=SR_IN, output="sos"), x)
    x = x + 2.2 * sosfilt(butter(2, [900, 3000], btype="band", fs=SR_IN, output="sos"), x)  # presença das vozes
    x = resample_poly(x, 3, 1)
    return x / (np.abs(x).max() + 1e-9)


def murmurio(dur, rng, vozes=70):
    n = int(dur * SR_IN)
    x = np.zeros(n)
    for _ in range(vozes):
        f0 = rng.uniform(95, 200) if rng.random() < .85 else rng.uniform(180, 280)
        x += _voz(n, rng, f0, rng.choice(list(VOGAIS))) * rng.uniform(.3, 1)
    # assobios raros
    t = np.arange(n) / SR_IN
    for _ in range(int(dur / 6)):
        i0 = rng.integers(0, max(1, n - SR_IN)); m = int(rng.uniform(.4, .9) * SR_IN); m = min(m, n - i0)
        fa = rng.uniform(1800, 2600)
        x[i0:i0 + m] += .6 * np.sin(2 * np.pi * np.cumsum(fa * (1 + .03 * np.sin(2 * np.pi * 6 * t[:m]))) / SR_IN) * np.hanning(m) * 2
    return _final(_estadio(x, rng))


def rugido(dur, rng, vozes=90):
    n = int(dur * SR_IN)
    t = np.arange(n) / SR_IN
    x = np.zeros(n)
    for _ in range(vozes):
        f0 = rng.uniform(140, 260)
        v = _voz(n, rng, f0, rng.choice(["a", "o", "eh"]), silabas=False, subida=rng.uniform(.05, .25))
        atq = rng.uniform(.03, .25)
        env = np.minimum(1, t / atq) * np.exp(-np.maximum(0, t - rng.uniform(.8, 1.6)) * rng.uniform(.6, 1.4))
        x += v * env * rng.uniform(.5, 1)
    return _final(_estadio(x, rng, cauda=2.2))


def uuuh(dur, rng, vozes=60):
    n = int(dur * SR_IN)
    t = np.arange(n) / SR_IN
    x = np.zeros(n)
    for _ in range(vozes):
        v = _voz(n, rng, rng.uniform(120, 220), "u", silabas=False, subida=-rng.uniform(.1, .3))
        x += v * np.sin(np.pi * np.clip(t / t[-1] * rng.uniform(.9, 1.1), 0, 1)) ** 1.2
    return _final(_estadio(x, rng))


if __name__ == "__main__":  # amostra pra ouvir: 6 s de murmúrio + gol + uuuh
    import os
    import wave
    rng = np.random.default_rng(3)
    a = np.concatenate([murmurio(4, rng) * .35, np.zeros(1)])
    g = rugido(4, rng)
    u = uuuh(1.6, rng) * .6
    y = np.zeros(int(10 * SR))
    y[:len(a)] += a
    m = murmurio(10, rng) * .3
    y += m[:len(y)]
    y[int(4 * SR):int(4 * SR) + len(g)] += g * .9
    y[int(8.2 * SR):int(8.2 * SR) + len(u)] += u[:len(y) - int(8.2 * SR)]
    y = y / np.abs(y).max() * .8
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "saida", "amostra-torcida-nova.wav")
    with wave.open(out, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype("<i2").tobytes())
    print(out)
