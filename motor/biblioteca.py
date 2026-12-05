"""Biblioteca: todos os vídeos prontos (cortes de live e filmes do zero) com legenda, capas e textos pra postar."""
import os
import re

from . import util

FILMES = os.path.join(util.RAIZ, "filmes")


def rel(p):
    return os.path.relpath(p, util.RAIZ).replace("\\", "/")


def _formato(nome, caminho):
    if "vertical" in nome:
        return "vertical"
    if "horizontal" in nome:
        return "horizontal"
    try:
        w, h = util.tamanho_video(caminho)
        return "vertical" if h > w else "horizontal"
    except Exception:  # noqa: BLE001
        return "?"


def itens():
    out = []
    # cortes de live
    if os.path.isdir(util.PROJETOS):
        for p in sorted(os.listdir(util.PROJETOS)):
            P = os.path.join(util.PROJETOS, p)
            saida, pub = os.path.join(P, "saida"), os.path.join(P, "publicacao")
            if not os.path.isdir(saida):
                continue
            for f in sorted(os.listdir(saida)):
                if not f.endswith(".mp4") or "rascunho" in f:
                    continue
                corte = re.sub(r"-(vertical|horizontal)$", "", f[:-4])
                arqs = [{"rot": "Vídeo", "url": rel(os.path.join(saida, f))}]
                if os.path.isfile(os.path.join(saida, f"{corte}.srt")):
                    arqs.append({"rot": "Legenda (.srt)", "url": rel(os.path.join(saida, f"{corte}.srt"))})
                capas = []
                if os.path.isdir(pub):
                    capas = [rel(os.path.join(pub, c)) for c in sorted(os.listdir(pub)) if c.startswith(corte + "-capa") and c.endswith(".jpg")]
                textos = util.le_json(os.path.join(pub, f"{corte}.json")) if os.path.isdir(pub) else None
                cam = os.path.join(saida, f)
                out.append({"id": f"live/{p}/{f}", "titulo": corte.replace("-", " "), "origem": "Corte de live", "projeto": p,
                            "href": f"#/p/{p}", "video": rel(cam), "formato": _formato(f, cam), "mudou": os.path.getmtime(cam),
                            "tamanho_mb": round(os.path.getsize(cam) / 1e6, 1), "arquivos": arqs, "capas": capas, "textos": textos})
    # filmes do zero
    if os.path.isdir(FILMES):
        for d in sorted(os.listdir(FILMES)):
            P = os.path.join(FILMES, d)
            if not os.path.isdir(P) or d.startswith("_"):  # _pastas = modelos/testes, fora da Biblioteca
                continue
            mp4s = []
            for r, ds, fs in os.walk(P):
                ds[:] = [x for x in ds if x not in ("node_modules", "frames", ".hypit") and not x.startswith(".")]
                mp4s += [os.path.join(r, f) for f in fs if f.endswith(".mp4") and not re.search(r"rascunho|parcial|imagem", f)]
            capas = []
            for r, _, fs in os.walk(P):
                if os.path.basename(r) in ("capas", "capa"):
                    capas += [rel(os.path.join(r, f)) for f in sorted(fs) if f.endswith((".jpg", ".png")) and not f.startswith("_")]
            srts = [os.path.join(r, f) for r, _, fs in os.walk(P) for f in fs if f.endswith(".srt")]
            texto_md = None
            for nome in ("publicacao.md", "legenda.txt"):
                if os.path.isfile(os.path.join(P, nome)):
                    texto_md = open(os.path.join(P, nome), encoding="utf-8").read()
                    break
            for cam in mp4s:
                arqs = [{"rot": "Vídeo", "url": rel(cam)}] + [{"rot": "Legenda (.srt)", "url": rel(s)} for s in srts[:1]]
                for extra, rot in (("CREDITOS.md", "Créditos das imagens"), ("roteiro.md", "Roteiro")):
                    if os.path.isfile(os.path.join(P, extra)):
                        arqs.append({"rot": rot, "url": rel(os.path.join(P, extra))})
                out.append({"id": f"filme/{d}/{os.path.basename(cam)}", "titulo": re.sub(r"^\d{4}-\d{2}-\d{2}-", "", d).replace("-", " "),
                            "origem": "Vídeo do zero", "projeto": d, "href": "#/zero", "video": rel(cam), "formato": _formato(os.path.basename(cam), cam),
                            "mudou": os.path.getmtime(cam), "tamanho_mb": round(os.path.getsize(cam) / 1e6, 1), "arquivos": arqs,
                            "capas": capas, "textos": None, "texto_md": texto_md})
    return sorted(out, key=lambda i: -i["mudou"])
