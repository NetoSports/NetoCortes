"""Gera timeline.json (legendas palavra a palavra + âncoras das cenas) a partir da narração. Rodar de novo se a voz mudar."""
import json
import os
import re

AQUI = os.path.dirname(os.path.abspath(__file__))
N = os.path.join(AQUI, "narracao")
tempos = json.load(open(os.path.join(N, "tempos.json"), encoding="utf-8"))
pal = json.load(open(os.path.join(N, "palavras.json"), encoding="utf-8"))

# a voz lê com grafia fonética/por extenso; a legenda volta à grafia real
TROCAS = [
    ("um a zero,", "1 a 0,"), ("Périchitch.", "Perišić."), ("Bélingam,", "Bellingham,"), ("Tchuaméni.", "Tchouaméni."),
    ("sessenta.", "60."), ("Kóvar", "Kovar"), ("Guler.", "Güler."), ("Embapê.", "Mbappé."), ("Embapê", "Mbappé"),
    ("vinte e três", "23"), ("vinte e quatro,", "24,"), ("septuagésimo quinto", "75º"), ("Bélingam.", "Bellingham."), ("Cinco a um.", "5 a 1."),
    ("quatro três três.", "433."), ("intervalo...", "intervalo"), ("goleiro...", "goleiro"),
]
AMARELO = {"bellingham", "isso", "trivela", "direito", "23", "60", "trave", "bellingham", "levantar", "toque"}
CIANO = {"psv", "perišić", "kovar"}
VERMELHO = {"banco", "atropelo", "5", "1", "0"}


def norm(s):
    return re.sub(r"[^\wÀ-ÿšćº%]+", "", s.lower())


def trocar(ws):
    regras = sorted([(a.split(), b) for a, b in TROCAS], key=lambda r: -len(r[0]))
    out, i = [], 0
    while i < len(ws):
        for ks, v in regras:
            n = len(ks)
            pont = ks[-1][-1] if ks[-1][-1] in ".,:" else None
            if i + n <= len(ws) and all(norm(ws[i + j][2]) == norm(ks[j]) for j in range(n)) \
                    and (pont is None or ws[i + n - 1][2].endswith(pont)):
                partes = v.split()
                a, b = ws[i][0], ws[i + n - 1][1]
                passo = (b - a) / len(partes)
                for k, p in enumerate(partes):
                    out.append([round(a + k * passo, 3), round(a + (k + 1) * passo, 3), p, ws[i][3]])
                i += n
                break
        else:
            out.append(list(ws[i]))
            i += 1
    return out


ws = trocar(pal)
# aspas na citação (fala 09, depois de "jogo:")
q = [w for w in ws if w[3] == "09"]
k0 = next(i for i, w in enumerate(q) if norm(w[2]) == "jogo") + 1
q[k0][2] = "“" + q[k0][2].capitalize()
q[-1][2] = q[-1][2] + "”"


def cor(w):
    n = norm(w)
    if n in CIANO:
        return "ciano"
    if n in AMARELO or n.startswith("bellingham"):
        return "amarelo"
    if n in {"atropelo", "banco"}:
        return "vermelho"
    return None


blocos, gr = [], []
for w in ws:
    larg = sum(len(x[2]) + 1 for x in gr) + len(w[2])
    if gr and (len(gr) >= 3 or larg > 18 or w[3] != gr[-1][3] or w[0] - gr[-1][1] > 0.35):
        blocos.append(gr)
        gr = []
    gr.append(w)
    if w[2][-1] in ".?!:”":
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


def fim_de(texto, linha):
    for w in ws:
        if w[3] == linha and norm(w[2]) == norm(texto):
            return w[1]
    raise SystemExit(f"âncora não encontrada: {texto} ({linha})")


F = {f["id"]: f for f in tempos["falas"]}
A = {
    "dur": round(tempos["duracao"] + 0.9, 3),
    "linhas": {k: [v["inicio"], v["fim"]] for k, v in F.items()},
    "h_isso": quando("isso", "01"),
    "m_terca": quando("Dia", "02"), "m_psv": quando("PSV", "02"), "m_pen": quando("pênalti", "02"),
    "s_mexe": quando("mexe", "03"), "s_bell": quando("Bellingham,", "03"), "s_tch": quando("Tchouaméni.", "03"),
    "e_valv": quando("Valverde", "04"), "e_emp": quando("empata.", "04"),
    "l_60": quando("60.", "05"), "l_guler": quando("Güler.", "05"), "l_def2": quando("Defende", "05", depois=quando("Güler.", "05")),
    "l_mbappe": quando("Mbappé.", "05"), "l_fim": F["05"]["fim"],
    "f1_sobra": quando("sobra", "06"), "f1_area": quando("área.", "06"), "f2_repara": quando("Repara:", "06"),
    "f2_primeira": quando("primeira.", "06"), "f2_toque": quando("toque", "06"), "f2_levantar": quando("levantar", "06"),
    "f2_fim": F["06"]["fim"],
    "f3_trivela": quando("trivela,", "07"), "f3_direito": quando("direito,", "07"), "f3_23": quando("23", "07"),
    "f3_fim": F["07"]["fim"],
    "g_cruza": quando("cruza", "08"), "g_trave": quando("trave.", "08"),
    "c_nao": quando("“Não", "09"),
    "d_atrop": quando("atropelo.", "10"), "d_mbappe": quando("Mbappé", "10"), "d_75": quando("75º", "10"),
    "d_vini": quando("Vini", "10"), "d_bell": quando("Bellingham.", "10"), "d_5": quando("5", "10"),
    "x_foi": quando("Foi", "11"), "x_comenta": quando("Comenta.", "11"), "x_433": quando("Sports.", "11"),
}
json.dump({"ancoras": A, "legendas": legendas}, open(os.path.join(AQUI, "timeline.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
# .srt (uma linha por bloco)
def ts(x):
    h, r = divmod(x, 3600); m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s - int(s)) * 1000)):03d}"
os.makedirs(os.path.join(AQUI, "saida"), exist_ok=True)
with open(os.path.join(AQUI, "saida", "a-trivela-do-bellingham-neto-sports.srt"), "w", encoding="utf-8") as f:
    for i, b in enumerate(legendas, 1):
        f.write(f"{i}\n{ts(b['t0'])} --> {ts(b['t1'])}\n{' '.join(p['txt'] for p in b['palavras'])}\n\n")
print(f"timeline.json: {len(legendas)} blocos de legenda, {len(A)} âncoras, {A['dur']} s")
print(" ".join(w[2] for w in ws))
