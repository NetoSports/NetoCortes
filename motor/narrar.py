"""Narração com o ElevenLabs, frase por frase, com o tempo de cada palavra (pra legenda e animação presas à fala).

    py cortes.py narrar <pasta>        lê <pasta>/narracao.json e grava <pasta>/narracao/

narracao.json:
    {"voz": "<id opcional; padrão ELEVENLABS_VOZ>", "velocidade": 0.95, "pausa": 0.18,
     "falas": [{"id": "01", "tela": "texto da legenda", "fala": "texto que a voz lê (números por extenso)"}, ...]}

Saída: narracao/NN.mp3 (cada frase, com cache: o mesmo texto não gasta crédito duas vezes), narracao/narracao.wav
(tudo junto, 48 kHz), narracao/tempos.json (início e fim de cada frase) e narracao/palavras.json (cada palavra
com início e fim, no tempo da narração inteira).
"""
import base64
import hashlib
import json
import os
import re
import subprocess
import urllib.error
import urllib.request

from . import util


def _tts(texto, voz, vel, chave, modelo, antes="", depois=""):
    corpo = {"text": texto, "model_id": modelo,
             "voice_settings": {"stability": 0.45, "similarity_boost": 0.8, "style": 0.3, "speed": float(vel),
                                "use_speaker_boost": True}}
    if antes:
        corpo["previous_text"] = antes
    if depois:
        corpo["next_text"] = depois
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{voz}/with-timestamps"
                                 "?output_format=mp3_44100_192", data=json.dumps(corpo).encode(), method="POST",
                                 headers={"xi-api-key": chave, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        util.falha(f"O ElevenLabs recusou ({e.code}): {e.read().decode('utf-8', 'replace')[:300]}")


def _palavras(alinh, desloc):
    """Alinhamento por caractere -> lista de [inicio, fim, palavra]."""
    if not alinh:
        return []
    cs, ini, fim = alinh["characters"], alinh["character_start_times_seconds"], alinh["character_end_times_seconds"]
    out, atual, a = [], "", None
    for c, s, e in zip(cs, ini, fim):
        if c.isspace():
            if atual:
                out.append([round(desloc + a, 3), round(desloc + b, 3), atual])
            atual, a = "", None
            continue
        if a is None:
            a = s
        atual += c
        b = e
    if atual:
        out.append([round(desloc + a, 3), round(desloc + b, 3), atual])
    return out


def narrar(pasta):
    P = pasta if os.path.isabs(pasta) else os.path.join(util.RAIZ, pasta)
    cfg = util.le_json(os.path.join(P, "narracao.json"))
    if not cfg or not cfg.get("falas"):
        util.falha(f"Falta {os.path.join(P, 'narracao.json')} com as falas.")
    env = util.env()
    chave = env.get("ELEVENLABS_API_KEY")
    voz = cfg.get("voz") or env.get("ELEVENLABS_VOZ")
    if not chave or not voz:
        util.falha("Falta ELEVENLABS_API_KEY / ELEVENLABS_VOZ no .env do estúdio.")
    vel = float(cfg.get("velocidade") or env.get("ELEVENLABS_VELOCIDADE") or 1.0)
    modelo = cfg.get("modelo") or env.get("ELEVENLABS_MODELO") or "eleven_multilingual_v2"
    pausa = float(cfg.get("pausa", 0.18))
    out = os.path.join(P, "narracao")
    os.makedirs(out, exist_ok=True)
    falas = cfg["falas"]
    lista, tempos, palavras, t, gasto = [], [], [], 0.0, 0
    for i, f in enumerate(falas):
        texto = f.get("fala") or f["tela"]
        h = hashlib.md5(f"{voz}|{vel}|{modelo}|{texto}".encode()).hexdigest()[:10]
        mp3 = os.path.join(out, f"{f['id']}.mp3")
        meta = os.path.join(out, f"{f['id']}.json")
        m = util.le_json(meta, {}) or {}
        if m.get("hash") != h or not os.path.isfile(mp3):
            d = _tts(texto, voz, vel, chave, modelo,
                     antes=(falas[i - 1].get("fala") or falas[i - 1]["tela"]) if i else "",
                     depois=(falas[i + 1].get("fala") or falas[i + 1]["tela"]) if i + 1 < len(falas) else "")
            open(mp3, "wb").write(base64.b64decode(d["audio_base64"]))
            m = {"hash": h, "alinhamento": d.get("normalized_alignment") or d.get("alignment")}
            util.grava_json(meta, m)
            gasto += len(texto)
            print(f"  {f['id']}: gravada ({len(texto)} letras)", flush=True)
        dur = util.duracao(mp3)
        ws = _palavras(m["alinhamento"], t)
        tempos.append({"id": f["id"], "inicio": round(t, 3), "fim": round(t + dur, 3), "tela": f["tela"], "fala": texto})
        palavras += [w + [f["id"]] for w in ws]
        lista.append(mp3)
        t += dur + pausa
    # junta tudo com as pausas, em 48 kHz mono
    ent, fg = [], []
    for k, mp3 in enumerate(lista):
        ent += ["-i", mp3]
        fg.append(f"[{k}:a]aformat=sample_rates=48000:channel_layouts=mono,apad=pad_dur={pausa}[a{k}]")
    fg.append("".join(f"[a{k}]" for k in range(len(lista))) + f"concat=n={len(lista)}:v=0:a=1[a]")
    util.roda([*ent, "-filter_complex", ";".join(fg), "-map", "[a]", "-c:a", "pcm_s16le",
               os.path.join(out, "narracao.wav")])
    total = util.duracao(os.path.join(out, "narracao.wav"))
    util.grava_json(os.path.join(out, "tempos.json"), {"duracao": round(total, 3), "falas": tempos})
    util.grava_json(os.path.join(out, "palavras.json"), palavras)
    if gasto:
        from . import custos
        custos.registrar(P, {"tipo": "elevenlabs", "descricao": f"narração ({len(falas)} frases, velocidade {vel})",
                             "modelo": modelo, "caracteres": gasto, "usd": round(custos.usd_elevenlabs(gasto), 4)})
    n = sum(len(re.findall(r"\w+", x["fala"])) for x in tempos)
    print(f"PRONTO. narracao/narracao.wav · {total:.1f} s · {len(tempos)} frases · {n} palavras "
          f"({60 * n / total:.0f} por minuto) · {gasto} letras gastas agora")
