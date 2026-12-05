"""Dados de futebol abertos pro estúdio (roda no .programas/futebol-venv; `py cortes.py futebol ...` chama sozinho).

    py cortes.py futebol jogador "endrick"                 perfil, valor de mercado (histórico) e transferências (Transfermarkt)
    py cortes.py futebol rodada [N] [--liga=br.1] [--temporada=2026]   jogos e placares (openfootball, domínio público)
    py cortes.py futebol tabela [--liga=br.1] [--temporada=2026] [--ate=N]   classificação calculada dos placares
    py cortes.py futebol campo <saida.png> [--marca=433] [--meio] [--horizontal]   campo desenhado (mplsoccer) nas cores da marca
    py cortes.py futebol atualizar                         git pull do football.json + Transfermarkt se tiver mais de 30 dias

Fontes e licenças: openfootball/football.json (CC0, domínio público); transfermarkt-datasets (CC0, dados coletados do
Transfermarkt: cite "dados: Transfermarkt via transfermarkt-datasets"; é uma foto periódica, diga a data). Ligas no
football.json: br.1 (ano: 2026), en.1 en.2 es.1 it.1 de.1 fr.1 pt.1 nl.1 (temporada: 2026-27).
Saída curta de propósito (cada linha volta pro chat).
"""
import json
import os
import subprocess
import sys
import time
import unicodedata

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FUT = os.path.join(RAIZ, "terceiros", "futebol")
FJ = os.path.join(FUT, "football.json")
TM = os.path.join(FUT, "transfermarkt-dados")
TM_URL = "https://pub-e682421888d945d684bcae8890b0ec20.r2.dev/data/transfermarkt-datasets.zip"


def op(nome, padrao=None):
    for a in sys.argv[1:]:
        if a.startswith(f"--{nome}="):
            return a.split("=", 1)[1]
        if a == f"--{nome}":
            return True
    return padrao


def norm(s):
    return unicodedata.normalize("NFD", str(s).lower()).encode("ascii", "ignore").decode()


def _tm(nome):
    import pandas as pd
    return pd.read_csv(os.path.join(TM, nome + ".csv.gz"), low_memory=False)


def tm_data():
    f = os.path.join(TM, "data.txt")  # data de publicação do pacote (cabeçalho Last-Modified no download)
    return open(f, encoding="utf-8").read().strip() if os.path.isfile(f) else "?"


def jogador(termo):
    p = _tm("players")
    alvo = norm(termo)
    m = p[p["name"].map(norm).str.contains(alvo, regex=False)]
    if m.empty:
        print(f"Não achei '{termo}' no Transfermarkt (foto de {tm_data()}).")
        return
    m = m.sort_values(["last_season", "market_value_in_eur"], ascending=False)
    if len(m) > 1:
        print("vários: " + " · ".join(f"{r.name} ({r.current_club_name}, id {r.player_id})" for r in m.head(6).itertuples()))
    j = m.iloc[0]
    v = _tm("player_valuations")
    v = v[v.player_id == j.player_id].sort_values("date")
    t = _tm("transfers")
    t = t[t.player_id == j.player_id].sort_values("transfer_date")
    eur = lambda x: "—" if x != x else (f"€{x / 1e6:.1f}M" if x >= 1e6 else f"€{x / 1e3:.0f}k")  # noqa: E731
    print(f"{j['name']} · {j.get('position')} · nasc. {str(j.date_of_birth)[:10]} · {j.country_of_citizenship} · "
          f"clube: {j.current_club_name} · contrato até {str(j.contract_expiration_date)[:10]} · valor {eur(j.market_value_in_eur)} "
          f"(máx. {eur(j.highest_market_value_in_eur)})")
    if len(v):
        pts = v.iloc[:: max(1, len(v) // 8)]
        print("valor: " + " → ".join(f"{str(r.date)[:7]} {eur(r.market_value_in_eur)}" for r in pts.itertuples())
              + f" → {str(v.iloc[-1].date)[:7]} {eur(v.iloc[-1].market_value_in_eur)}")
    for r in t.itertuples():
        print(f"transferência {str(r.transfer_date)[:10]}: {r.from_club_name} → {r.to_club_name} · taxa {eur(r.transfer_fee)} · valor na época {eur(r.market_value_in_eur)}")
    print(f"fonte: Transfermarkt via transfermarkt-datasets (CC0), foto de {tm_data()}; confira valores recentes no site.")


def _jogos(liga, temporada):
    f = os.path.join(FJ, temporada, liga + ".json")
    if not os.path.isfile(f):
        print(f"Não há {liga} em {temporada}. Disponível: " + ", ".join(sorted(os.listdir(os.path.join(FJ, temporada)))) if os.path.isdir(os.path.join(FJ, temporada)) else f"temporada {temporada} não existe")
        sys.exit(1)
    return json.load(open(f, encoding="utf-8"))


def _placar(m):
    sc = m.get("score")
    if isinstance(sc, list):
        return sc if len(sc) == 2 else None
    if isinstance(sc, dict) and sc.get("ft"):
        return sc["ft"]
    if m.get("score1") is not None:
        return [m["score1"], m["score2"]]
    return None


def rodada(n=None, liga="br.1", temporada="2026"):
    d = _jogos(liga, temporada)
    rodadas = []
    for m in d["matches"]:
        if m["round"] not in rodadas:
            rodadas.append(m["round"])
    if n is None:  # última rodada com placar
        com = [m["round"] for m in d["matches"] if _placar(m)]
        alvo = com[-1] if com else rodadas[0]
    else:
        alvo = next((r for r in rodadas if r.split()[-1] == str(n)), None)
        if not alvo:
            print(f"rodada {n} não existe ({len(rodadas)} rodadas)")
            return
    ult = max((m["date"] for m in d["matches"] if _placar(m)), default="?")
    print(f"{d['name']} · {alvo} (último placar na base: {ult})")
    for m in d["matches"]:
        if m["round"] == alvo:
            s = _placar(m)
            print(f"{m['date']}  {m['team1']} {s[0] if s else ''} x {s[1] if s else ''} {m['team2']}".replace("  x  ", " x "))
    print("fonte: openfootball/football.json (domínio público); confira placares recentes numa fonte oficial.")


def tabela(liga="br.1", temporada="2026", ate=None):
    d = _jogos(liga, temporada)
    T = {}
    for m in d["matches"]:
        if ate and int(m["round"].split()[-1]) > int(ate):
            continue
        s = _placar(m)
        if not s:
            continue
        for time_, gp, gc in ((m["team1"], s[0], s[1]), (m["team2"], s[1], s[0])):
            r = T.setdefault(time_, {"J": 0, "V": 0, "E": 0, "D": 0, "GP": 0, "GC": 0})
            r["J"] += 1
            r["GP"] += gp
            r["GC"] += gc
            r["V" if gp > gc else "E" if gp == gc else "D"] += 1
    lin = sorted(T.items(), key=lambda kv: (-(3 * kv[1]["V"] + kv[1]["E"]), -kv[1]["V"], -(kv[1]["GP"] - kv[1]["GC"]), -kv[1]["GP"]))
    ult = max((m["date"] for m in d["matches"] if _placar(m)), default="?")
    print(f"{d['name']}{f' (até a rodada {ate})' if ate else ''} · placares até {ult} · Pts J V E D SG")
    for i, (t, r) in enumerate(lin, 1):
        print(f"{i:2d}. {t}: {3 * r['V'] + r['E']} {r['J']} {r['V']} {r['E']} {r['D']} {r['GP'] - r['GC']:+d}")
    print("fonte: calculado dos placares do openfootball (domínio público); critério de desempate simplificado (pts, V, SG, GP).")


def campo(saida, marca="433", meio=False, horizontal=False):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mplsoccer import Pitch, VerticalPitch
    canal = {"433": "classico-433", "neto-sports": "neto-sports", "10-e-faixa": "10-e-faixa"}.get(marca, marca)
    pal = json.load(open(os.path.join(RAIZ, "canais", canal, "canal.json"), encoding="utf-8")).get("paleta", {})
    base, apoio = pal.get("base", "#1E2227"), pal.get("apoio", "#B5AFA6")
    P = Pitch if horizontal else VerticalPitch
    pitch = P(pitch_type="statsbomb", pitch_color=base, line_color=apoio, linewidth=2.2, half=bool(meio), pad_top=2, pad_bottom=2)
    fig, ax = pitch.draw(figsize=(10.8, 6.08) if horizontal else (6.08, 10.8))
    fig.set_facecolor(base)
    saida = saida if os.path.isabs(saida) else os.path.join(os.getcwd(), saida)
    os.makedirs(os.path.dirname(saida) or ".", exist_ok=True)
    fig.savefig(saida, dpi=200 if horizontal else 178, facecolor=base, bbox_inches="tight", pad_inches=0.1)
    plt.close(fig)
    print(f"campo: {saida} (marca {marca}; pra mapa de chutes/passes use mplsoccer no mesmo Pitch, coordenadas statsbomb 120x80)")


def atualizar():
    r = subprocess.run(["git", "-C", FJ, "pull", "-q", "--ff-only"], capture_output=True, text=True)
    print("football.json: " + ("atualizado" if r.returncode == 0 else r.stderr.strip()[:200]))
    f = os.path.join(TM, "players.csv.gz")
    if not os.path.isfile(f) or time.time() - os.path.getmtime(f) > 30 * 86400:
        import io
        import urllib.request
        import zipfile
        z = subprocess.run(["curl", "-sL", TM_URL], capture_output=True).stdout
        zipfile.ZipFile(io.BytesIO(z)).extractall(TM)
        h = subprocess.run(["curl", "-sI", TM_URL], capture_output=True, text=True).stdout
        lm = next((l.split(":", 1)[1].strip() for l in h.splitlines() if l.lower().startswith("last-modified")), "")
        if lm:
            open(os.path.join(TM, "data.txt"), "w", encoding="utf-8").write(time.strftime("%d/%m/%Y", time.strptime(lm, "%a, %d %b %Y %H:%M:%S GMT")))
        print(f"transfermarkt: baixado de novo ({len(z) / 1e6:.0f} MB)")
    else:
        print(f"transfermarkt: em dia (foto de {tm_data()})")


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    if not a:
        print(__doc__)
    elif a[0] == "jogador" and len(a) > 1:
        jogador(" ".join(a[1:]))
    elif a[0] == "rodada":
        rodada(a[1] if len(a) > 1 else None, op("liga", "br.1"), op("temporada", "2026"))
    elif a[0] == "tabela":
        tabela(op("liga", "br.1"), op("temporada", "2026"), op("ate"))
    elif a[0] == "campo" and len(a) > 1:
        campo(a[1], op("marca", "433"), bool(op("meio")), bool(op("horizontal")))
    elif a[0] == "atualizar":
        atualizar()
    else:
        print(__doc__)
