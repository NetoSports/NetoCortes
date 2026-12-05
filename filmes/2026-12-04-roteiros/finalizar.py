"""mix.wav -> limitador sobreamostrado -> loudnorm -14 LUFS (2 passadas) -> mux com imagem.mp4 (AAC 256k).
Uso: py finalizar.py <pasta do filme> <nome-final>"""
import json, os, re, subprocess, sys
D, NOME = sys.argv[1], sys.argv[2]; S = os.path.join(D, "saida")
run = lambda *a: subprocess.run(a, capture_output=True, text=True, encoding="utf-8", errors="replace")  # noqa: E731
mix, lim, nrm = (os.path.join(S, x) for x in ("mix.wav", "mix-lim.wav", "mix-norm.wav"))
run("ffmpeg", "-y", "-v", "error", "-i", mix, "-af", "volume=7.5dB,aresample=192000,alimiter=limit=0.56:attack=1:release=60:level=false,aresample=48000", lim)
r = run("ffmpeg", "-i", lim, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-")
m = json.loads(re.findall(r"\{[^{}]*\}", r.stderr, re.S)[-1])
af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
      f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=48000")
run("ffmpeg", "-y", "-v", "error", "-i", lim, "-af", af, nrm)
out = os.path.join(S, NOME + ".mp4")
run("ffmpeg", "-y", "-v", "error", "-i", os.path.join(S, "imagem.mp4"), "-i", nrm, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", out)
r = run("ffmpeg", "-i", out, "-af", "ebur128=peak=true", "-f", "null", "-")
tail = r.stderr[r.stderr.rfind("Summary"):]
I = re.search(r"I:\s+(-?[\d.]+) LUFS", tail).group(1); P = re.search(r"Peak:\s+(-?[\d.]+) dBFS", tail).group(1)
d = run("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out).stdout.strip()
print(f"{out} · {float(d):.1f} s · {I} LUFS · pico {P} dBFS")
