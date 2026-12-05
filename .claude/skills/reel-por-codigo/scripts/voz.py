#!/usr/bin/env python3
# voz.py: grava a locução do roteiro frase por frase e salva o tempo exato de cada uma.
# uso: python3 voz.py roteiro.md --motor say|kokoro|piper|elevenlabs [--voz NOME] [--velocidade 1.1] [--saida pasta]
# saída: voz.wav (48 kHz, mono), frases/NN.wav e tempos.json (início e fim de cada frase, em segundos)
# motores:
#   say         grátis, local, só no Mac. Voz padrão: Luciana (pt-BR). Só pra rascunho: a licença do macOS
#               libera as vozes do sistema pra uso pessoal e não comercial, e não pra publicar.
#   kokoro      grátis, local, pelo HyperFrames (npx hyperframes tts). Vozes pt-BR: pf_dora, pm_alex, pm_santa.
#               Precisa de: pip install kokoro-onnx soundfile (Python 3.10 a 3.13) e baixa 311 MB + 27 MB na 1ª vez.
#   piper       grátis, local, padrão. pip install piper-tts e python3 -m piper.download_voices pt_BR-faber-medium --data-dir ~/reels/vozes (63 MB).
#               Se o piper estiver num ambiente separado, aponte PIPER_PYTHON pro Python desse ambiente.
#   elevenlabs  pago. Lê ELEVENLABS_API_KEY e a voz de --voz ou ELEVENLABS_VOICE_ID. Modelo eleven_multilingual_v2.
import argparse, json, os, re, shutil, subprocess, sys, urllib.request, wave
from pathlib import Path

PADRAO = {"say": "Luciana", "kokoro": "pf_dora", "piper": "pt_BR-faber-medium", "elevenlabs": ""}
PAUSA = 0.12   # silêncio entre frases, em segundos
CAUDA = 0.6    # silêncio no fim, pro último quadro respirar
SR = 48000

def frases_do_roteiro(caminho):
    """Linhas no formato: 3. [tags: preço, produto | cena: foto | fala: texto só pra voz] Texto da tela com *destaque*."""
    out = []
    for linha in Path(caminho).read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\s*(\d+)\.\s*(?:\[(.*?)\])?\s*(.+?)\s*$", linha)
        if not m:
            continue
        meta, tags, cena, fala = m.group(2) or "", [], "", ""
        for parte in meta.split("|"):
            k, _, v = parte.partition(":")
            if k.strip().lower() == "tags": tags += [t.strip().lower() for t in v.split(",") if t.strip()]
            if k.strip().lower() == "cena": cena = v.strip().lower()
            if k.strip().lower() == "fala": fala = v.strip()   # pra voz ler certo sem mudar a legenda
            if parte.strip().lower() == "gancho": tags.append("gancho")
        out.append({"n": int(m.group(1)), "texto": m.group(3), "tags": tags, "cena": cena, "fala": fala})
    if not out:
        sys.exit("nenhuma frase numerada no roteiro (formato: 1. [tags: x, y] Frase.)")
    return out

PIPER = ("import os, sys, wave, piper; from piper import PiperVoice; os.chdir(os.path.dirname(piper.__file__)); "
         "v = PiperVoice.load(sys.argv[1], espeak_data_dir='espeak-ng-data'); w = wave.open(sys.argv[2], 'wb'); "
         "v.synthesize_wav(sys.argv[3], w); w.close()")

def falado(texto):
    return re.sub(r"\*(.+?)\*", r"\1", texto)  # o *destaque* é só visual

def rodar(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode != 0:
        sys.exit(f"falhou: {' '.join(cmd[:3])}...\n{r.stderr.strip()[-600:]}")
    return r

def sintetizar(motor, voz, texto, bruto, pasta_piper):
    if motor == "say":
        if not shutil.which("say"): sys.exit("o motor say só existe no Mac: use --motor kokoro ou piper")
        rodar(["say", "-v", voz, "-o", str(bruto.with_suffix(".aiff")), "--", texto])
        return bruto.with_suffix(".aiff")
    if motor == "kokoro":
        rodar(["npx", "-y", "hyperframes", "tts", texto, "--voice", voz, "--output", str(bruto.with_suffix(".wav"))])
        return bruto.with_suffix(".wav")
    if motor == "piper":
        py = os.environ.get("PIPER_PYTHON", sys.executable)   # o Python do ambiente onde o piper-tts está instalado
        modelo = Path(pasta_piper).expanduser().resolve() / f"{voz}.onnx"
        if not modelo.exists(): sys.exit(f"voz não encontrada: {modelo} (rode python3 -m piper.download_voices {voz} nessa pasta)")
        # roda de dentro da pasta do piper: o espeak-ng não acha os dados dele quando o caminho passa de ~160 letras
        rodar([py, "-c", PIPER, str(modelo), str(bruto.with_suffix(".wav").resolve()), texto])
        return bruto.with_suffix(".wav")
    if motor == "elevenlabs":
        chave = os.environ.get("ELEVENLABS_API_KEY")
        voz = voz or os.environ.get("ELEVENLABS_VOICE_ID", "")
        if not chave or not voz: sys.exit("defina ELEVENLABS_API_KEY e a voz (--voz ID ou ELEVENLABS_VOICE_ID)")
        req = urllib.request.Request(
            f"https://api.elevenlabs.io/v1/text-to-speech/{voz}?output_format=mp3_44100_128",
            data=json.dumps({"text": texto, "model_id": "eleven_multilingual_v2"}).encode(),
            headers={"xi-api-key": chave, "Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=120) as r:
            bruto.with_suffix(".mp3").write_bytes(r.read())
        return bruto.with_suffix(".mp3")
    sys.exit(f"motor desconhecido: {motor}")

def normalizar(entrada, saida, velocidade):
    filtros = ["silenceremove=start_periods=1:start_threshold=-45dB", "areverse",
               "silenceremove=start_periods=1:start_threshold=-45dB", "areverse"]
    if abs(velocidade - 1) > 0.001:
        filtros.append(f"atempo={velocidade}")
    rodar(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(entrada), "-af", ",".join(filtros),
           "-ar", str(SR), "-ac", "1", "-sample_fmt", "s16", str(saida)])

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("roteiro")
    ap.add_argument("--motor", default="piper", choices=list(PADRAO))
    ap.add_argument("--voz")
    ap.add_argument("--velocidade", type=float, default=1.0, help="1.1 deixa a fala 10%% mais rápida sem mudar o tom")
    ap.add_argument("--saida", default=".")
    ap.add_argument("--piper-dir", default=str(Path.home() / "reels" / "vozes"))
    a = ap.parse_args()
    voz = a.voz or PADRAO[a.motor]
    saida = Path(a.saida); (saida / "frases").mkdir(parents=True, exist_ok=True)
    frases, t, quadros = frases_do_roteiro(a.roteiro), 0.0, []
    silencio = lambda s: b"\x00\x00" * int(SR * s)
    for f in frases:
        bruto = saida / "frases" / f"{f['n']:02d}_bruto"
        fonte = sintetizar(a.motor, voz, falado(f["fala"] or f["texto"]), bruto, a.piper_dir)
        limpo = saida / "frases" / f"{f['n']:02d}.wav"
        normalizar(fonte, limpo, a.velocidade)
        fonte.unlink(missing_ok=True)
        with wave.open(str(limpo)) as w:
            dados, dur = w.readframes(w.getnframes()), w.getnframes() / SR
        f.update({"inicio": round(t, 3), "fim": round(t + dur, 3), "duracao": round(dur, 3)})
        quadros += [dados, silencio(PAUSA)]
        t += dur + PAUSA
        print(f"  {f['n']:>2}. {f['inicio']:6.2f}-{f['fim']:6.2f} s  {falado(f['fala'] or f['texto'])[:70]}")
    quadros.append(silencio(CAUDA))
    with wave.open(str(saida / "voz.wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(b"".join(quadros))
    total = round(t + CAUDA, 2)
    json.dump({"motor": a.motor, "voz": voz, "velocidade": a.velocidade, "duracao": total, "frases": frases},
              open(saida / "tempos.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    palavras = sum(len(falado(f["fala"] or f["texto"]).split()) for f in frases)
    print(f"voz.wav: {total} s, {len(frases)} frases, {palavras} palavras ({palavras / max(total, 0.1):.1f} por segundo)")

if __name__ == "__main__":
    main()