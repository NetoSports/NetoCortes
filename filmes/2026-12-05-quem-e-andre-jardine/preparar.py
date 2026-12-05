"""Gera timeline.json (legendas palavra a palavra + âncoras das cenas) e saida/<nome>.srt a partir da narração.
Rodar de novo se a voz mudar."""
import json
import os
import re

AQUI = os.path.dirname(os.path.abspath(__file__))
N = os.path.join(AQUI, "narracao")
NOME = "quem-e-andre-jardine"
tempos = json.load(open(os.path.join(N, "tempos.json"), encoding="utf-8"))
pal = json.load(open(os.path.join(N, "palavras.json"), encoding="utf-8"))

# a voz lê com grafia fonética/por extenso; a legenda volta à grafia real (a pontuação final da palavra fica)
TROCAS = [
    ("Jardíni", "Jardine"), ("Federal do Rio Grande do Sul", "UFRGS"), ("sub-dez", "sub-10"), ("sub-dezessete", "sub-17"), ("sub-vinte e três", "sub-23"), ("sub-vinte", "sub-20"),
    ("Tulôn", "Toulon"), ("Aguírre", "Aguirre"), ("Ruárez", "Juárez"), ("Liga ême xis", "Liga MX"), ("Monterrêi", "Monterrey"), ("Campeônes Cáp", "Campeones Cup"),
    ("Concachâmpions", "Concachampions"), ("Xabáb Al Ahli", "Shabab Al-Ahli"), ("quatro três três", "433"), ("mil novecentos e setenta e nove", "1979"),
    ("dois mil e três", "2003"), ("dois mil e treze", "2013"), ("dois mil e quinze", "2015"), ("dois mil e dezoito", "2018"), ("dois mil e dezenove", "2019"),
    ("dois mil e vinte e seis", "2026"), ("dois mil e vinte e cinco", "2025"), ("dois mil e vinte e quatro", "2024"), ("dois mil e vinte e três", "2023"),
    ("dois mil e vinte e dois", "2022"), ("dois mil e vinte e um", "2021"), ("dois mil e vinte", "2020"),
    ("três a zero", "3 a 0"), ("dois a um", "2 a 1"), ("três a dois", "3 a 2"), ("dez jogos", "10 jogos"), ("três vitórias", "3 vitórias"), ("dois empates", "2 empates"),
    ("cinco derrotas", "5 derrotas"), ("dezesseis gols", "16 gols"), ("cinco jogos", "5 jogos"), ("só um sofrido", "só 1 sofrido"), ("vinte e seis jogos", "26 jogos"),
    ("vinte vitórias", "20 vitórias"), ("três derrotas", "3 derrotas"), ("dezenove jogos", "19 jogos"), ("seis títulos", "6 títulos"), ("dez vitórias", "10 vitórias"),
    ("cinco meses", "5 meses"), ("sete de agosto", "7 de agosto"), ("Dezessete minutos", "17 minutos"),
]
LIMA = {"jardine?", "ouro", "olímpico.", "tri", "vitorioso", "flamengo?", "engenharia,", "nunca", "sub-10", "libertadores", "efetivado", "10", "cbf", "toulon", "argentina.",
        "malcom.", "título.", "26", "méxico.", "juárez.", "19", "campeão.", "bicampeão.", "torneios", "6", "botafogo.", "não.", "acertada", "desgaste", "emirados,",
        "enxadrista", "detalhes", "fraco", "bap", "livre,", "certo", "comenta", "433"}


def norm(s):
    return re.sub(r"[^\wÀ-ÿ]+", "", s.lower())


def pont(s):
    m = re.search(r"[.,:;?!…]+$", s)
    return m.group(0) if m else ""


def trocar(ws):
    regras = sorted([(a.split(), b) for a, b in TROCAS], key=lambda r: -len(r[0]))
    out, i = [], 0
    while i < len(ws):
        for ks, v in regras:
            n = len(ks)
            if i + n <= len(ws) and all(norm(ws[i + j][2]) == norm(ks[j]) for j in range(n)):
                partes = v.split()
                p = pont(ws[i + n - 1][2])
                partes[-1] += "," if p == "..." else p
                a, b = ws[i][0], ws[i + n - 1][1]
                passo = (b - a) / len(partes)
                for k, x in enumerate(partes):
                    out.append([round(a + k * passo, 3), round(a + (k + 1) * passo, 3), x, ws[i][3]])
                i += n
                break
        else:
            w = list(ws[i])
            if w[2].endswith("..."):
                w[2] = w[2][:-3] + ","
            out.append(w)
            i += 1
    return out


ws = trocar(pal)


def cor(w):
    return "lima" if norm(w) in LIMA else None


blocos, gr = [], []
for w in ws:
    larg = sum(len(x[2]) + 1 for x in gr) + len(w[2])
    if gr and (len(gr) >= 5 or larg > 30 or w[3] != gr[-1][3] or w[0] - gr[-1][1] > 0.35):
        blocos.append(gr)
        gr = []
    gr.append(w)
    if w[2][-1] in ".?!:":
        blocos.append(gr)
        gr = []
if gr:
    blocos.append(gr)
legendas = []
for k, b in enumerate(blocos):
    fim = blocos[k + 1][0][0] if k + 1 < len(blocos) else b[-1][1] + 0.4
    legendas.append({"t0": b[0][0], "t1": round(min(fim, b[-1][1] + 0.5), 3),
                     "palavras": [{"t0": w[0], "t1": w[1], "txt": w[2], "cor": cor(w[2])} for w in b]})


def quando(texto, linha=None, depois=0.0):
    for w in ws:
        if (linha is None or w[3] == linha) and w[0] >= depois and norm(w[2]) == norm(texto):
            return w[0]
    raise SystemExit(f"âncora não encontrada: {texto} ({linha})")


F = {f["id"]: f for f in tempos["falas"]}
A = {"dur": round(tempos["duracao"] + 1.2, 3), "linhas": {k: [v["inicio"], v["fim"]] for k, v in F.items()}}
json.dump({"ancoras": A, "legendas": legendas}, open(os.path.join(AQUI, "timeline.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)


def ts(x):
    h, r = divmod(x, 3600)
    m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s - int(s)) * 1000)):03d}"


os.makedirs(os.path.join(AQUI, "saida"), exist_ok=True)
with open(os.path.join(AQUI, "saida", NOME + ".srt"), "w", encoding="utf-8") as f:
    for i, b in enumerate(legendas, 1):
        f.write(f"{i}\n{ts(b['t0'])} --> {ts(b['t1'])}\n{' '.join(p['txt'] for p in b['palavras'])}\n\n")
print(f"timeline.json: {len(legendas)} blocos de legenda, {len(A)} âncoras, {A['dur']} s")
print(" ".join(w[2] for w in ws))
