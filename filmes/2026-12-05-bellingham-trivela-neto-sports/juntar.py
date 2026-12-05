"""Junta saida/<imagem>.mp4 + saida/mix.wav com loudnorm em 2 passadas (-14 LUFS) -> saida/<nome>.mp4 · uso: py juntar.py imagem-a-916.mp4 <nome>"""
import json
import os
import re
import subprocess
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
SAI = os.path.join(AQUI, "saida")
IMG = sys.argv[1]
NOME = sys.argv[2]
PRE = "volume=7.5dB,aresample=192000,alimiter=limit=0.56:level=false,aresample=48000"
ALVO = "I=-14:TP=-1.5:LRA=11"

r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", os.path.join(SAI, "mix.wav"), "-af",
                    f"{PRE},loudnorm={ALVO}:print_format=json", "-f", "null", "-"], capture_output=True, text=True)
m = json.loads(re.findall(r"\{[^{}]*\}", r.stderr)[-1])
print("medido:", m["input_i"], "LUFS", m["input_tp"], "dBTP")
af = (f"{PRE},loudnorm={ALVO}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
      f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=48000")
out = os.path.join(SAI, NOME + ".mp4")
subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", os.path.join(SAI, IMG),
                "-i", os.path.join(SAI, "mix.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", af,
                "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", out, "-af", "ebur128=peak=true", "-f", "null", "-"],
                   capture_output=True, text=True)
resumo = r.stderr[r.stderr.rfind("Summary:"):]
print(" ".join(resumo.split()))
print(out)
