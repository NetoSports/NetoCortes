"""Acervo de estilos: índice único de tudo que sabe fazer vídeo de um jeito (estilos, formatos, legendas, edição).

Fontes: lemo-opuscar (styles/*/style.json), as coleções em terceiros/acervo (cada SKILL.md), os formatos do hypit
(examples/*), os estilos da casa (feitos aqui) e as skills do estúdio que são "jeito de vídeo".
O Diretor NÃO carrega isso tudo: lê só a ficha (caminho) do estilo escolhido. -> terceiros/acervo/indice.json
"""
import json
import os
import re

from . import util

T = os.path.join(util.RAIZ, "terceiros")
ACERVO = os.path.join(T, "acervo")
INDICE = os.path.join(ACERVO, "indice.json")
MIDIA = (".gif", ".webp", ".png", ".jpg", ".jpeg", ".mp4")

GRUPOS = {  # coleção -> (grupo, licença, link)
    "bang-motion": ("Motion graphics", "MIT", "https://github.com/bangtutorial/bang-motion"),
    "motion-graphics-skills": ("Motion graphics", "MIT", "https://github.com/charlie947/motion-graphics-skills"),
    "captioncat": ("Legendas", "MIT", "https://github.com/ItisShikhar/captioncat"),
    "agent-video-editor": ("Edição", "MIT", "https://github.com/kmilo93sd/agent-video-editor"),
    "motionmaxxing": ("Edição", "Apache-2.0", "https://github.com/Tejashmakwana/motionmaxxing"),
    "motion-design-skills": ("Animação", "MIT", "https://github.com/PHANTOMTONYT/motion-design-skills"),
    "motion-craft": ("Motion graphics", "MIT", "https://github.com/RajaskaJanuardani/motion-craft"),
}
GRUPO_IART = {"tiktok-video-skills": "Vídeo curto", "youtube-video-skills": "Vídeo curto", "kinetic-typography-skills": "Tipografia",
              "explainer-video-skills": "Explicativo", "data-animation-skills": "Dados", "b-roll-skills": "Edição",
              "lower-thirds-skills": "Grafismos", "map-animation-skills": "Mapas", "text-message-video-skills": "Vídeo curto",
              "ad-video-skills": "Anúncio", "talking-head-skills": "Edição"}


def rel(p):
    return os.path.relpath(p, util.RAIZ).replace("\\", "/")


def frontmatter(arq):
    txt = open(arq, encoding="utf-8", errors="replace").read(6000)
    m = re.match(r"---\s*\n(.*?)\n---", txt, re.S)
    nome = desc = ""
    if m:
        for linha in m.group(1).splitlines():
            if linha.startswith("name:"):
                nome = linha[5:].strip().strip("'\"")
            elif linha.startswith("description:"):
                desc = linha[12:].strip().strip("'\"")
        if desc in (">", "|", ">-", "|-"):
            desc = " ".join(l.strip() for l in m.group(1).split("description:", 1)[1].splitlines()[1:6] if l.startswith(" "))
    if not desc:
        corpo = re.sub(r"---.*?---", "", txt, count=1, flags=re.S)
        desc = next((l.strip() for l in corpo.splitlines() if l.strip() and not l.startswith("#")), "")
    return nome, re.sub(r"\s+", " ", desc)[:300]


def previa(pasta, raiz_repo):
    for base in (pasta, raiz_repo):
        melhor = None
        for r, ds, fs in os.walk(base):
            ds[:] = [d for d in ds if d not in (".git", "node_modules", "tests", "fonts")]
            if r.count(os.sep) - base.count(os.sep) > 3:
                continue
            for f in sorted(fs):
                if f.lower().endswith(MIDIA) and os.path.getsize(os.path.join(r, f)) < 25_000_000:
                    peso = 0 if f.lower().endswith((".gif", ".webp", ".mp4")) else 1
                    if any(k in f.lower() for k in ("showcase", "preview", "demo", "poster", "cover", "hero")):
                        peso -= 2
                    if melhor is None or peso < melhor[0]:
                        melhor = (peso, os.path.join(r, f))
        if melhor:
            return rel(melhor[1])
        if base == raiz_repo:
            break
    return None


def bonito(s):
    return re.sub(r"[-_]+", " ", s).strip().capitalize()


def construir():
    itens = []
    # 1. estilos da casa
    endrick = os.path.join(util.RAIZ, "filmes", "2026-11-26-endrick-dois-fios")
    if os.path.isdir(endrick):
        itens.append({"id": "casa-colagem-fio", "nome": "Colagem editorial com fio", "grupo": "Nosso estilo", "fonte": "Neto Cortes",
                      "licenca": "nosso", "descricao": "Explicativo de bastidor do futebol: jogador recortado sobre P&B, objetos de papel "
                      "(contrato, recorte de jornal, carimbo), fio como metáfora, placar de dinheiro e legenda serifada com destaque. "
                      "Modelo: o vídeo do Endrick (receita da referência reel-dfhfu9).",
                      "caminho": rel(os.path.join(util.RAIZ, "referencias", "reel-dfhfu9", "receita.md")),
                      "exemplo": rel(os.path.join(endrick, "index.html")),
                      "previa": rel(os.path.join(endrick, "quadros", "t_3.2.jpg")) if os.path.isfile(os.path.join(endrick, "quadros", "t_3.2.jpg")) else None,
                      "usos": ["Explicativo", "Futebol", "Vertical"]})
    bell = os.path.join(util.RAIZ, "filmes", "2026-11-27-bellingham-trivela-psv")
    if os.path.isdir(bell):
        cv = os.path.join(bell, "capas", "_base_36.3.jpg")
        itens.append({"id": "casa-analise-lance", "nome": "Análise de lance (telestrator)", "grupo": "Nosso estilo",
                      "fonte": "Neto Cortes", "licenca": "nosso", "descricao": "Programa de análise: joga, volta a fita, "
                      "congela e desenha (círculo no jogador, caminho da bola, régua de distância), placar e selo "
                      "433 ANÁLISE. Lance reconstituído em código ou, numa 2ª versão, sobre a imagem real. "
                      "Modelo: o gol do Bellingham contra o PSV.",
                      "caminho": "terceiros/lemo-opuscar/styles/telestrator/STYLE.md",
                      "exemplo": rel(os.path.join(bell, "index.html")),
                      "previa": rel(cv) if os.path.isfile(cv) else None, "motor": "canvas próprio + lemo-opuscar",
                      "usos": ["Futebol", "Análise", "Vertical"]})
    itens.append({"id": "casa-corte-live", "nome": "Corte de live do estúdio", "grupo": "Nosso estilo", "fonte": "Neto Cortes", "licenca": "nosso",
                  "descricao": "Flash do auge, gancho escrito, pausas cortadas, legenda palavra a palavra, zoom no pico, selos e barra de progresso.",
                  "caminho": ".claude/skills/cortes-virais/SKILL.md", "previa": None, "usos": ["Cortes", "Vertical", "Horizontal"]})
    itens.append({"id": "casa-reel-codigo", "nome": "Reel de tipografia e fotos", "grupo": "Vídeo curto", "fonte": "reel-por-codigo (HyperFrames)",
                  "licenca": "guia", "descricao": "Reel 9:16 em HTML: tipografia com deriva, fotos com aproximação lenta, trechos dos seus reels e nota de movimento.",
                  "caminho": ".claude/skills/reel-por-codigo/SKILL.md", "previa": None, "usos": ["Reels", "Vertical"]})
    # 2. lemo-opuscar
    est = os.path.join(T, "lemo-opuscar", "styles")
    if os.path.isdir(est):
        for d in sorted(os.listdir(est)):
            sj = util.le_json(os.path.join(est, d, "style.json"))
            if not sj or d.startswith("_"):
                continue
            pv = os.path.join(est, d, "poster.jpg")
            itens.append({"id": f"lemo-{d}", "nome": sj.get("en") or d, "grupo": "Animação em código", "fonte": "lemo-opuscar",
                          "licenca": "MIT (filme feito é seu)", "descricao": sj.get("line") or "", "usos": sj.get("uses", []),
                          "categoria": sj.get("category_en"), "caminho": rel(os.path.join(est, d, "STYLE.md")),
                          "previa": rel(pv) if os.path.isfile(pv) else None, "motor": "lemo-opuscar", "slug": d})
    # 3. hypit
    ex = os.path.join(T, "hypit", "examples")
    if os.path.isdir(ex):
        for d in sorted(os.listdir(ex)):
            rd = os.path.join(ex, d, "README.md")
            if os.path.isfile(rd) and not re.search(r"package|provider|semantic|minimal", d):
                _, desc = frontmatter(rd)
                itens.append({"id": f"hypit-{d}", "nome": bonito(d), "grupo": "Formato viral", "fonte": "hypit", "licenca": "Apache-2.0 com condições",
                              "descricao": desc, "caminho": rel(rd), "previa": previa(os.path.join(ex, d), os.path.join(ex, d)), "motor": "hypit"})
    # 4. coleções
    for colecao in sorted(os.listdir(ACERVO)) if os.path.isdir(ACERVO) else []:
        raiz = os.path.join(ACERVO, colecao)
        if not os.path.isdir(raiz):
            continue
        repos = [os.path.join(raiz, p) for p in sorted(os.listdir(raiz))] if colecao == "iart" else [raiz]
        for repo in repos:
            nome_repo = os.path.basename(repo)
            if colecao == "iart":
                grupo, lic, link = GRUPO_IART.get(nome_repo, "Motion graphics"), "MIT", f"https://github.com/iart-ai/{nome_repo}"
            elif colecao in GRUPOS:
                grupo, lic, link = GRUPOS[colecao]
            else:
                continue
            for r, ds, fs in os.walk(repo):
                ds[:] = [d for d in ds if d not in (".git", "node_modules")]
                if "SKILL.md" in fs:
                    arq = os.path.join(r, "SKILL.md")
                    nome, desc = frontmatter(arq)
                    if re.search(r"naming|lint|commit|test|release|changelog|contribut", nome + " " + desc[:80], re.I):
                        continue
                    if colecao == "captioncat" and "caption" not in (nome + desc).lower():
                        continue
                    itens.append({"id": f"{nome_repo}-{nome or os.path.basename(r)}", "nome": bonito(nome or os.path.basename(r)),
                                  "grupo": grupo, "fonte": nome_repo, "licenca": lic, "link": link, "descricao": desc,
                                  "caminho": rel(arq), "previa": previa(r, repo)})
    vistos, unicos = set(), []
    for i in itens:
        if i["id"] not in vistos:
            vistos.add(i["id"])
            unicos.append(i)
    util.grava_json(INDICE, {"itens": unicos})
    return unicos


def indice(refazer=False):
    d = util.le_json(INDICE)
    if refazer or not d:
        return construir()
    return d["itens"]
