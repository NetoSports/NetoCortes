"""Acha os melhores momentos da live juntando sinais, segundo a segundo:

    volume    o som sobe acima do normal daquele trecho (grito, comemoração, risada)
    chat      o chat acelera (mais de 2 a 3x a média dos últimos minutos); só se o projeto tiver chat
    palavras  frases que costumam marcar momento forte ("não acredito", "olha isso", "gol", risada...)
    ritmo     a fala acelera (discussão, narração empolgada)

O chat reage alguns segundos depois do lance; por isso o sinal do chat é puxado ~8 s pra trás.
Cada momento vira uma janela que começa no início de uma frase e termina no fim de outra.
"""
import os
import re

from . import util

PALAVRAS = {
    # reação / espanto
    "não acredito": 3, "nao acredito": 3, "olha isso": 2.5, "olha só": 1.5, "meu deus": 2.5, "que isso": 2,
    "caramba": 2, "caraca": 2, "nossa": 1.2, "absurdo": 2, "inacreditável": 2.5, "mentira": 1.5, "sério": 1,
    "socorro": 2, "uau": 1.5, "rapaz": 1, "mano do céu": 2.5, "ai meu deus": 3, "pelo amor de deus": 2,
    "não é possível": 3, "nao e possivel": 3, "como assim": 2, "tá de brincadeira": 2.5, "ta de brincadeira": 2.5,
    # futebol / jogo
    "gol": 2.5, "golaço": 3, "golaco": 3, "pênalti": 2, "penalti": 2, "expulso": 2, "vermelho": 1,
    "defendeu": 1.5, "na trave": 2, "virada": 2, "campeão": 2.5, "campeao": 2.5, "rebaixado": 2.5, "vai pra cima": 1.5,
    "ganhamos": 2, "ganhei": 2, "perdemos": 1.5, "perdi": 1.5, "acabou": 1.5, "clutch": 2,
    # conteúdo que segura
    "ninguém sabe": 2, "ninguem sabe": 2, "segredo": 1.5, "a verdade": 1.5, "vou contar": 2, "polêmica": 2,
    "primeira vez": 1.5, "recorde": 2, "nunca vi": 2.5, "erro": 1, "cuidado": 1, "vergonha": 1.5, "briga": 2,
    "kkk": 2.5, "haha": 2, "risos": 2, "[risos]": 2,
    # palavrão costuma marcar pico (o corte pode bipar depois)
    "caralho": 2, "porra": 1.5, "puta que pariu": 2.5, "pqp": 2,
}
CHAT_RISO = re.compile(r"(k{3,}|(ha){2,}|(rs){2,}|lul|kekw|omegalul|:joy:|😂|🤣)", re.I)
CHAT_ESPANTO = re.compile(r"(\?{2,}|!{2,}|wtf|mds|meu deus|caraca|absurdo|😱|🔥|pog)", re.I)


def _z(x):
    import numpy as np
    s = x.std()
    return (x - x.mean()) / s if s > 1e-9 else x * 0


def _mediana_movel(x, meia):
    import numpy as np
    n = len(x)
    out = np.empty(n)
    passo = 5  # calcula a cada 5 s e interpola: rápido em live de 4 horas
    idx = list(range(0, n, passo))
    vals = [np.median(x[max(0, i - meia):i + meia]) for i in idx]
    out[:] = np.interp(np.arange(n), idx, vals)
    return out


def sinais(P, proj):
    import numpy as np
    src = util.fonte_video(P, proj)
    dur = util.duracao(src)
    N = int(dur) + 1
    # volume
    db, t = [], 0.0
    while t < dur:
        fim = min(dur, t + 900)
        x = util.le_audio(src, sr=8000, ss=t, to=fim)
        n = len(x) // 8000
        if n:
            r = np.sqrt((x[:n * 8000].reshape(n, 8000) ** 2).mean(1)) + 1e-9
            db += list(20 * np.log10(r))
        t = fim
        print(f"PROGRESSO {min(60, 60 * fim / dur):.0f}  lendo o som até {util.hms(fim)}", flush=True)
    vol = np.full(N, -60.0)
    vol[:len(db)] = db[:N]
    vol = np.convolve(vol, np.ones(3) / 3, mode="same")
    s_vol = vol - _mediana_movel(vol, 90)
    s_vol = np.clip(s_vol, -6, 18)

    # palavras e ritmo (da transcrição)
    s_pal = np.zeros(N)
    s_rit = np.zeros(N)
    tr = util.le_json(os.path.join(P, "transcricao.json"))
    falas = tr["falas"] if tr else []
    if tr:
        for a, b, _ in tr["palavras"]:
            i = int(a)
            if i < N:
                s_rit[i] += 1
        for a, b, txt in falas:
            low = " " + txt.lower() + " "
            peso = sum(v for k, v in PALAVRAS.items() if re.search(rf"(?<!\w){re.escape(k)}", low))
            peso += 0.6 * txt.count("!") + 0.4 * txt.count("?")
            if peso:
                for i in range(int(a), min(N, int(b) + 1)):
                    s_pal[i] += peso
        s_rit = np.convolve(s_rit, np.ones(5) / 5, mode="same")
        s_rit = s_rit - _mediana_movel(s_rit, 120)

    # chat
    s_chat = np.zeros(N)
    chat = util.le_json(os.path.join(P, "chat.json")) or []
    if chat:
        c = np.zeros(N)
        extra = np.zeros(N)
        for t_, _, txt in chat:
            i = int(t_) - 8  # o chat reage depois do lance
            if 0 <= i < N:
                c[i] += 1
                if CHAT_RISO.search(txt) or CHAT_ESPANTO.search(txt):
                    extra[i] += 1
        c10 = np.convolve(c + extra, np.ones(10), mode="same")
        media = np.convolve(c10, np.ones(300) / 300, mode="same") + 1
        s_chat = np.clip(c10 / media, 0, 8)
    print("PROGRESSO 75  juntando os sinais", flush=True)
    return dict(N=N, dur=dur, vol=s_vol, pal=s_pal, rit=s_rit, chat=s_chat, falas=falas, tem_chat=bool(chat),
                tem_texto=bool(tr))


def nota_total(S):
    import numpy as np
    nota = 1.0 * _z(S["vol"]) + 0.45 * _z(np.convolve(S["pal"], np.ones(4) / 4, mode="same")) + 0.25 * _z(S["rit"])
    if S["tem_chat"]:
        nota += 0.9 * _z(S["chat"])
    return np.convolve(nota, np.ones(5) / 5, mode="same")


def janela(pico, falas, dur, antes=18, depois=14, minimo=15, maximo=60):
    """Começa no início de uma frase antes do pico e termina no fim de uma frase depois dele."""
    de, ate = max(0.0, pico - antes), min(dur, pico + depois)
    if falas:
        ini = [f[0] for f in falas if pico - antes - 8 <= f[0] <= pico - 3]
        if ini:
            de = min(ini, key=lambda x: abs(x - (pico - antes)))
        fins = [f[1] for f in falas if pico + 4 <= f[1] <= pico + depois + 10]
        if fins:
            ate = min(fins, key=lambda x: abs(x - (pico + depois)))
    if ate - de < minimo:
        ate = min(dur, de + minimo)
    if ate - de > maximo:
        ate = de + maximo
    return round(de, 2), round(ate, 2)


def frase_forte(falas, de, ate, pico):
    """A frase do trecho que mais tem cara de gancho (perto do pico, com reação)."""
    melhor, nota = None, -1e9
    for a, b, txt in falas:
        if b < de or a > ate or len(txt) < 6:
            continue
        low = txt.lower()
        n = sum(v for k, v in PALAVRAS.items() if k in low) + txt.count("!") + 0.5 * txt.count("?")
        n -= abs((a + b) / 2 - pico) / 10
        if n > nota:
            melhor, nota = (a, b, txt), n
    return melhor


def achar(nome, quantos=12, duracao_alvo=40):
    import numpy as np
    P, proj = util.projeto(nome)
    S = sinais(P, proj)
    nota = nota_total(S)
    N, dur, falas = S["N"], S["dur"], S["falas"]
    sep = max(45, int(duracao_alvo * 1.2))
    escolhidos = []
    for i in np.argsort(-nota):
        if len(escolhidos) >= quantos:
            break
        if i < 5 or i > N - 5:
            continue
        if all(abs(i - j) >= sep for j in escolhidos):
            escolhidos.append(int(i))
    momentos = []
    for k, i in enumerate(sorted(escolhidos, key=lambda j: -nota[j])):
        de, ate = janela(i, falas, dur, antes=duracao_alvo * 0.55, depois=duracao_alvo * 0.4)
        motivos = []
        if S["vol"][i] > 4:
            motivos.append(f"som +{S['vol'][i]:.0f} dB")
        if S["tem_chat"] and S["chat"][i] > 2:
            motivos.append(f"chat {S['chat'][i]:.1f}x")
        if S["pal"][max(0, i - 3):i + 4].max() > 1.5:
            motivos.append("frase de reação")
        if S["rit"][i] > 1.5:
            motivos.append("fala acelerada")
        texto = " ".join(f[2] for f in falas if f[1] >= de and f[0] <= ate)
        ff = frase_forte(falas, de, ate, i)
        momentos.append({"id": f"m{k + 1:02d}", "pico": i, "de": de, "ate": ate, "nota": round(float(nota[i]), 2),
                         "motivos": motivos or ["pico geral"], "texto": texto[:1200],
                         "frase_forte": ff[2] if ff else "",
                         "flash": [round(max(de, ff[0] - 0.2), 2), round(min(ate, ff[1] + 0.3), 2)] if ff and ff[1] - ff[0] < 6 else
                         [max(de, i - 1.5), min(ate, i + 1.5)]})
    # curva resumida pro gráfico do estúdio (no máximo 1500 pontos)
    passo = max(1, N // 1500)
    curva = [round(float(nota[j:j + passo].max()), 2) for j in range(0, N, passo)]
    util.grava_json(os.path.join(P, "momentos.json"), {
        "sinais": {"chat": S["tem_chat"], "transcricao": S["tem_texto"]},
        "passo": passo, "curva": curva, "momentos": momentos})
    if not S["tem_texto"]:
        print("(Sem transcrição: os momentos saíram só pelo som. Transcreva pra ter frases e ganchos.)")
    print(f"PRONTO. {len(momentos)} momentos (do mais forte pro mais fraco):")
    for m in momentos:
        print(f"  {m['id']}  {util.hms(m['de'])}–{util.hms(m['ate'])}  nota {m['nota']}  ·  {', '.join(m['motivos'])}"
              f"  ·  {m['frase_forte'][:90]}")
