"""Gera timeline.json (legendas palavra a palavra + âncoras das cenas) e saida/<nome>.srt a partir da narração.
Rodar de novo se a voz mudar."""
import json
import os
import re

AQUI = os.path.dirname(os.path.abspath(__file__))
N = os.path.join(AQUI, "narracao")
NOME = "o-chapeu-do-nico-paz-na-juventus-neto-sports"
tempos = json.load(open(os.path.join(N, "tempos.json"), encoding="utf-8"))
pal = json.load(open(os.path.join(N, "palavras.json"), encoding="utf-8"))

# a voz lê com grafia fonética/por extenso; a legenda volta à grafia real (a pontuação final da palavra fica)
TROCAS = [
    ("Cómo", "Como"), ("três", "3"), ("Juventus zero", "Juventus 0"), ("Páz", "Paz"), ("Muáni", "Muani"),
    ("Váie", "Valle"), ("cinco minutos", "5 minutos"), ("Vicário", "Vicario"), ("Um a zero", "1 a 0"),
    ("Duvíkas", "Douvikas"), ("oitenta", "80"), ("Três a zero", "3 a 0"), ("vinte e nove", "29"),
    ("gê quatro", "G4"), ("oito pontos", "8 pontos"), ("Vinte e dois", "22"), ("quatro três três", "433"),
]
PONT_TROCA = {"...": "", "ontem...": ",", "domingo...": ","}
LIMA = {"devia", "paz", "expulso", "pau", "passado", "chapéu", "cabeça", "chão", "canhota", "g4", "champions", "recomprar", "433", "neto", "sports"}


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
            # "três" só no placar (fala 02); "Três a zero" é regra própria
            if i + n <= len(ws) and all(norm(ws[i + j][2]) == norm(ks[j]) for j in range(n)) \
                    and not (ks == ["três"] and ws[i][3] != "02"):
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
                w[2] = w[2][:-3] + ("," if w[3] == "01" else "")
            if w[2] == "descer,":
                w[2] = "descer"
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
    "h_volta": quando("volta", "01"), "h_depois": quando("Depois", "01"), "h_devia": quando("devia", "01"),
    "p_juve": quando("Juventus", "02"), "p_nico": quando("Nico", "02"), "p_primeiro": quando("primeiro", "02"),
    "p_ultimo": quando("último", "02"),
    "v_juve": quando("Juve", "03"), "v_kolo": quando("Kolo", "03"), "v_expulso": quando("expulso", "03"),
    "v_5": quando("5", "03"), "v_tapa": quando("tapa", "03"), "v_valle": quando("Valle", "03"),
    "f_acresc": quando("Acréscimo", "04"), "f_falta": quando("Falta", "04"), "f_angulo": quando("ângulo", "04"),
    "f_area": quando("área", "04"), "f_cruz": quando("cruzamento", "04"), "f_bate": quando("bate", "04"),
    "f_pau": quando("pau", "04"),
    "l_vicario": quando("Vicario", "05"), "l_mas": quando("mas", "05"), "l_passado": quando("passado", "05"),
    "l_1": quando("1", "05"),
    "d_douv": quando("Douvikas", "06"), "d_rebote": quando("rebote", "06"), "d_segundo": quando("segundo", "06", depois=F["06"]["inicio"] + 1.5),
    "c_ai": quando("Aí", "07"), "c_80": quando("80", "07"), "c_nico": quando("Nico", "07"), "c_domina": quando("domina", "07"),
    "c_marcador": quando("marcador", "07"), "c_levanta": quando("levanta", "07"), "c_cima": quando("cima", "07"),
    "c_cabeca": quando("cabeça", "07"),
    "a_bola": quando("bola", "08"), "a_chao": quando("chão", "08"), "a_corre": quando("corre", "08"),
    "a_espera": quando("espera", "08"), "a_ajeita": quando("ajeita", "08"), "a_cabeca": quando("cabeça", "08"),
    "a_douv": quando("Douvikas", "08"),
    "g_douv": quando("Douvikas", "09"), "g_quicar": quando("quicar", "09"), "g_canhota": quando("canhota", "09"),
    "g_canto": quando("canto", "09"), "g_3": quando("3", "09"),
    "t_como": quando("Como", "10"), "t_29": quando("29", "10"), "t_g4": quando("Champions", "10"),
    "t_juve": quando("Juventus", "10"), "t_8": quando("8", "10"),
    "x_22": quando("22", "11"), "x_real": quando("Real", "11"), "x_vendeu": quando("vendeu", "11"),
    "x_recomprar": quando("recomprar", "11"), "x_usa": quando("Usa", "11"), "x_comenta": quando("Comenta", "11"),
    "x_433": quando("Sports", "11"),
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
