"""Gera timeline.json (legendas palavra a palavra + âncoras das cenas) e saida/<nome>.srt a partir da narração.
Rodar de novo se a voz mudar."""
import json
import os
import re

AQUI = os.path.dirname(os.path.abspath(__file__))
N = os.path.join(AQUI, "narracao")
NOME = "yuri-alberto-quer-sair-do-corinthians-de-graca"
tempos = json.load(open(os.path.join(N, "tempos.json"), encoding="utf-8"))
pal = json.load(open(os.path.join(N, "palavras.json"), encoding="utf-8"))

# a voz lê com grafia fonética/por extenso; a legenda volta à grafia real (a pontuação final da palavra fica)
TROCAS = [
    ("dois mil e trinta", "2030"), ("dois mil e vinte e seis", "2026"), ("quatro meses", "4 meses"), ("dois meses", "2 meses"),
    ("cento e quinze milhões", "115 milhões"), ("onze", "11"), ("quinze", "15"), ("oitenta e sete", "87"), ("quatro três três", "433"),
]
LIMA = {"nada", "rescisão", "2030", "atrasos", "graça", "115", "liminar", "acordo", "87", "sai", "comenta"}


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
    "h_corinthians": quando("Corinthians.", "01"), "h_nada": quando("nada.", "01"),
    "p_justica": quando("Justiça", "02"), "p_rescisao": quando("rescisão", "02"), "p_contrato": quando("contrato,", "02"), "p_2030": quando("2030.", "02"),
    "m_salario": quando("salário", "03"), "m_imagem": quando("imagem,", "03"), "m_ferias": quando("férias", "03"), "m_premiacoes": quando("premiações.", "03"),
    "c_dois": quando("2", "04"), "c_graca": quando("graça.", "04"), "c_115": quando("115", "04"), "c_metade": quando("metade", "04"),
    "e_juiza": quando("juíza", "05"), "e_liminar": quando("liminar.", "05"), "e_audiencia": quando("audiência", "05"), "e_11": quando("11", "05"),
    "s_stabile": quando("Stabile", "06"), "s_acordo": quando("acordo.", "06"), "s_artilheiro": quando("artilheiro", "06"), "s_87": quando("87", "06"),
    "z_comenta": quando("Comenta.", "07"), "z_433": quando("433.", "07"),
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
