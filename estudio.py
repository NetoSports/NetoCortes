#!/usr/bin/env python3
"""Neto Cortes · o estúdio no navegador.  py estudio.py  ->  http://localhost:8765

Servidor só da sua máquina (127.0.0.1). Cada botão do estúdio roda um comando do cortes.py numa fila e mostra
o andamento. O Diretor (Claude) recebe as mensagens da caixa de comando.
"""
import datetime
import itertools
import json
import mimetypes
import os
import queue
import re
import subprocess
import sys
import threading
import time
import urllib.parse
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

RAIZ = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, RAIZ)
from motor import util  # noqa: E402

PORTA = int(os.environ.get("PORTA", util.env().get("PORTA", 8765)))
WEB = os.path.join(RAIZ, "web")
PESADOS = {"baixar", "transcrever", "momentos", "montar", "publicar", "sugerir", "quadros", "referencia"}
LEMO = os.path.join(RAIZ, "terceiros", "lemo-opuscar")
AREAS = {"ref": os.path.join(RAIZ, "referencias"), "filme": os.path.join(RAIZ, "filmes"), "estilo": os.path.join(LEMO, "styles")}

JOBS = {}
FILA = queue.Queue()
_ids = itertools.count(1)
_trava = threading.Lock()


def planejamento(cid):
    """Plano do canal (canais/<id>/planejamento.json), o que já foi marcado, o guia e o retrato em texto."""
    base = os.path.join(util.CANAIS, cid)
    plano = util.le_json(os.path.join(base, "planejamento.json"))
    if not plano:
        return {"vazio": True}
    docs = os.path.realpath(os.path.join(RAIZ, "docs"))

    def texto(rel):
        cam = os.path.realpath(os.path.join(RAIZ, rel or ""))
        if not cam.startswith(docs + os.sep) or not cam.endswith(".md") or not os.path.isfile(cam):
            return None
        with open(cam, encoding="utf-8") as f:
            return f.read()
    return {"plano": plano, "estado": util.le_json(os.path.join(base, "planejamento-estado.json"), {}) or {},
            "guia": texto(plano.get("guia")), "retrato": texto(plano.get("retrato"))}


# ---------------------------------------------------------------- tarefas

class Job:
    def __init__(self, tipo, args, projeto=None, rotulo=None):
        self.id = f"{int(time.time())}-{next(_ids)}"
        self.tipo, self.args, self.projeto = tipo, args, projeto
        self.rotulo = rotulo or tipo
        self.estado = "na fila"
        self.log = []
        self.progresso = None
        self.inicio = self.fim = None
        self.proc = None

    def dict(self, com_log=True):
        d = {"id": self.id, "tipo": self.tipo, "projeto": self.projeto, "rotulo": self.rotulo, "estado": self.estado,
             "progresso": self.progresso, "inicio": self.inicio, "fim": self.fim}
        if com_log:
            d["log"] = self.log[-400:]
        return d

    def rodar(self):
        self.estado, self.inicio = "rodando", time.time()
        env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUNBUFFERED="1")
        try:
            self.proc = subprocess.Popen([sys.executable, "-u", os.path.join(RAIZ, "cortes.py"), *self.args], cwd=RAIZ, stdin=subprocess.DEVNULL,
                                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env)
            for linha in self.proc.stdout:
                t = linha.decode("utf-8", "replace").rstrip()
                if not t or "Warning" in t and "ctranslate2" in t:
                    continue
                m = re.match(r"PROGRESSO (\d+(?:\.\d+)?)\s*(.*)", t)
                if m:
                    self.progresso = float(m.group(1))
                    if m.group(2):
                        self._linha(m.group(2), substitui=True)
                    continue
                self._linha(t)
            rc = self.proc.wait()
            self.estado = "pronto" if rc == 0 else ("parado" if self.estado == "parando" else "erro")
            if rc == 0:
                self.progresso = 100
        except Exception as e:  # noqa: BLE001
            self.log.append(f"ERRO: {e}")
            self.estado = "erro"
        self.fim = time.time()
        os.makedirs(os.path.join(RAIZ, "cache", "tarefas"), exist_ok=True)
        with open(os.path.join(RAIZ, "cache", "tarefas", f"{self.id}.json"), "w", encoding="utf-8") as f:
            json.dump(self.dict(), f, ensure_ascii=False)

    def _linha(self, t, substitui=False):
        if substitui and self.log and self.log[-1].startswith("… "):
            self.log[-1] = "… " + t
        else:
            self.log.append(("… " + t) if substitui else t)

    def parar(self):
        if self.proc and self.proc.poll() is None:
            self.estado = "parando"
            self.proc.terminate()
        elif self.estado == "na fila":
            self.estado = "parado"


def trabalhador():
    while True:
        job = FILA.get()
        if job.estado == "na fila":
            job.rodar()


def nova_tarefa(tipo, args, projeto=None, rotulo=None):
    job = Job(tipo, args, projeto, rotulo)
    with _trava:
        JOBS[job.id] = job
    if tipo in PESADOS:
        FILA.put(job)
    else:
        threading.Thread(target=job.rodar, daemon=True).start()
    return job


# ---------------------------------------------------------------- projetos

def resumo_projeto(nome):
    P = os.path.join(util.PROJETOS, nome)
    proj = util.le_json(os.path.join(P, "projeto.json"), {}) or {}
    tr = util.le_json(os.path.join(P, "transcricao.json"))
    dur = proj.get("duracao") or 0
    saida = os.path.join(P, "saida")
    videos = sorted(f for f in os.listdir(saida) if f.endswith(".mp4")) if os.path.isdir(saida) else []
    cortes = (util.le_json(os.path.join(P, "cortes.json"), {}) or {}).get("cortes", [])
    etapa = "fonte"
    if proj.get("video"):
        etapa = "transcrever"
    if tr and dur and tr.get("pronto_ate", 0) >= dur - 1:
        etapa = "momentos"
    if os.path.isfile(os.path.join(P, "momentos.json")):
        etapa = "cortes"
    if cortes:
        etapa = "montar"
    if videos:
        etapa = "publicar"
    return {"nome": nome, "canal": proj.get("canal"), "duracao": dur, "titulo_original": proj.get("titulo_original"),
            "autor_original": proj.get("autor_original"), "tem_video": bool(proj.get("video")),
            "transcrito": round(100 * tr.get("pronto_ate", 0) / dur) if tr and dur else 0,
            "cortes": len(cortes), "videos": len(videos), "etapa": etapa,
            "mudou": os.path.getmtime(os.path.join(P, "projeto.json")) if os.path.isfile(os.path.join(P, "projeto.json")) else 0}


def projeto_completo(nome):
    P = util.pasta_projeto(nome)
    proj = util.le_json(os.path.join(P, "projeto.json"), {}) or {}
    pub = {}
    pp = os.path.join(P, "publicacao")
    if os.path.isdir(pp):
        for f in os.listdir(pp):
            if f.endswith(".json"):
                pub[f[:-5]] = util.le_json(os.path.join(pp, f))
    saida = os.path.join(P, "saida")
    arquivos = sorted(os.listdir(saida)) if os.path.isdir(saida) else []
    capas = sorted(f for f in os.listdir(pp) if f.endswith(".jpg")) if os.path.isdir(pp) else []
    video_url = None
    if proj.get("video"):
        video_url = f"/arquivo/{nome}/__fonte__"
    return {"resumo": resumo_projeto(nome), "projeto": proj,
            "cortes": util.le_json(os.path.join(P, "cortes.json"), {"cortes": []}),
            "momentos": util.le_json(os.path.join(P, "momentos.json")), "publicacao": pub,
            "saida": arquivos, "capas": capas, "video_url": video_url,
            "tem_transcricao": os.path.isfile(os.path.join(P, "transcricao.txt")), "custos": custo_de(P)}


def arquivo_area(area, resto):
    base = AREAS.get(area)
    if not base:
        return None
    alvo = os.path.realpath(os.path.join(base, resto))
    if not alvo.startswith(os.path.realpath(base) + os.sep) or not os.path.isfile(alvo):
        return None
    return alvo


def estilos_lemo():
    out = []
    pasta = os.path.join(LEMO, "styles")
    if not os.path.isdir(pasta):
        return out
    for d in sorted(os.listdir(pasta)):
        sj = util.le_json(os.path.join(pasta, d, "style.json"))
        if not sj or d.startswith("_"):
            continue
        out.append({"slug": d, "nome": sj.get("en") or d, "categoria": sj.get("category_en"), "usos": sj.get("uses", []),
                    "linha": sj.get("line"), "poster": os.path.isfile(os.path.join(pasta, d, "poster.jpg"))})
    return out


def lista_filmes():
    out = []
    base = AREAS["filme"]
    if not os.path.isdir(base):
        return out
    for d in sorted(os.listdir(base), reverse=True):
        P = os.path.join(base, d)
        if not os.path.isdir(P):
            continue
        mp4s = []
        for raiz, pastas, arqs in os.walk(P):
            pastas[:] = [x for x in pastas if x not in ("node_modules", "frames", "_q") and not x.startswith(".")]
            if raiz.count(os.sep) - P.count(os.sep) > 3:
                continue
            for a in arqs:
                if a.endswith(".mp4") and not a.endswith(".parcial.mp4"):
                    mp4s.append(os.path.relpath(os.path.join(raiz, a), base).replace("\\", "/"))
        out.append({"nome": d, "videos": sorted(mp4s), "roteiro": os.path.isfile(os.path.join(P, "roteiro.md")),
                    "mudou": os.path.getmtime(P), "custos": custo_de(P)})
    return sorted(out, key=lambda f: -f["mudou"])


def custo_de(pasta):
    from motor import custos
    return custos.resumo(pasta) if os.path.isfile(os.path.join(pasta, "custos.json")) else None


def todos_custos():
    from motor import custos
    out = []
    for area, base in (("live", util.PROJETOS), ("filme", AREAS["filme"]), ("referencia", AREAS["ref"])):
        if not os.path.isdir(base):
            continue
        for d in sorted(os.listdir(base)):
            r = custo_de(os.path.join(base, d))
            if r:
                out.append({"area": area, "nome": d, **r})
    tot = sum(x["usd_total"] for x in out)
    c = custos.cotacao()
    return {"itens": out, "usd_total": round(tot, 2), "brl_total": round(tot * c["usd_brl"], 2), "cotacao": c,
            "tokens_total": sum(x["tokens_total"] for x in out), "caracteres": sum(x["caracteres"] for x in out)}


def caminho_arquivo(nome, resto):
    P = util.pasta_projeto(nome)
    if resto == "__fonte__":
        return util.fonte_video(P)
    alvo = os.path.realpath(os.path.join(P, resto))
    if not alvo.startswith(os.path.realpath(P) + os.sep) or not os.path.isfile(alvo):
        return None
    return alvo


# ---------------------------------------------------------------- HTTP

class Estudio(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):
        pass

    def _json(self, dados, cod=200):
        corpo = json.dumps(dados, ensure_ascii=False).encode("utf-8")
        self.send_response(cod)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(corpo)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(corpo)

    def _erro(self, msg, cod=400):
        self._json({"erro": msg}, cod)

    def _corpo(self):
        n = int(self.headers.get("Content-Length") or 0)
        if not n:
            return {}
        return json.loads(self.rfile.read(n).decode("utf-8") or "{}")

    def _arquivo(self, caminho, baixar=False):
        tam = os.path.getsize(caminho)
        tipo = mimetypes.guess_type(caminho)[0] or "application/octet-stream"
        if caminho.endswith((".srt", ".txt", ".json", ".ass")):
            tipo = "text/plain; charset=utf-8"
        faixa = self.headers.get("Range")
        ini, fim = 0, tam - 1
        if faixa and faixa.startswith("bytes="):
            a, _, b = faixa[6:].partition("-")
            if a:
                ini = int(a)
                fim = int(b) if b else tam - 1
            elif b:
                ini = max(0, tam - int(b))
            fim = min(fim, tam - 1)
            self.send_response(206)
            self.send_header("Content-Range", f"bytes {ini}-{fim}/{tam}")
        else:
            self.send_response(200)
        self.send_header("Content-Type", tipo)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(fim - ini + 1))
        if os.path.realpath(caminho).startswith(os.path.realpath(WEB)):
            self.send_header("Cache-Control", "no-cache")  # a página sempre pega a versão nova do estúdio
        if baixar:
            self.send_header("Content-Disposition", f'attachment; filename="{os.path.basename(caminho)}"')
        self.end_headers()
        with open(caminho, "rb") as f:
            f.seek(ini)
            falta = fim - ini + 1
            try:
                while falta > 0:
                    pedaco = f.read(min(1 << 20, falta))
                    if not pedaco:
                        break
                    self.wfile.write(pedaco)
                    falta -= len(pedaco)
            except (ConnectionResetError, BrokenPipeError, ConnectionAbortedError):
                pass

    # ------------------------------------------------ GET
    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        q = urllib.parse.parse_qs(u.query)
        partes = [urllib.parse.unquote(p) for p in u.path.strip("/").split("/") if p]
        try:
            if not partes or partes[0] in ("index.html",):
                return self._arquivo(os.path.join(WEB, "index.html"))
            if partes[0] == "web":
                alvo = os.path.realpath(os.path.join(WEB, *partes[1:]))
                if alvo.startswith(os.path.realpath(WEB)) and os.path.isfile(alvo):
                    return self._arquivo(alvo)
                return self._erro("não achei", 404)
            if partes[0] == "arquivo" and len(partes) >= 3:
                alvo = caminho_arquivo(partes[1], "/".join(partes[2:]))
                if not alvo:
                    return self._erro("não achei", 404)
                return self._arquivo(alvo, baixar="baixar" in q)
            if partes[:2] == ["api", "projetos"] and len(partes) == 2:
                nomes = [d for d in os.listdir(util.PROJETOS) if os.path.isfile(os.path.join(util.PROJETOS, d, "projeto.json"))] \
                    if os.path.isdir(util.PROJETOS) else []
                return self._json(sorted((resumo_projeto(n) for n in nomes), key=lambda r: -r["mudou"]))
            if partes[:2] == ["api", "projetos"] and len(partes) == 3:
                return self._json(projeto_completo(partes[2]))
            if partes[:2] == ["api", "projetos"] and len(partes) == 4 and partes[3] == "trecho":
                P = util.pasta_projeto(partes[2])
                tr = util.le_json(os.path.join(P, "transcricao.json")) or {"falas": []}
                a, b = float(q.get("de", [0])[0]), float(q.get("ate", [0])[0])
                return self._json([f for f in tr["falas"] if f[1] >= a and f[0] <= b])
            if partes[:2] == ["api", "tarefas"]:
                if len(partes) == 3:
                    j = JOBS.get(partes[2])
                    return self._json(j.dict()) if j else self._erro("não achei", 404)
                proj = q.get("projeto", [None])[0]
                lista = [j.dict(com_log=False) for j in JOBS.values() if not proj or j.projeto == proj]
                return self._json(sorted(lista, key=lambda j: j["id"], reverse=True)[:50])
            if partes[:2] == ["api", "canais"]:
                return self._json(util.lista_canais())
            if partes[0] in AREAS and len(partes) >= 3 and partes[0] != "api":
                if partes[0] == "ref" and partes[2] == "__video__":
                    from motor import referencia as R
                    P = R.pasta_ref(partes[1])
                    return self._arquivo(R.video_de(P, util.le_json(os.path.join(P, "referencia.json"), {})))
                alvo = arquivo_area(partes[0], "/".join(partes[1:]))
                return self._arquivo(alvo, baixar="baixar" in q) if alvo else self._erro("não achei", 404)
            if partes[:2] == ["api", "referencias"]:
                from motor import referencia as R
                if len(partes) == 2:
                    return self._json(R.lista())
                P = R.pasta_ref(partes[2])
                ler = lambda n: open(os.path.join(P, n), encoding="utf-8").read() if os.path.isfile(os.path.join(P, n)) else None  # noqa: E731
                return self._json({"ref": util.le_json(os.path.join(P, "referencia.json"), {}),
                                   "analise": util.le_json(os.path.join(P, "analise.json")),
                                   "analise_md": ler("analise.md"), "receita_md": ler("receita.md"),
                                   "rea_resumo": ler("rea-resumo.txt"),
                                   "rea": os.path.isfile(os.path.join(P, "rea", "report.html")),
                                   "imagens": [n for n in ("gancho.jpg", "storyboard.jpg") if os.path.isfile(os.path.join(P, n))],
                                   "custos": custo_de(P)})
            if partes[:2] == ["api", "desempenho"]:
                from motor import desempenho
                cid = q.get("canal", ["classico-433"])[0]
                r = desempenho.resumo(cid)
                if (r.get("vazio") or r.get("velho")) and not any(j.tipo == "desempenho" and j.estado in ("rodando", "na fila") for j in JOBS.values()):
                    if os.path.isfile(os.path.join(util.CANAIS, cid, "canal.json")) and (util.le_json(os.path.join(util.CANAIS, cid, "canal.json"), {}) or {}).get("youtube"):
                        nova_tarefa("desempenho", ["desempenho", "atualizar", cid], None, "Atualizando números do YouTube")
                        r["atualizando"] = True
                return self._json(r)
            if partes[:2] == ["api", "planejamento"]:
                cid = q.get("canal", ["classico-433"])[0]
                if not util.nome_valido(cid):
                    return self._erro("canal inválido")
                return self._json(planejamento(cid))
            if partes[:2] == ["api", "custos"]:
                return self._json(todos_custos())
            if partes[:2] == ["api", "biblioteca"]:
                from motor import biblioteca
                return self._json(biblioteca.itens())
            if partes[:2] == ["api", "acervo"]:
                from motor import acervo
                return self._json(acervo.indice(refazer="refazer" in q))
            if partes[0] == "r" and len(partes) >= 2:
                # arquivos do estúdio por caminho relativo (só leitura, só nestas pastas)
                alvo = os.path.realpath(os.path.join(RAIZ, *partes[1:]))
                livres = [os.path.realpath(os.path.join(RAIZ, p)) + os.sep for p in ("projetos", "filmes", "referencias", "terceiros")]
                if any(alvo.startswith(l) for l in livres) and os.path.isfile(alvo):
                    return self._arquivo(alvo, baixar="baixar" in q)
                return self._erro("não achei", 404)
            if partes[:2] == ["api", "estilos"]:
                return self._json(estilos_lemo())
            if partes[:2] == ["api", "filmes"]:
                return self._json(lista_filmes())
            if partes[:2] == ["api", "tendencias"]:
                pasta = os.path.join(RAIZ, "tendencias")
                if len(partes) == 3:
                    alvo = os.path.realpath(os.path.join(pasta, partes[2]))
                    if alvo.startswith(os.path.realpath(pasta)) and os.path.isfile(alvo):
                        return self._json(util.le_json(alvo))
                    return self._erro("não achei", 404)
                arqs = sorted((f for f in os.listdir(pasta) if f.endswith(".json")), reverse=True) if os.path.isdir(pasta) else []
                return self._json(arqs[:60])
            if partes[:2] == ["api", "sistema"]:
                return self._json(sistema(com_diretor="diretor" in q))
            return self._erro("não achei", 404)
        except util.Falha as e:
            return self._erro(str(e))
        except Exception as e:  # noqa: BLE001
            return self._erro(f"{type(e).__name__}: {e}", 500)

    def do_HEAD(self):
        self.do_GET()

    # ------------------------------------------------ POST / PUT
    def do_POST(self):
        u = urllib.parse.urlparse(self.path)
        partes = [urllib.parse.unquote(p) for p in u.path.strip("/").split("/") if p]
        q = urllib.parse.parse_qs(u.query)
        try:
            if partes[:3] == ["api", "desempenho", "atualizar"]:
                cid = self._corpo().get("canal") or "classico-433"
                if not util.nome_valido(cid):
                    return self._erro("canal inválido")
                job = nova_tarefa("desempenho", ["desempenho", "atualizar", cid], None, "Atualizando números do YouTube")
                return self._json({"tarefa": job.id})
            if partes[:3] == ["api", "imagem", "capa"]:
                # melhora uma capa pronta com o Nano Banana; a nova vai ao lado da original (<nome>-ia.jpg)
                d = self._corpo()
                rel = (d.get("arquivo") or "").replace("\\", "/").lstrip("/")
                cam = os.path.realpath(os.path.join(RAIZ, rel))
                base = os.path.realpath(RAIZ)
                if not (cam.startswith(os.path.join(base, "filmes") + os.sep) or cam.startswith(os.path.join(base, "projetos") + os.sep)) \
                        or not cam.lower().endswith((".jpg", ".jpeg", ".png")) or not os.path.isfile(cam):
                    return self._erro("capa não encontrada")
                if not util.env().get("GEMINI_API_KEY"):
                    return self._erro("Falta a GEMINI_API_KEY no .env")
                modelo = d.get("modelo") if d.get("modelo") in ("2", "lite", "pro") else "2"
                args = ["imagem", "capa", os.path.relpath(cam, RAIZ), f"--modelo={modelo}"]
                if (d.get("pedido") or "").strip():
                    args.append(f"--pedido={d['pedido'].strip()[:600]}")
                job = nova_tarefa("imagem", args, None, f"Capa com IA: {os.path.basename(cam)}")
                return self._json({"tarefa": job.id})
            if partes[:2] == ["api", "material"]:
                return self._material(q.get("pasta", [""])[0], q.get("nome", ["arquivo"])[0])
            if partes[:2] == ["api", "upload"] and len(partes) == 3:
                return self._upload(partes[2], q.get("nome", ["live.mp4"])[0])
            if partes[:2] == ["api", "guias"]:
                # guarda o texto de um guia de referência aberto no navegador (docs/guias/<nome>.txt)
                nome = q.get("nome", [""])[0]
                if not util.nome_valido(nome):
                    return self._erro("nome inválido")
                n = int(self.headers.get("Content-Length") or 0)
                os.makedirs(os.path.join(RAIZ, "docs", "guias"), exist_ok=True)
                with open(os.path.join(RAIZ, "docs", "guias", f"{nome}.txt"), "wb") as f:
                    f.write(self.rfile.read(n))
                return self._json({"ok": True})
            d = self._corpo()
            if partes[:2] == ["api", "projetos"] and len(partes) == 2:
                nome = (d.get("nome") or "").strip().lower()
                nome = re.sub(r"[^a-z0-9-]+", "-", nome).strip("-") or datetime.date.today().strftime("live-%Y-%m-%d")
                args = ["novo", nome, d.get("fonte") or "https://", f"--canal={d.get('canal') or 'padrao'}"]
                if not d.get("fonte"):  # só a pasta: o vídeo vem por upload
                    os.makedirs(os.path.join(util.PROJETOS, nome), exist_ok=True)
                    util.grava_json(os.path.join(util.PROJETOS, nome, "projeto.json"),
                                    {"nome": nome, "canal": d.get("canal") or "padrao", "idioma": "pt"})
                    return self._json({"nome": nome})
                r = subprocess.run([sys.executable, os.path.join(RAIZ, "cortes.py"), *args], cwd=RAIZ, capture_output=True)
                saida = r.stdout.decode("utf-8", "replace")
                if r.returncode != 0:
                    return self._erro(saida.replace("ERRO: ", "").strip())
                job = None
                if d["fonte"].startswith("http"):
                    job = nova_tarefa("baixar", ["baixar", nome], nome, "Baixando a live")
                return self._json({"nome": nome, "tarefa": job.id if job else None})
            if partes[:2] == ["api", "projetos"] and len(partes) == 4 and partes[3] == "etapa":
                return self._etapa(partes[2], d)
            if partes[:2] == ["api", "tarefas"] and len(partes) == 4 and partes[3] == "parar":
                j = JOBS.get(partes[2])
                if j:
                    j.parar()
                return self._json({"ok": True})
            if partes[:2] == ["api", "referencias"] and len(partes) == 2:
                nome = re.sub(r"[^a-z0-9-]+", "-", (d.get("nome") or "").strip().lower()).strip("-")
                if not nome or not d.get("fonte"):
                    return self._erro("Dê um nome e cole o link ou o caminho do vídeo.")
                job = nova_tarefa("referencia", ["referencia", "nova", nome, d["fonte"], "--analisar"], "_ref-" + nome,
                                  "Referência: " + nome)
                return self._json({"nome": nome, "tarefa": job.id})
            if partes[:2] == ["api", "referencias"] and len(partes) == 4 and partes[3] == "etapa":
                etapa = d.get("etapa")
                if etapa not in ("analisar", "profunda"):
                    return self._erro("etapa desconhecida")
                job = nova_tarefa("referencia", ["referencia", etapa, partes[2]], "_ref-" + partes[2],
                                  ("Analisando " if etapa == "analisar" else "Análise profunda: ") + partes[2])
                return self._json({"tarefa": job.id})
            if partes[:2] == ["api", "diretor"]:
                msg = (d.get("mensagem") or "").strip()
                if not msg:
                    return self._erro("Escreva o comando.")
                args = ["diretor", msg] + ([f"--projeto={d['projeto']}"] if d.get("projeto") else []) + (["--nova"] if d.get("nova") else [])
                if d.get("modelo") in ("opus", "sonnet", "haiku"):
                    args.append(f"--modelo={d['modelo']}")
                job = nova_tarefa("diretor", args, d.get("projeto"), "Diretor: " + msg[:60])
                return self._json({"tarefa": job.id})
            if partes[:2] == ["api", "tendencias"]:
                tipo = d.get("tipo")
                if tipo == "google":
                    args = ["tendencias", "google", f"--geo={d.get('geo') or 'BR'}"]
                elif tipo == "youtube" and d.get("termo"):
                    args = ["tendencias", "youtube", d["termo"], f"--periodo={d.get('periodo') or 'semana'}"]
                elif tipo == "canal" and d.get("link"):
                    args = ["tendencias", "canal", d["link"]]
                else:
                    return self._erro("Escolha o tipo e preencha o termo ou o link.")
                job = nova_tarefa("tendencias", args, None, "Tendências: " + (d.get("termo") or d.get("link") or tipo))
                return self._json({"tarefa": job.id})
            if partes[:2] == ["api", "abrir"]:
                alvo = util.pasta_projeto(d["projeto"]) if d.get("projeto") else RAIZ
                if d.get("sub") in ("saida", "publicacao"):
                    alvo = os.path.join(alvo, d["sub"])
                os.makedirs(alvo, exist_ok=True)
                subprocess.Popen(["explorer", os.path.normpath(alvo)])
                return self._json({"ok": True})
            return self._erro("não achei", 404)
        except util.Falha as e:
            return self._erro(str(e))
        except Exception as e:  # noqa: BLE001
            return self._erro(f"{type(e).__name__}: {e}", 500)

    def do_PUT(self):
        u = urllib.parse.urlparse(self.path)
        partes = [urllib.parse.unquote(p) for p in u.path.strip("/").split("/") if p]
        try:
            d = self._corpo()
            if partes[:2] == ["api", "projetos"] and len(partes) == 4 and partes[3] == "cortes":
                P = util.pasta_projeto(partes[2])
                for c in d.get("cortes", []):
                    if not util.nome_valido(c.get("nome", "")):
                        return self._erro(f"Nome de corte inválido: {c.get('nome')!r}")
                util.grava_json(os.path.join(P, "cortes.json"), d)
                return self._json({"ok": True})
            if partes[:2] == ["api", "projetos"] and len(partes) == 4 and partes[3] == "projeto":
                P = util.pasta_projeto(partes[2])
                proj = util.le_json(os.path.join(P, "projeto.json"), {})
                for k in ("canal", "modelo_transcricao", "idioma", "autor_original", "link_autor"):
                    if k in d:
                        proj[k] = d[k]
                util.grava_json(os.path.join(P, "projeto.json"), proj)
                return self._json({"ok": True})
            if partes[:2] == ["api", "projetos"] and len(partes) == 5 and partes[3] == "publicacao":
                P = util.pasta_projeto(partes[2])
                if not util.nome_valido(partes[4]):
                    return self._erro("nome inválido")
                d["origem"] = d.get("origem") if d.get("origem") != "automatico" else "editado"
                util.grava_json(os.path.join(P, "publicacao", f"{partes[4]}.json"), d)
                return self._json({"ok": True})
            if partes[:3] == ["api", "planejamento", "estado"]:
                cid, chave, valor = d.get("canal") or "", str(d.get("chave") or ""), str(d.get("valor") or "")
                if not util.nome_valido(cid) or not os.path.isfile(os.path.join(util.CANAIS, cid, "planejamento.json")):
                    return self._erro("canal sem planejamento")
                if not re.fullmatch(r"[a-z0-9-]{1,20}", chave) or valor not in ("", "roteiro", "pronto", "publicado", "feito"):
                    return self._erro("marcação inválida")
                arq = os.path.join(util.CANAIS, cid, "planejamento-estado.json")
                with _trava:
                    est = util.le_json(arq, {}) or {}
                    est.pop(chave, None)
                    if valor:
                        est[chave] = valor
                    util.grava_json(arq, est)
                return self._json(est)
            if partes[:3] == ["api", "biblioteca", "estado"]:
                from motor import biblioteca
                return self._json(biblioteca.gravar_estado(d.get("id", ""), d))
            if partes[:2] == ["api", "canais"] and len(partes) == 3:
                cid = partes[2]
                if not util.nome_valido(cid):
                    return self._erro("id inválido")
                d.pop("id", None)
                util.grava_json(os.path.join(util.CANAIS, cid, "canal.json"), d)
                return self._json({"ok": True})
            return self._erro("não achei", 404)
        except util.Falha as e:
            return self._erro(str(e))

    def _material(self, pasta, arq):
        """Material do usuário (fotos, escudos, vídeos de referência) pra um vídeo do zero: filmes/_entrada/<pasta>/."""
        if not re.fullmatch(r"[a-z0-9-]{3,60}", pasta or ""):
            return self._erro("pasta inválida")
        arq = re.sub(r"[^\w.-]+", "-", os.path.basename(arq)).strip("-") or "arquivo"
        if not re.search(r"\.(jpe?g|png|webp|gif|svg|mp4|mov|webm|mp3|wav|m4a|pdf|txt|md)$", arq, re.I):
            return self._erro("tipo de arquivo não aceito")
        dst = os.path.join(RAIZ, "filmes", "_entrada", pasta, arq)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        falta = int(self.headers.get("Content-Length") or 0)
        if falta > 2 << 30:
            return self._erro("arquivo grande demais (máx. 2 GB)")
        with open(dst, "wb") as f:
            while falta > 0:
                pedaco = self.rfile.read(min(4 << 20, falta))
                if not pedaco:
                    break
                f.write(pedaco)
                falta -= len(pedaco)
        return self._json({"ok": True, "caminho": os.path.relpath(dst, RAIZ).replace("\\", "/"), "mb": round(os.path.getsize(dst) / 1e6, 1)})

    def _upload(self, nome, arq):
        P = util.pasta_projeto(nome)
        arq = re.sub(r"[^\w.-]+", "-", os.path.basename(arq)) or "live.mp4"
        dst = os.path.join(P, "fonte", arq)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        falta = int(self.headers.get("Content-Length") or 0)
        with open(dst, "wb") as f:
            while falta > 0:
                pedaco = self.rfile.read(min(4 << 20, falta))
                if not pedaco:
                    break
                f.write(pedaco)
                falta -= len(pedaco)
        proj = util.le_json(os.path.join(P, "projeto.json"), {})
        proj["video"] = "fonte/" + arq
        proj["duracao"] = util.duracao(dst)
        util.grava_json(os.path.join(P, "projeto.json"), proj)
        return self._json({"ok": True, "duracao": proj["duracao"]})

    def _etapa(self, nome, d):
        util.pasta_projeto(nome)
        etapa = d.get("etapa")
        cortes = [c for c in d.get("cortes", []) if util.nome_valido(c)]
        mapa = {
            "baixar": (["baixar", nome], "Baixando a live"),
            "transcrever": (["transcrever", nome] + ([f"--modelo={d['modelo']}"] if d.get("modelo") else []), "Transcrevendo"),
            "momentos": (["momentos", nome, f"--quantos={int(d.get('quantos') or 12)}",
                          f"--duracao={float(d.get('duracao') or 40)}"], "Achando os melhores momentos"),
            "sugerir": (["sugerir", nome, f"--quantos={int(d.get('quantos') or 6)}"], "Sugerindo cortes (automático)"),
            "montar": (["montar", nome, *cortes] + (["--rascunho"] if d.get("rascunho") else []),
                       ("Rascunho" if d.get("rascunho") else "Montando") + (f": {', '.join(cortes)}" if cortes else " todos os cortes")),
            "publicar": (["publicar", nome, *cortes], "Textos e capas"),
            "quadros": (["quadros", nome, *(cortes[:1] or ["?"])], "Folha de quadros"),
        }
        if etapa not in mapa:
            return self._erro("etapa desconhecida")
        args, rotulo = mapa[etapa]
        job = nova_tarefa(etapa, args, nome, rotulo)
        return self._json({"tarefa": job.id})


def sistema(com_diretor=False):
    import shutil
    from motor import diretor
    itens = {
        "ffmpeg": bool(shutil.which("ffmpeg")),
        "faster_whisper": _tem("faster_whisper"),
        "yt_dlp": _tem("yt_dlp"),
        "fontes": os.path.isdir(os.path.join(RAIZ, "node_modules", "@fontsource")),
        "elevenlabs": bool(util.env().get("ELEVENLABS_API_KEY")),
        "claude_instalado": bool(diretor.achar_claude()),
    }
    itens["diretor_confiavel"] = pasta_confiavel()
    if com_diretor:
        itens["diretor"] = diretor.estado()
    return itens


def pasta_confiavel():
    """O Claude Code só usa as permissões do .claude/settings.json depois que a pessoa confia na pasta (só leitura)."""
    try:
        cfg = json.load(open(os.path.expanduser("~/.claude.json"), encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return None
    alvo = os.path.normcase(os.path.normpath(RAIZ))
    for k, v in (cfg.get("projects") or {}).items():
        if os.path.normcase(os.path.normpath(k)) == alvo:
            return bool(v.get("hasTrustDialogAccepted"))
    return False


def _tem(mod):
    import importlib.util
    return importlib.util.find_spec(mod) is not None


def recarregar_historico():
    """As tarefas terminadas ficam em cache/tarefas: recarrega as últimas (a conversa com o Diretor volta a aparecer)."""
    pasta = os.path.join(RAIZ, "cache", "tarefas")
    if not os.path.isdir(pasta):
        return
    for arq in sorted(os.listdir(pasta))[-200:]:
        d = util.le_json(os.path.join(pasta, arq))
        if not d or d.get("id") in JOBS:
            continue
        j = Job(d.get("tipo"), [], d.get("projeto"), d.get("rotulo"))
        j.id, j.estado, j.log = d["id"], d.get("estado"), d.get("log", [])
        j.progresso, j.inicio, j.fim = d.get("progresso"), d.get("inicio"), d.get("fim")
        JOBS[j.id] = j


def main():
    os.makedirs(util.PROJETOS, exist_ok=True)
    url = f"http://localhost:{PORTA}"

    class Servidor(ThreadingHTTPServer):
        allow_reuse_address = False  # no Windows o reuso deixa DOIS estúdios na mesma porta (um com código velho)

        def server_bind(self):
            import socket
            if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
                self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
            super().server_bind()
    try:
        srv = Servidor(("127.0.0.1", PORTA), Estudio)
    except OSError:
        print(f"O estúdio já está aberto em {url}.", flush=True)
        if "--sem-navegador" not in sys.argv:
            webbrowser.open(url)
        return
    recarregar_historico()
    threading.Thread(target=trabalhador, daemon=True).start()
    print(f"Neto Cortes no ar: {url}  (deixe esta janela aberta; Ctrl+C fecha)", flush=True)
    if "--sem-navegador" not in sys.argv:
        threading.Timer(1.0, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
