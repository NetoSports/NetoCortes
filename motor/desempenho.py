"""Desempenho dos canais no YouTube: números públicos (sem login, sem crédito) + o que o vidIQ trouxer.

    py cortes.py desempenho atualizar [canal]     lista vídeos e Shorts do canal, grava a foto do dia
    py cortes.py desempenho ver [canal]           resumo curto no terminal

Canal = id em canais/<id>/canal.json com o campo "youtube" (ex.: "@oclassico433").
Fotos em cache/desempenho/<canal>/fotos/<AAAA-MM-DD>.json (uma por dia; a última do dia vale). Detalhes de cada
vídeo (data, curtidas, comentários) ficam em videos.json e só são buscados uma vez por vídeo (depois só as views).
O vidIQ só é acessível pelo Claude: as sessões gravam cache/desempenho/<canal>/vidiq.json (ver CLAUDE.md).
"""
import datetime
import json
import os
import subprocess
import sys
import time

from . import util

BASE = os.path.join(util.RAIZ, "cache", "desempenho")


def _canal_cfg(cid):
    c = util.le_json(os.path.join(util.CANAIS, cid, "canal.json"), {}) or {}
    if not c.get("youtube"):
        util.falha(f"O canal {cid} não tem o campo \"youtube\" (ex.: \"@oclassico433\") no canal.json.")
    return c


def _ytdlp_json(url, plano=True):
    args = [sys.executable, "-m", "yt_dlp", "-q", "--no-warnings", "-J", "--skip-download"] + (["--flat-playlist"] if plano else []) + [url]
    r = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
    if r.returncode != 0 or not r.stdout.strip():
        return None
    return json.loads(r.stdout)


def atualizar(cid="classico-433"):
    c = _canal_cfg(cid)
    P = os.path.join(BASE, cid)
    os.makedirs(os.path.join(P, "fotos"), exist_ok=True)
    handle = c["youtube"].lstrip("@")
    lista, inscritos, nome = [], None, c.get("nome")
    for aba, tipo in (("videos", "longo"), ("shorts", "short")):
        d = _ytdlp_json(f"https://www.youtube.com/@{handle}/{aba}")
        if not d:
            continue
        inscritos = d.get("channel_follower_count") or inscritos
        nome = d.get("channel") or nome
        for e in d.get("entries") or []:
            if e.get("id"):
                lista.append({"id": e["id"], "titulo": e.get("title") or "", "views": e.get("view_count"), "duracao": e.get("duration"), "tipo": tipo})
    if not lista:
        util.falha(f"Não consegui ler o canal @{handle} no YouTube (sem internet ou o YouTube mudou).")
    det = util.le_json(os.path.join(P, "videos.json"), {}) or {}
    novos = lista  # a lista plana arredonda views acima de mil ("9,6 mil"): busca o número exato de cada vídeo
    for k, v in enumerate(novos, 1):
        url = f"https://www.youtube.com/{'shorts/' if v['tipo'] == 'short' else 'watch?v='}{v['id']}"
        d = _ytdlp_json(url, plano=False) or {}
        det[v["id"]] = {"data": d.get("upload_date"), "curtidas": d.get("like_count"), "comentarios": d.get("comment_count"),
                        "titulo": d.get("title") or v["titulo"], "miniatura": f"https://i.ytimg.com/vi/{v['id']}/mqdefault.jpg"}
        if d.get("view_count") is not None:
            v["views"] = d["view_count"]
        print(f"  detalhes {k}/{len(novos)}", flush=True)
        time.sleep(0.3)
    util.grava_json(os.path.join(P, "videos.json"), det)
    hoje = datetime.date.today().isoformat()
    foto = {"quando": time.strftime("%Y-%m-%d %H:%M"), "canal": nome, "handle": "@" + handle, "inscritos": inscritos,
            "videos": {v["id"]: {"views": v["views"], "tipo": v["tipo"], "duracao": v["duracao"], "titulo": v["titulo"]} for v in lista}}
    util.grava_json(os.path.join(P, "fotos", hoje + ".json"), foto)
    total = sum(v["views"] or 0 for v in lista)
    print(f"desempenho {cid}: {len(lista)} vídeos ({sum(v['tipo'] == 'short' for v in lista)} Shorts), {total} views públicas, {inscritos} inscritos")
    return foto


def _fotos(P):
    d = os.path.join(P, "fotos")
    if not os.path.isdir(d):
        return []
    return [(f[:-5], util.le_json(os.path.join(d, f))) for f in sorted(os.listdir(d)) if f.endswith(".json")]


def resumo(cid="classico-433"):
    """Tudo que a tela Painel precisa, já calculado."""
    P = os.path.join(BASE, cid)
    fotos = _fotos(P)
    vidiq = util.le_json(os.path.join(P, "vidiq.json"))
    cfg = util.le_json(os.path.join(util.CANAIS, cid, "canal.json"), {}) or {}
    if not fotos:
        return {"canal": cid, "nome": cfg.get("nome"), "youtube": cfg.get("youtube"), "vazio": True, "vidiq": vidiq}
    dia, ult = fotos[-1]
    det = util.le_json(os.path.join(P, "videos.json"), {}) or {}
    hoje = datetime.date.fromisoformat(dia)

    def foto_ate(dias):  # a foto mais recente com pelo menos N dias de distância
        alvo = hoje - datetime.timedelta(days=dias)
        cands = [(d, f) for d, f in fotos[:-1] if datetime.date.fromisoformat(d) <= alvo]
        return cands[-1] if cands else None

    ref7 = foto_ate(7)
    base7 = ref7[1] if ref7 else None
    videos = []
    for vid, v in ult["videos"].items():
        dd = det.get(vid, {})
        antes = ((base7 or {}).get("videos") or {}).get(vid, {}).get("views") if base7 else None
        videos.append({"id": vid, "titulo": dd.get("titulo") or v["titulo"], "tipo": v["tipo"], "duracao": v["duracao"], "views": v["views"],
                       "views_7d": (v["views"] - antes) if (antes is not None and v["views"] is not None) else None,
                       "data": dd.get("data"), "curtidas": dd.get("curtidas"), "comentarios": dd.get("comentarios"),
                       "miniatura": dd.get("miniatura"), "url": f"https://www.youtube.com/{'shorts/' if v['tipo'] == 'short' else 'watch?v='}{vid}"})
    videos.sort(key=lambda x: (x["data"] or "", x["views"] or 0), reverse=True)
    tot = sum(v["views"] or 0 for v in videos)

    def media(tipo):
        l = [v["views"] or 0 for v in videos if v["tipo"] == tipo]
        return round(sum(l) / len(l)) if l else None
    serie = [{"dia": d, "views": sum((x.get("views") or 0) for x in f["videos"].values()), "inscritos": f.get("inscritos")} for d, f in fotos]
    por_mes = {}
    for v in videos:
        if v["data"]:
            m = v["data"][:6]
            por_mes.setdefault(m, {"mes": f"{m[4:]}/{m[:4]}", "videos": 0, "views": 0})
            por_mes[m]["videos"] += 1
            por_mes[m]["views"] += v["views"] or 0
    return {"canal": cid, "nome": ult.get("canal") or cfg.get("nome"), "handle": ult.get("handle"), "atualizado": ult.get("quando"),
            "inscritos": ult.get("inscritos"), "inscritos_7d": (ult.get("inscritos") or 0) - (base7.get("inscritos") or 0) if base7 and base7.get("inscritos") is not None else None,
            "views_total": tot, "views_7d": tot - sum((x.get("views") or 0) for x in base7["videos"].values()) if base7 else None,
            "base_7d": ref7[0] if ref7 else None, "n_videos": len(videos), "n_shorts": sum(v["tipo"] == "short" for v in videos),
            "media_short": media("short"), "media_longo": media("longo"), "videos": videos, "serie": serie,
            "por_mes": [por_mes[k] for k in sorted(por_mes)], "vidiq": vidiq,
            "velho": (time.time() - time.mktime(time.strptime(ult["quando"], "%Y-%m-%d %H:%M"))) > 6 * 3600}


def main(args):
    cmd = args[0] if args else "ver"
    cid = args[1] if len(args) > 1 else "classico-433"
    if cmd == "atualizar":
        return atualizar(cid)
    r = resumo(cid)
    if r.get("vazio"):
        print("sem dados ainda: rode `py cortes.py desempenho atualizar`")
        return
    print(f"{r['nome']} {r['handle']} · {r['inscritos']} inscritos · {r['views_total']} views públicas em {r['n_videos']} vídeos "
          f"({r['n_shorts']} Shorts; média Short {r['media_short']}, longo {r['media_longo']}) · atualizado {r['atualizado']}")
