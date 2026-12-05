"""Engenharia reversa de um vídeo de referência: mede como ele foi feito pra recriar o FORMATO com conteúdo próprio.

    nova <nome> <link|arquivo>   cria referencias/<nome>/ (link: baixa com o yt-dlp)
    analisar <nome>              ficha técnica, planos (cortes), ritmo, fala, gancho e som -> analise.json + analise.md,
                                 gancho.jpg (os 3 primeiros segundos quadro a quadro) e storyboard.jpg (um quadro por plano)
    profunda <nome>              o rea-video por cima: como cada plano foi produzido, legenda/grafismo, som e plano de remake

O que sai daqui é a receita (estrutura, ritmo, linguagem visual). O conteúdo do vídeo (imagens, roteiro, voz, marca)
é de quem fez: a recriação usa material próprio.
"""
import json
import os
import re
import subprocess
import sys

from . import util

PASTA = os.path.join(util.RAIZ, "referencias")


def pasta_ref(nome):
    if not util.nome_valido(nome):
        util.falha("Nome inválido (minúsculas, números e hífen).")
    return os.path.join(PASTA, nome)


def nova(nome, fonte):
    P = pasta_ref(nome)
    if os.path.isfile(os.path.join(P, "referencia.json")):
        util.falha(f"A referência {nome} já existe.")
    os.makedirs(P, exist_ok=True)
    ref = {"nome": nome}
    if fonte.startswith(("http://", "https://")):
        ref["link"] = fonte
        util.grava_json(os.path.join(P, "referencia.json"), ref)
        baixar(nome)
    else:
        if not os.path.isfile(fonte):
            util.falha(f"Não achei o arquivo: {fonte}")
        ref["video"] = os.path.abspath(fonte).replace("\\", "/")
        util.grava_json(os.path.join(P, "referencia.json"), ref)
    print(f"PRONTO. Referência {nome} criada. Próximo: analisar.")


def baixar(nome):
    P = pasta_ref(nome)
    ref = util.le_json(os.path.join(P, "referencia.json"), {})
    print(f"Baixando {ref['link']}", flush=True)
    r = subprocess.run([sys.executable, "-m", "yt_dlp", "--no-playlist", "--no-part", "--newline",
                        "-f", "bv*[height<=1920]+ba/b", "--merge-output-format", "mp4", "--write-info-json",
                        "-o", os.path.join(P, "video.%(ext)s"), ref["link"]], capture_output=True)
    if r.returncode != 0:
        util.falha("Não consegui baixar: " + r.stderr.decode("utf-8", "replace")[-600:])
    info = util.le_json(os.path.join(P, "video.info.json"), {}) or {}
    ref.update({"video": "video.mp4", "titulo": info.get("title"), "autor": info.get("uploader") or info.get("channel"),
                "views": info.get("view_count"), "curtidas": info.get("like_count"),
                "comentarios": info.get("comment_count"), "publicado": info.get("upload_date"),
                "descricao": (info.get("description") or "")[:1500], "tags": info.get("tags") or []})
    util.grava_json(os.path.join(P, "referencia.json"), ref)


def video_de(P, ref):
    v = ref.get("video") or ""
    v = v if os.path.isabs(v) else os.path.join(P, v)
    if not os.path.isfile(v):
        util.falha("A referência ainda não tem o vídeo.")
    return v


def cortes(video, limiar=0.27):
    r = subprocess.run([util.ffmpeg(), "-nostdin", "-v", "info", "-i", video, "-vf",
                        f"scale=320:-2,select='gt(scene,{limiar})',showinfo", "-an", "-f", "null", "-"],
                       capture_output=True)
    return [round(float(x), 2) for x in re.findall(r"pts_time:([\d.]+)", r.stderr.decode("utf-8", "replace"))]


def folha(video, tempos, dst, rotulos=None, cols=None, largura=220):
    from PIL import Image, ImageDraw
    tmp = os.path.join(os.path.dirname(dst), "_q")
    os.makedirs(tmp, exist_ok=True)
    imgs = []
    for i, t in enumerate(tempos):
        p = os.path.join(tmp, f"{i:03d}.jpg")
        util.roda(["-ss", f"{max(0, t):.3f}", "-i", video, "-frames:v", "1", "-vf", f"scale={largura}:-2", p])
        if os.path.isfile(p):
            imgs.append((rotulos[i] if rotulos else f"{t:.2f}s", Image.open(p).convert("RGB")))
    if not imgs:
        return
    w, h = imgs[0][1].size
    cols = cols or min(8, len(imgs))
    lin = (len(imgs) + cols - 1) // cols
    f = Image.new("RGB", (cols * (w + 8) + 8, lin * (h + 30) + 8), (18, 18, 22))
    d = ImageDraw.Draw(f)
    fonte = util.fonte_pil(15)
    for i, (rot, im) in enumerate(imgs):
        x, y = 8 + (i % cols) * (w + 8), 8 + (i // cols) * (h + 30)
        f.paste(im.resize((w, h)), (x, y + 22))
        d.text((x, y), rot, font=fonte, fill=(210, 210, 210))
    f.save(dst, quality=85)
    for n in os.listdir(tmp):
        os.remove(os.path.join(tmp, n))
    os.rmdir(tmp)


def analisar(nome):
    import numpy as np
    P = pasta_ref(nome)
    ref = util.le_json(os.path.join(P, "referencia.json"), {})
    video = video_de(P, ref)
    info = util.sonda(video)
    dur = float(info["format"].get("duration") or 0)
    vs = next((s for s in info["streams"] if s.get("codec_type") == "video"), {})
    W, H = int(vs.get("width", 0)), int(vs.get("height", 0))
    num, _, den = (vs.get("r_frame_rate") or "30/1").partition("/")
    fps = round(float(num) / float(den or 1), 2)
    print("PROGRESSO 10  achando os cortes", flush=True)
    cs = [c for c in cortes(video) if 0.15 < c < dur - 0.15]
    marcos = [0.0] + cs + [dur]
    planos = [[round(a, 2), round(b, 2)] for a, b in zip(marcos, marcos[1:]) if b - a > 0.05]
    lens = [b - a for a, b in planos]

    print("PROGRESSO 30  transcrevendo a fala", flush=True)
    palavras, falas = [], []
    if util.tem_audio(video):
        from . import transcrever as T
        som = util.le_audio(video, sr=16000).astype(np.float32)
        trechos, inf = T.modelo("small").transcribe(som, word_timestamps=True, vad_filter=True)
        for tr in trechos:
            falas.append([round(tr.start, 2), round(tr.end, 2), tr.text.strip()])
            palavras += [[round(w.start, 2), round(w.end, 2), w.word.strip()] for w in (tr.words or []) if w.word.strip()]
        idioma = inf.language
    else:
        idioma = None
    tempo_fala = sum(b - a for a, b, _ in falas)

    print("PROGRESSO 60  medindo o som", flush=True)
    musica = None
    if util.tem_audio(video):
        x = util.le_audio(video, sr=8000)
        n = len(x) // 800
        rms = np.sqrt((x[:n * 800].reshape(n, 800) ** 2).mean(1)) + 1e-9  # 0,1 s
        db = 20 * np.log10(rms)
        fala_mask = np.zeros(n, bool)
        for a, b, _ in falas:
            fala_mask[int(a * 10):int(b * 10) + 1] = True
        fora = db[~fala_mask] if (~fala_mask).any() else db
        musica = {"volume_medio_db": round(float(db.mean()), 1),
                  "volume_sem_fala_db": round(float(np.median(fora)), 1),
                  "provavel_trilha": bool(np.median(fora) > -38)}

    print("PROGRESSO 75  montando as folhas", flush=True)
    folha(video, [i * 0.25 for i in range(int(min(dur, 3.0) / 0.25) + 1)], os.path.join(P, "gancho.jpg"), cols=7)
    escolha = planos if len(planos) <= 40 else [planos[int(i * len(planos) / 40)] for i in range(40)]
    folha(video, [(a + b) / 2 for a, b in escolha], os.path.join(P, "storyboard.jpg"),
          rotulos=[f"{a:.1f}s · {b - a:.1f}s" for a, b in escolha], cols=8)

    def dito(a, b):
        return " ".join(w[2] for w in palavras if a - 0.05 <= w[0] < b).strip()

    ganc = dito(0, 3.0)
    res = {
        "fonte": {k: ref.get(k) for k in ("link", "titulo", "autor", "views", "curtidas", "comentarios", "publicado")},
        "ficha": {"duracao": round(dur, 2), "largura": W, "altura": H, "fps": fps,
                  "formato": "vertical" if H > W else ("quadrado" if H == W else "horizontal")},
        "ritmo": {"planos": len(planos), "plano_medio_s": round(float(np.mean(lens)), 2) if lens else None,
                  "plano_mediano_s": round(float(np.median(lens)), 2) if lens else None,
                  "cortes_por_minuto": round(len(cs) / (dur / 60), 1) if dur else None,
                  "primeiro_corte_s": cs[0] if cs else None,
                  "planos_ate_3s": sum(1 for a, _ in planos if a < 3.0)},
        "fala": {"idioma": idioma, "palavras": len(palavras),
                 "palavras_por_minuto": round(len(palavras) / (tempo_fala / 60), 0) if tempo_fala > 1 else 0,
                 "cobertura": round(tempo_fala / dur, 2) if dur else 0,
                 "primeira_palavra_s": palavras[0][0] if palavras else None, "gancho_falado": ganc},
        "som": musica,
        "planos": [{"de": a, "ate": b, "dur": round(b - a, 2), "fala": dito(a, b)} for a, b in planos],
        "falas": falas,
    }
    util.grava_json(os.path.join(P, "analise.json"), res)
    escreve_md(P, res)
    print(f"PRONTO. {len(planos)} planos, {res['ritmo']['cortes_por_minuto']} cortes/min, "
          f"{res['fala']['palavras_por_minuto']} palavras/min. Gancho falado: \"{ganc[:80]}\"")


def escreve_md(P, r):
    f, ri, fa = r["ficha"], r["ritmo"], r["fala"]
    fo = r["fonte"]
    L = [f"# Análise: {fo.get('titulo') or os.path.basename(P)}", ""]
    if fo.get("link"):
        L.append(f"Fonte: {fo['link']} · {fo.get('autor') or ''} · {fo.get('views') or '?'} views · publicado {fo.get('publicado') or '?'}")
        L.append("")
    L += ["## Ficha técnica",
          f"- {f['formato']}, {f['largura']}x{f['altura']}, {f['fps']} fps, {f['duracao']:.1f} s", "",
          "## Ritmo de edição",
          f"- {ri['planos']} planos; plano médio {ri['plano_medio_s']} s (mediana {ri['plano_mediano_s']} s); "
          f"{ri['cortes_por_minuto']} cortes por minuto",
          f"- Primeiro corte em {ri['primeiro_corte_s']} s; {ri['planos_ate_3s']} planos nos 3 primeiros segundos", "",
          "## Fala",
          f"- Idioma {fa['idioma']}; {fa['palavras']} palavras; {fa['palavras_por_minuto']} por minuto; fala cobre "
          f"{int(100 * fa['cobertura'])}% do vídeo; primeira palavra em {fa['primeira_palavra_s']} s",
          f"- Gancho falado (0 a 3 s): \"{fa['gancho_falado']}\"", ""]
    if r.get("som"):
        s = r["som"]
        L += ["## Som", f"- Volume médio {s['volume_medio_db']} dB; nos trechos sem fala {s['volume_sem_fala_db']} dB "
                        f"({'provável trilha por baixo' if s['provavel_trilha'] else 'quase silêncio entre as falas'})", ""]
    L += ["## Plano a plano", "", "| de | dur | o que é dito |", "|---|---|---|"]
    for p in r["planos"][:120]:
        L.append(f"| {p['de']:.1f} | {p['dur']:.1f} | {p['fala'][:110]} |")
    L += ["", "Imagens: gancho.jpg (0 a 3 s, a cada 0,25 s) e storyboard.jpg (um quadro por plano)."]
    with open(os.path.join(P, "analise.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")


def profunda(nome):
    P = pasta_ref(nome)
    ref = util.le_json(os.path.join(P, "referencia.json"), {})
    video = video_de(P, ref)
    exe = os.path.join(util.RAIZ, ".programas", "rea-venv", "Scripts", "rea-video.exe")
    if not os.path.isfile(exe):
        util.falha("O rea-video não está instalado em .programas/rea-venv.")
    env = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8",
               REA_VIDEO_HOME=os.path.join(util.RAIZ, ".programas", "rea-dados"),
               REA_VIDEO_MODELS=os.path.join(util.RAIZ, ".programas", "rea-dados", "modelos"))
    out = os.path.join(P, "rea")
    print("Rodando o rea-video (na primeira vez baixa uns 200 MB de modelos)...", flush=True)
    r = subprocess.Popen([exe, "decompose", video, "-o", out, "--lang", "en"], env=env, stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT)
    for linha in r.stdout:
        t = linha.decode("utf-8", "replace").rstrip()
        if t:
            print(t[:300], flush=True)
    if r.wait() != 0:
        util.falha("O rea-video parou com erro (veja as linhas acima).")
    s = subprocess.run([exe, "summary", os.path.join(out, "breakdown.json")], env=env, capture_output=True)
    with open(os.path.join(P, "rea-resumo.txt"), "wb") as fh:
        fh.write(s.stdout)
    print("PRONTO. Relatório: rea/report.html · pacote pro Diretor: rea/VIDEO.md · resumo: rea-resumo.txt")


def lista():
    out = []
    if os.path.isdir(PASTA):
        for d in sorted(os.listdir(PASTA)):
            ref = util.le_json(os.path.join(PASTA, d, "referencia.json"))
            if ref:
                a = util.le_json(os.path.join(PASTA, d, "analise.json"))
                out.append({**ref, "analisada": bool(a), "profunda": os.path.isfile(os.path.join(PASTA, d, "rea", "report.html")),
                            "receita": os.path.isfile(os.path.join(PASTA, d, "receita.md")),
                            "ficha": (a or {}).get("ficha"), "ritmo": (a or {}).get("ritmo")})
    return out
