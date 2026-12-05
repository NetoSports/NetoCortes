"""Transcreve a live inteira com o faster-whisper, em blocos de 10 min (se parar, continua de onde parou)."""
import json
import os

from . import util

_modelos = {}


def modelo(nome="small"):
    if nome not in _modelos:
        try:
            from faster_whisper import WhisperModel
        except ImportError:
            util.falha("Falta o faster-whisper. Instale com: py -m pip install --user faster-whisper")
        print(f"Carregando o modelo de transcrição ({nome}). Na primeira vez ele baixa uns 500 MB.", flush=True)
        _modelos[nome] = WhisperModel(nome, device="cpu", compute_type="int8")
    return _modelos[nome]


def transcrever(nome, modelo_nome=None):
    import numpy as np
    P, proj = util.projeto(nome)
    src = util.fonte_video(P, proj)
    dur = util.duracao(src)
    mod = modelo_nome or proj.get("modelo_transcricao") or util.env().get("MODELO_TRANSCRICAO") or "small"
    idioma = proj.get("idioma") or "pt"
    arq = os.path.join(P, "transcricao.json")
    d = util.le_json(arq) or {"pronto_ate": 0.0, "palavras": [], "falas": [], "modelo": mod}
    BLOCO = 600.0
    t = d["pronto_ate"]
    if t >= dur - 0.5:
        print("A transcrição já está completa.")
    while t < dur - 0.5:
        fim = min(dur, t + BLOCO)
        som = util.le_audio(src, sr=16000, ss=t, to=fim).astype(np.float32)
        trechos, _ = modelo(mod).transcribe(som, language=idioma, word_timestamps=True, vad_filter=True,
                                            condition_on_previous_text=False)
        for tr in trechos:
            d["falas"].append([round(t + tr.start, 2), round(t + tr.end, 2), tr.text.strip()])
            for w in tr.words or []:
                if w.word.strip():
                    d["palavras"].append([round(t + float(w.start), 3), round(t + float(w.end), 3), w.word.strip()])
        d["pronto_ate"] = fim
        util.grava_json(arq, d)
        print(f"PROGRESSO {100 * fim / dur:.0f}  transcrito até {util.hms(fim)} de {util.hms(dur)}", flush=True)
        t = fim
    with open(os.path.join(P, "transcricao.txt"), "w", encoding="utf-8") as f:
        for a, b, txt in d["falas"]:
            f.write(f"[{util.hms(a)}] {txt}\n")
    print(f"PRONTO. {len(d['palavras'])} palavras. Texto com horários em transcricao.txt")


def palavras(P, de, ate):
    """As palavras do trecho [de, ate] (do arquivo da live inteira, ou transcreve só o trecho)."""
    d = util.le_json(os.path.join(P, "transcricao.json"))
    if d and d.get("pronto_ate", 0) >= ate - 0.5:
        return [w for w in d["palavras"] if de - 0.05 <= w[0] < ate]
    cache = os.path.join(P, "_trab", f"palavras-{de:.2f}-{ate:.2f}.json")
    if os.path.isfile(cache):
        return json.load(open(cache, encoding="utf-8"))
    import numpy as np
    proj = util.le_json(os.path.join(P, "projeto.json"), {})
    src = util.fonte_video(P, proj)
    som = util.le_audio(src, sr=16000, ss=de, to=ate).astype(np.float32)
    trechos, _ = modelo(proj.get("modelo_transcricao") or "small").transcribe(som, language=proj.get("idioma") or "pt",
                                                                             word_timestamps=True)
    ws = [[round(de + float(w.start), 3), round(de + float(w.end), 3), w.word.strip()]
          for tr in trechos for w in (tr.words or []) if w.word.strip()]
    util.grava_json(cache, ws)
    return ws
