#!/usr/bin/env python3
# montar.py: monta o projeto HyperFrames 9:16 do reel a partir de tempos.json, cenas.json e estilo.md.
# uso: python3 montar.py --tempos tempos.json --cenas cenas.json --voz voz.wav --estilo ~/reels/estilo.md --saida video [--ate 2]
# saída: video/index.html (1080x1920, 30 fps), video/index.motion.json e video/assets/ com voz, fotos e trechos.
# --ate S monta só os primeiros S segundos: serve pra conferir o gancho num rascunho rápido.
# Cada frase vira uma cena: foto ou imagem com aproximação lenta, trecho de reel num cartão, ou só tipografia.
# A legenda entra palavra por palavra no ritmo da fala, e o *destaque* do roteiro sai na cor de destaque.
import argparse, html, json, re, shutil, subprocess, sys
from pathlib import Path

W, H = 1080, 1920
TOPO, BASE = 250, 420   # faixas que o Instagram cobre com nome, legenda e botões
ESTILO = {"fundo": "#F4EFE6", "texto": "#161616", "destaque": "#C4521A", "cartao": "#FFFFFF",
          "fonte": "Montserrat", "fonte_arquivo": "", "musica": "", "volume_musica": "0.12"}

def ler_estilo(arq):
    est = dict(ESTILO)
    if arq and Path(arq).expanduser().exists():
        for linha in Path(arq).expanduser().read_text(encoding="utf-8").splitlines():
            m = re.match(r"^\s*-?\s*([a-z_]+)\s*:\s*(.+?)\s*$", linha)
            if m and m.group(1) in est and not m.group(2).startswith("["):   # [colchete] = campo não preenchido
                est[m.group(1)] = m.group(2).strip("`\"' ")
    return est

def ffmpeg(*args):
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *args], capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit("ffmpeg falhou: " + r.stderr.strip()[-400:])

def palavras_html(texto, n, ini, dur, js, gancho=False):
    """Cada palavra num span; o tempo de entrada segue o tamanho das palavras ao longo de 85% da frase.
    No gancho a frase inteira já está na tela no quadro 0 (é a capa do reel) e entra com um soco de escala."""
    partes = re.findall(r"\*[^*]+\*|\S+", texto)
    total = sum(len(p.strip("*")) for p in partes) or 1
    acum, spans = 0, []
    for j, p in enumerate(partes):
        dest = p.startswith("*")
        limpo = html.escape(p.strip("*"))
        pid = f"l{n}-w{j}"
        spans.append(f'<span id="{pid}" class="w{" dest" if dest else ""}">{limpo}</span>')
        t = ini + 0.05 + (acum / total) * dur * 0.85
        if gancho:
            t = ini + 0.45 + 0.04 * j
            js.append(f'tl.fromTo("#{pid}",{{y:-34,scale:1.05}},{{y:0,scale:1,duration:0.4,ease:"power3.out"}},{ini + 0.03 * j:.3f});')
        else:
            js.append(f'tl.fromTo("#{pid}",{{opacity:0,y:26}},{{opacity:1,y:0,duration:0.22,ease:"power2.out"}},{t:.3f});')
        if dest:
            js.append(f'tl.fromTo("#{pid}",{{scale:1}},{{scale:1.12,duration:0.18,yoyo:true,repeat:1,ease:"power1.inOut"}},{t + 0.22:.3f});')
        acum += len(p.strip("*"))
    return " ".join(spans)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tempos", required=True)
    ap.add_argument("--cenas", required=True)
    ap.add_argument("--voz", required=True)
    ap.add_argument("--estilo")
    ap.add_argument("--saida", default="video")
    ap.add_argument("--ate", type=float, help="monta só os primeiros N segundos")
    a = ap.parse_args()
    est = ler_estilo(a.estilo)
    tempos = json.load(open(a.tempos, encoding="utf-8"))
    cenas = {c["n"]: c for c in json.load(open(a.cenas, encoding="utf-8"))}
    total = tempos["duracao"] if not a.ate else min(a.ate, tempos["duracao"])
    out = Path(a.saida); (out / "assets").mkdir(parents=True, exist_ok=True)
    ffmpeg("-i", a.voz, "-t", f"{total}", "-ar", "48000", "-ac", "1", str(out / "assets" / "voz.wav"))
    fonte_css, familia = "", est["fonte"]
    if est["fonte_arquivo"]:
        src = Path(est["fonte_arquivo"]).expanduser()
        shutil.copy(src, out / "assets" / f"marca{src.suffix}")
        fonte_css = f'@font-face{{font-family:"Marca";src:url("assets/marca{src.suffix}");font-weight:100 900;}}'
        familia = "Marca"
    frases = [f for f in tempos["frases"] if f["inicio"] < total]
    corpo, js, gancho_sel = [], [], None
    for i, f in enumerate(frases):
        n = f["n"]
        ini = f["inicio"]
        fim = frases[i + 1]["inicio"] if i + 1 < len(frases) else total
        dur = round(min(fim, total) - ini, 3)
        c = cenas.get(n, {"tipo": "tipografia"})
        tipo = c.get("tipo", "tipografia")
        palco = []
        if tipo in ("foto", "imagem"):
            dst = f"assets/f{n:02d}.jpg"
            ffmpeg("-i", c["arquivo"], "-vf", "scale='min(1400,iw)':-2", "-q:v", "3", str(out / dst))
            palco.append(f'<div class="cartao midia" data-layout-allow-overflow><img id="m{n}" class="cobre" src="{dst}" alt=""></div>')
            js.append(f'tl.fromTo("#m{n}",{{scale:1.0}},{{scale:1.08,duration:{dur:.3f},ease:"none"}},{ini:.3f});')
        elif tipo == "cena":
            dst = f"assets/v{n:02d}.mp4"
            ffmpeg("-ss", f"{c['inicio']}", "-i", c["arquivo"], "-t", f"{dur}", "-an", "-vf",
                   "scale=720:-2,fps=30", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", str(out / dst))
            palco.append('<div class="cartao celular"></div>')
            corpo.append(f'<div id="vw{n}" class="video-caixa"><video id="v{n}" data-start="{ini:.3f}" '
                         f'data-duration="{dur:.3f}" data-track-index="2" src="{dst}" muted playsinline></video></div>')
            js.append(f'tl.fromTo("#vw{n}",{{opacity:0,scale:0.9}},{{opacity:1,scale:1,duration:0.35,ease:"back.out(1.6)"}},{ini:.3f});')
            js.append(f'tl.to("#vw{n}",{{opacity:0,duration:0.15}},{max(ini, ini + dur - 0.16):.3f});')
        if tipo == "tipografia":
            spans = palavras_html(f["texto"], n, ini, dur, js, gancho=(i == 0))
            palco.append(f'<div class="manchete">{spans}</div>')
            legenda = ""
        else:
            legenda = f'<div class="legenda">{palavras_html(f["texto"], n, ini, dur, js, gancho=(i == 0))}</div>'
        corpo.append(f'<div id="c{n}" class="clip cena" data-start="{ini:.3f}" data-duration="{dur:.3f}" data-track-index="1">'
                     f'<div id="p{n}" class="palco">{"".join(palco)}{legenda}</div></div>')
        if i > 0:   # o gancho não entra do nada: o quadro 0 já mostra a manchete
            js.append(f'tl.fromTo("#p{n}",{{opacity:0,y:60}},{{opacity:1,y:0,duration:0.3,ease:"power3.out"}},{ini:.3f});')
        if dur > 2.2 and tipo in ("foto", "imagem"):   # 2ª batida no meio da cena longa
            js.append(f'tl.fromTo("#p{n} .cartao",{{rotate:0}},{{rotate:-1.5,duration:0.3,yoyo:true,repeat:1,ease:"sine.inOut"}},{ini + dur / 2:.3f});')
        if tipo == "tipografia":   # texto parado é o trecho fraco mais comum: deriva lenta + 2ª batida
            js.append(f'tl.fromTo("#p{n} .manchete",{{scale:1,y:0}},{{scale:1.06,y:-30,duration:{dur:.3f},ease:"none"}},{ini:.3f});')
            if dur > 2.2:
                js.append(f'tl.fromTo("#p{n} .dest",{{y:0}},{{y:-18,duration:0.2,yoyo:true,repeat:1,ease:"power1.inOut"}},{ini + dur * 0.6:.3f});')
        if gancho_sel is None:
            gancho_sel = f"#p{n}"
    musica = ""
    if est["musica"] and Path(est["musica"]).expanduser().exists():
        ffmpeg("-i", str(Path(est["musica"]).expanduser()), "-t", f"{total}", "-ar", "48000", str(out / "assets" / "musica.wav"))
        musica = (f'<audio id="musica" data-start="0" data-duration="{total}" data-track-index="8" '
                  f'data-volume="{est["volume_musica"]}" src="assets/musica.wav"></audio>')
    doc = f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8"><meta name="viewport" content="width={W}, height={H}">
<title>Reel</title>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
<style>
{fonte_css}
body{{margin:0;background:{est['fundo']};}}
#root{{position:relative;width:100%;height:100%;overflow:hidden;background:{est['fundo']};font-family:"{familia}",sans-serif;color:{est['texto']};}}
#fundo{{position:absolute;inset:0;background:radial-gradient(circle at 50% 35%,rgba(255,255,255,.55),rgba(0,0,0,0) 60%);}}
.cena{{position:absolute;inset:0;}}
.palco{{position:absolute;left:60px;right:60px;top:{TOPO}px;bottom:{BASE}px;}}
.cartao{{position:absolute;left:0;right:0;top:0;height:860px;border-radius:40px;overflow:hidden;background:{est['cartao']};box-shadow:0 30px 80px rgba(0,0,0,.18);}}
.celular{{left:180px;right:180px;height:860px;border-radius:56px;background:#111;}}
.cobre{{width:100%;height:100%;object-fit:cover;display:block;}}
.video-caixa{{position:absolute;left:258px;top:{TOPO + 18}px;width:564px;height:824px;border-radius:44px;overflow:hidden;z-index:3;}}
.video-caixa video{{width:100%;height:100%;object-fit:cover;display:block;}}
.legenda{{position:absolute;left:0;right:0;top:900px;font-size:66px;font-weight:800;line-height:1.12;text-align:center;}}
.manchete{{position:absolute;left:0;right:0;top:120px;font-size:112px;font-weight:900;line-height:1.02;letter-spacing:-2px;}}
.w{{display:inline-block;}}
.dest{{color:{est['destaque']};}}
</style>
</head>
<body>
<div id="root" data-composition-id="reel" data-start="0" data-width="{W}" data-height="{H}" data-duration="{total}" data-fps="30">
<div id="fundo"></div>
{chr(10).join(corpo)}
<audio id="voz" data-start="0" data-duration="{total}" data-track-index="9" src="assets/voz.wav"></audio>
{musica}
</div>
<script>
const tl = gsap.timeline({{paused:true}});
{chr(10).join(js)}
window.__timelines["reel"] = tl;
</script>
</body>
</html>
"""
    (out / "index.html").write_text(doc, encoding="utf-8")
    (out / "hyperframes.json").write_text('{"paths": {"assets": "assets"}}\n', encoding="utf-8")
    motion = {"duration": total, "assertions": [{"kind": "appearsBy", "selector": gancho_sel, "bySec": 0.5},
                                                 {"kind": "keepsMoving", "maxStaticSec": 1.2}]}
    json.dump(motion, open(out / "index.motion.json", "w"), indent=1)
    print(f"{out / 'index.html'}: {len(frases)} cenas, {total} s, 1080x1920")

if __name__ == "__main__":
    main()