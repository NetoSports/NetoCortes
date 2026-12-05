"""Narração com a voz Will - Dynamic Voiceover (escolhida pelo usuário em 30/11/2026), no ajuste empolgado da amostra
(estabilidade 0,35 · estilo 0,55). Usa o motor/narrar.py do estúdio sem mexer nele: só troca o ajuste da voz.
Uso: py narrar_will.py <pasta do filme>"""
import sys

sys.path.insert(0, "F:/NetoCortes")
from motor import narrar  # noqa: E402

_orig = narrar._tts


def _tts_empolgado(texto, voz, vel, chave, modelo, antes="", depois=""):
    import json
    import os
    import urllib.request
    temp = os.environ.get("ELEVEN_TEMP") or next((l.split("=", 1)[1].strip().strip('"') for l in open("F:/NetoCortes/.env", encoding="utf-8")
                                                if l.startswith("ELEVEN_TEMP=")), "")
    chave = temp or chave  # chave da conta da 433 (paga), quando existir
    corpo = {"text": texto, "model_id": modelo,
             "voice_settings": {"stability": 0.35, "similarity_boost": 0.8, "style": 0.55, "speed": float(vel),
                                "use_speaker_boost": True}}
    if antes:
        corpo["previous_text"] = antes
    if depois:
        corpo["next_text"] = depois
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{voz}/with-timestamps"
                                 "?output_format=" + ("mp3_44100_128" if temp else "mp3_44100_192"), data=json.dumps(corpo).encode(), method="POST",
                                 headers={"xi-api-key": chave, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.load(r)


narrar._tts = _tts_empolgado
narrar.narrar(sys.argv[1])
