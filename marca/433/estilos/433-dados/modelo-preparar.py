"""Gera timeline.json (legendas palavra a palavra + âncoras das cenas) e saida/<nome>.srt a partir da narração.
Rodar de novo se a voz mudar."""
import json
import os
import re

AQUI = os.path.dirname(os.path.abspath(__file__))
N = os.path.join(AQUI, "narracao")
NOME = "vasco-libertadores-a-conta-da-ultima-vaga"
tempos = json.load(open(os.path.join(N, "tempos.json"), encoding="utf-8"))
pal = json.load(open(os.path.join(N, "palavras.json"), encoding="utf-8"))

# a voz lê com grafia fonética/por extenso; a legenda volta à grafia real (a pontuação final da palavra fica)
TROCAS = [
    ("quatro e meio por cento", "4,5%"), ("cinquenta e três", "53"), ("cinquenta e dois", "52"), ("cinquenta", "50"),
    ("U F M G", "UFMG"), ("setenta e dois por cento", "72%"), ("dezessete", "17"), ("seis e meio", "6,5"),
    ("quatro e meio", "4,5"), ("catorze", "14"), ("mais quatro", "+4"), ("menos três", "-3"),
    ("vinte e uma e trinta", "21h30"), ("quatro três três", "433"),
]
LIMA = {"vasco", "4,5%", "4,5", "uma", "vencer", "saldo", "-3", "atalho", "chega", "comenta"}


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
    if gr and (len(gr) >= 3 or larg > 18 or w[3] != gr[-1][3] or w[0] - gr[-1][1] > 0.35):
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
A = {
    "dur": round(tempos["duracao"] + 0.9, 3),
    "linhas": {k: [v["inicio"], v["fim"]] for k, v in F.items()},
    "h_vaga": quando("vaga", "01"), "h_vasco": quando("Vasco", "01"), "h_45": quando("4,5%", "01"),
    "g_palmeiras": quando("Palmeiras", "02"), "g_setima": quando("sétima", "02"), "g_seis": quando("Seis", "02"), "g_dentro": quando("dentro", "02"),
    "t_sobrou": quando("Sobrou", "03"), "t_santos": quando("Santos", "03"), "t_atl": quando("Atlético", "03"), "t_brag": quando("Bragantino", "03"), "t_vasco": quando("Vasco", "03"),
    "c_ufmg": quando("UFMG", "04"), "c_santos": quando("Santos", "04"), "c_atl": quando("Atlético", "04"), "c_brag": quando("Bragantino", "04"), "c_vasco": quando("Vasco", "04"),
    "p_vencer": quando("vencer", "05"), "p_depois": quando("Depois", "05"), "p_santos": quando("Santos", "05"), "p_atl": quando("Atlético", "05"), "p_brag": quando("Bragantino", "05"),
    "d_todos": quando("Todos", "06"), "d_14": quando("14", "06"), "d_brag": quando("Bragantino", "06"), "d_saldo": quando("saldo", "06"), "d_mais": quando("+4", "06"), "d_menos": quando("-3", "06"),
    "a_atalho": quando("atalho", "07"), "a_gremio": quando("Grêmio", "07"), "a_oitava": quando("oitava", "07"), "a_dois": quando("dois", "07"),
    "z_quarta": quando("Quarta", "08"), "z_chega": quando("chega", "08"), "z_comenta": quando("Comenta", "08"), "z_433": quando("433", "08"),
}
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
