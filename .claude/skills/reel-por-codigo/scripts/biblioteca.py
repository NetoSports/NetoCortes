#!/usr/bin/env python3
# biblioteca.py: indexa a sua biblioteca de cenas e escolhe a cena de cada frase do roteiro.
# uso:
#   python3 biblioteca.py indexar   [--pasta ~/reels/biblioteca]
#   python3 biblioteca.py escolher  roteiro.md --saida cenas.json [--pasta ...]
#   python3 biblioteca.py registrar cenas.json   (depois de postar: marca as cenas como usadas)
# Pastas: fotos/ (suas fotos), imagens/ (prints, logos, telas), reels/ (seus reels antigos em mp4 ou mov).
# Você descreve cada arquivo em notas.csv (arquivo, tags, views, observacao); o indexar cria o modelo.
# Os reels são cortados em cenas pela troca de plano (ffmpeg, filtro scene) e cada cena ganha uma miniatura.
import argparse, csv, json, math, re, subprocess, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from voz import frases_do_roteiro, falado

IMG = {".jpg", ".jpeg", ".png", ".webp"}
VID = {".mp4", ".mov", ".m4v"}
CORTE = 0.32            # sensibilidade da troca de plano (0 a 1; menor acha mais cortes)
CENA_MIN, CENA_MAX = 0.8, 4.0
PARADAS = set("a o e é de da do das dos em no na nos nas um uma uns umas que pra para por com sem se seu sua "
              "seus suas eu você voce ele ela isso esse essa este esta mais menos muito como quando onde qual "
              "já ja só so tem ter vai vou faz fazer ao à às os as mas ou nem me te lhe nós".split())

def palavras(txt):
    return {w for w in re.findall(r"[a-zà-ú0-9]+", txt.lower()) if len(w) > 2 and w not in PARADAS}

def sonda(arq):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=width,height:format=duration", "-of", "json", str(arq)], capture_output=True, text=True)
    d = json.loads(r.stdout or "{}")
    s = (d.get("streams") or [{}])[0]
    return s.get("width", 0), s.get("height", 0), float(d.get("format", {}).get("duration") or 0)

def cortes(video):
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "info", "-i", str(video), "-vf",
                        f"select='gt(scene,{CORTE})',showinfo", "-an", "-f", "null", "-"], capture_output=True, text=True)
    return [float(x) for x in re.findall(r"pts_time:([\d.]+)", r.stderr)]

def notas(pasta):
    arq = pasta / "notas.csv"
    if not arq.exists():
        return {}
    with open(arq, encoding="utf-8") as f:
        return {l["arquivo"].strip(): l for l in csv.DictReader(f) if l.get("arquivo")}

def indexar(pasta):
    pasta.mkdir(parents=True, exist_ok=True)
    for p in ("fotos", "imagens", "reels", "cenas"):
        (pasta / p).mkdir(exist_ok=True)
    nt, itens, novos = notas(pasta), [], []
    for tipo in ("fotos", "imagens", "reels"):
        for arq in sorted((pasta / tipo).iterdir()):
            ext = arq.suffix.lower()
            if ext not in IMG | VID:
                continue
            rel = f"{tipo}/{arq.name}"
            n = nt.get(rel, {})
            if not n: novos.append(rel)
            tags = {t.strip().lower() for t in (n.get("tags") or "").split(",") if t.strip()} | palavras(arq.stem)
            views = int(re.sub(r"\D", "", n.get("views") or "") or 0)
            w, h, dur = sonda(arq)
            base = {"origem": rel, "tags": sorted(tags), "views": views, "obs": n.get("observacao", ""), "w": w, "h": h}
            if ext in IMG:
                itens.append({"id": rel, "tipo": "foto" if tipo == "fotos" else "imagem", "arquivo": rel, **base})
                continue
            marcos = [0.0] + [c for c in cortes(arq) if 0.3 < c < dur - 0.3] + [dur]
            k = 0
            for a, b in zip(marcos, marcos[1:]):
                while b - a >= CENA_MIN:
                    fim = min(b, a + CENA_MAX)
                    if b - fim < CENA_MIN: fim = b if b - a <= CENA_MAX + CENA_MIN else fim
                    k += 1
                    mini = pasta / "cenas" / f"{arq.stem}_{k:02d}.jpg"
                    if not mini.exists():
                        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{(a + fim) / 2:.2f}", "-i", str(arq),
                                        "-frames:v", "1", "-vf", "scale=360:-2", str(mini)])
                    itens.append({"id": f"{rel}#{k:02d}", "tipo": "cena", "arquivo": rel, "inicio": round(a, 2),
                                  "fim": round(fim, 2), "miniatura": f"cenas/{mini.name}", **base})
                    a = fim
    json.dump({"atualizado": time.strftime("%Y-%m-%d %H:%M"), "itens": itens},
              open(pasta / "indice.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if novos:
        existe = (pasta / "notas.csv").exists()
        with open(pasta / "notas.csv", "a", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            if not existe: w.writerow(["arquivo", "tags", "views", "observacao"])
            for rel in novos: w.writerow([rel, "", "", ""])
    cont = {t: sum(i["tipo"] == t for i in itens) for t in ("foto", "imagem", "cena")}
    print(f"índice: {cont['foto']} fotos, {cont['imagem']} imagens, {cont['cena']} cenas de reels -> {pasta / 'indice.json'}")
    if novos:
        print(f"{len(novos)} arquivos novos entraram em notas.csv sem tags: preencha tags e views e rode de novo")

def escolher(pasta, roteiro, saida):
    idx = json.load(open(pasta / "indice.json", encoding="utf-8"))["itens"]
    hist_arq = pasta / "historico.json"
    hist = json.load(open(hist_arq, encoding="utf-8")) if hist_arq.exists() else []
    recentes = [i for h in hist[-10:] for i in h["ids"]]
    usados, out = set(), []
    for f in frases_do_roteiro(roteiro):
        quer = set(f["tags"]) | palavras(falado(f["texto"]))
        pede = {"foto": {"foto"}, "imagem": {"imagem"}, "reel": {"cena"}, "tipografia": set()}.get(f["cena"])
        melhor, nota_m, motivo_m = None, 0.0, ""
        for it in idx:
            if pede is not None and it["tipo"] not in pede:
                continue
            casou = quer & set(it["tags"])
            nota = 3 * len(casou) + math.log10(it["views"] + 10) - 1
            if "gancho" in f["tags"] and it["tipo"] == "cena": nota += 1.5   # gancho pede movimento real
            if it["id"] in usados: nota -= 6
            if it["arquivo"] in {u.split("#")[0] for u in usados}: nota -= 1.5   # varia a fonte dentro do reel
            nota -= 1.5 * recentes.count(it["id"])                                  # e entre um reel e outro
            if nota > nota_m and casou:
                melhor, nota_m, motivo_m = it, nota, f"tags {sorted(casou)}, {it['views']} views"
        if melhor is None or nota_m < 2:
            out.append({"n": f["n"], "texto": f["texto"], "tipo": "tipografia", "motivo": "nada na biblioteca combina: cena só de texto"})
            continue
        usados.add(melhor["id"])
        out.append({"n": f["n"], "texto": f["texto"], "tipo": melhor["tipo"], "id": melhor["id"],
                    "arquivo": str(pasta / melhor["arquivo"]), "inicio": melhor.get("inicio"), "fim": melhor.get("fim"),
                    "miniatura": str(pasta / melhor["miniatura"]) if melhor.get("miniatura") else None,
                    "nota": round(nota_m, 1), "motivo": motivo_m})
    json.dump(out, open(saida, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for c in out:
        print(f"  {c['n']:>2}. {c['tipo']:<10} {c.get('id', ''):<34} {c['motivo']}")

def registrar(pasta, cenas):
    hist_arq = pasta / "historico.json"
    hist = json.load(open(hist_arq, encoding="utf-8")) if hist_arq.exists() else []
    ids = [c["id"] for c in json.load(open(cenas, encoding="utf-8")) if c.get("id")]
    hist.append({"data": time.strftime("%Y-%m-%d"), "cenas": str(cenas), "ids": ids})
    json.dump(hist, open(hist_arq, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{len(ids)} cenas registradas: elas perdem prioridade nos próximos 10 reels")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("acao", choices=["indexar", "escolher", "registrar"])
    ap.add_argument("arquivo", nargs="?")
    ap.add_argument("--pasta", default=str(Path.home() / "reels" / "biblioteca"))
    ap.add_argument("--saida", default="cenas.json")
    a = ap.parse_args()
    pasta = Path(a.pasta).expanduser()
    if a.acao == "indexar": indexar(pasta)
    elif a.acao == "escolher": escolher(pasta, a.arquivo, a.saida)
    else: registrar(pasta, a.arquivo)

if __name__ == "__main__":
    main()