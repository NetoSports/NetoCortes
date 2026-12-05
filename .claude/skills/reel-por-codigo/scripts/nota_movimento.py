#!/usr/bin/env python3
# nota_movimento.py: dá nota de 0 a 10 pro movimento de um reel renderizado e lista os trechos fracos.
# uso: python3 nota_movimento.py rascunho.mp4 [--tempos tempos.json] [--meta 7.5] [--json nota.json]
# precisa só do ffmpeg no PATH (Python padrão, nada de pip).
# Como mede: compara cada quadro com o anterior (10 quadros por segundo, em 180 px de largura) e usa a
# diferença média como "energia". Tela parada tem energia perto de zero; algo entrando, saindo ou
# cortando faz um pico. A nota junta 5 critérios: gancho, tela parada, cadência, cobertura e excesso.
import argparse, json, re, statistics, subprocess, sys

FPS = 10            # quadros analisados por segundo
PARADO = 0.1        # energia abaixo disso = nada se mexe na tela
EVENTO_MIN = 0.3    # um pico só conta como evento acima disso...
EVENTO_REL = 1.8    # ...e se for 1,8 vez maior que a mediana do segundo anterior
FLASH = 60.0        # acima disso = a tela inteira trocou (corte seco, piscada)
MAX_PARADO = 1.2    # segundos de tela parada que o reel aguenta
INTERVALO_MIN = 0.3 # dois eventos a menos disso viram um só

def energia(video):
    filtro = (f"fps={FPS},scale=180:-2,format=gray,tblend=all_mode=difference,"
              "signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-")
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", video, "-vf", filtro, "-an", "-f", "null", "-"],
                       capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit("ffmpeg falhou: " + r.stderr.strip()[-400:])
    ts = [float(x) for x in re.findall(r"pts_time:([\d.]+)", r.stdout)]
    ys = [float(x) for x in re.findall(r"YAVG=([-+\d.eE]+)", r.stdout)]
    return list(zip(ts, ys))

def eventos(serie):
    ev, ultimo = [], -9.0
    for i in range(0, len(serie) - 1):
        t, e = serie[i]
        # base = o segundo anterior, sem os 3 quadros colados (que já são a subida do próprio pico)
        base = statistics.median([y for _, y in serie[max(0, i - FPS):max(0, i - 3)]] or [0])
        antes = serie[i - 1][1] if i else 0.0
        pico = e >= antes and e >= serie[i + 1][1]
        if pico and e >= EVENTO_MIN and e >= base * EVENTO_REL and t - ultimo >= INTERVALO_MIN:
            ev.append(t); ultimo = t
    return ev

def janelas_paradas(serie):
    out, ini = [], None
    for t, e in serie + [(serie[-1][0] + 1 / FPS, 999)]:
        if e < PARADO and ini is None: ini = t
        if e >= PARADO and ini is not None:
            if t - ini >= MAX_PARADO: out.append((round(ini, 1), round(t, 1)))
            ini = None
    return out

def avaliar(serie, ini=None, fim=None):
    if ini is not None:
        serie = [(t, e) for t, e in serie if ini <= t < fim]
    if len(serie) < 3:
        return None
    t0, t1 = serie[0][0], serie[-1][0]
    dur = max(t1 - t0, 0.1)
    ev = eventos(serie)
    paradas = janelas_paradas(serie)
    # 1. gancho (2,5): o primeiro evento tem que vir em até 0,5 s
    primeiro = (ev[0] - t0) if ev else dur
    gancho = 2.5 if primeiro <= 0.5 else 1.5 if primeiro <= 1.0 else 0.8 if primeiro <= 1.5 else 0.0
    # 2. tela parada (2,5): cada segundo além de 1,2 s parado tira pontos
    excesso_parado = sum(b - a - MAX_PARADO for a, b in paradas)
    parado = 2.5 * max(0.0, 1 - excesso_parado / 3)
    # 3. cadência (2,5): um evento a cada 0,4 a 1,2 s é o ritmo de reel
    gaps = [b - a for a, b in zip(ev, ev[1:])]
    g = statistics.mean(gaps) if gaps else dur
    if 0.4 <= g <= 1.2: cad = 2.5
    elif g < 0.4: cad = 1.5
    elif g <= 2.0: cad = 2.5 - 1.5 * (g - 1.2) / 0.8
    else: cad = max(0.0, 1.0 - (g - 2.0) / 2)
    # 4. cobertura (1,5): quantos segundos têm pelo menos 1 evento
    segs = max(1, int(dur))
    cobertos = sum(1 for s in range(segs) if any(t0 + s <= t < t0 + s + 1 for t in ev))
    cobertura = 1.5 * min(1.0, (cobertos / segs) / 0.85)
    # 5. excesso (1,0): corte seco ou piscada demais cansa o olho
    flash = sum(1 for _, e in serie if e >= FLASH) / len(serie)
    excesso = 1.0 if flash <= 0.05 else max(0.0, 1 - (flash - 0.05) / 0.10)
    nota = round(gancho + parado + cad + cobertura + excesso, 1)
    return {"nota": nota, "eventos": len(ev), "primeiro_evento_s": round(primeiro, 2),
            "intervalo_medio_s": round(g, 2), "segundos_com_evento": f"{cobertos}/{segs}",
            "paradas": paradas, "flash_pct": round(flash * 100, 1),
            "partes": {"gancho": gancho, "parado": round(parado, 2), "cadencia": round(cad, 2),
                       "cobertura": round(cobertura, 2), "excesso": round(excesso, 2)},
            "_ev": ev}

def trechos_fracos(serie, ev, paradas, dur):
    fracos = []
    if not ev or ev[0] > 0.5:
        fracos.append({"de": 0.0, "ate": 1.5, "motivo": "gancho lento: nada acontece no primeiro meio segundo",
                       "correcao": "faça a manchete ou o número entrar até 0,3 s, com escala ou corte"})
    for a, b in paradas:
        fracos.append({"de": a, "ate": b, "motivo": f"tela parada por {b - a:.1f} s",
                       "correcao": "aproximação lenta (escala 1 para 1,06), palavra-chave entrando ou troca de cena no meio"})
    marcos = [0.0] + ev + [dur]
    for a, b in zip(marcos, marcos[1:]):
        if b - a > 2.0 and not any(p[0] <= a + 0.5 and p[1] >= b - 0.5 for p in paradas):
            fracos.append({"de": round(a, 1), "ate": round(b, 1), "motivo": f"{b - a:.1f} s sem nenhum evento",
                           "correcao": "quebre o trecho em 2 batidas: um elemento novo ou um destaque na palavra mais forte"})
    agitado = [t for t, e in serie if e >= FLASH]
    if len(agitado) / max(1, len(serie)) > 0.08:
        fracos.append({"de": round(agitado[0], 1), "ate": round(agitado[-1], 1), "motivo": "cortes secos ou piscadas demais",
                       "correcao": "troque metade dos cortes por entrada suave ou deslize"})
    return sorted(fracos, key=lambda f: f["de"])

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--tempos", help="tempos.json do voz.py, pra dar nota por frase")
    ap.add_argument("--meta", type=float, default=7.5)
    ap.add_argument("--json", help="onde salvar o resultado")
    a = ap.parse_args()
    serie = energia(a.video)
    if len(serie) < 5:
        sys.exit("vídeo curto demais pra medir")
    dur = serie[-1][0]
    geral = avaliar(serie)
    ev = geral.pop("_ev")
    res = {"video": a.video, "duracao_s": round(dur, 1), "meta": a.meta, **geral,
           "trechos_fracos": trechos_fracos(serie, ev, geral["paradas"], dur)}
    if a.tempos:
        frases = json.load(open(a.tempos, encoding="utf-8"))["frases"]
        res["por_frase"] = []
        for f in frases:
            r = avaliar(serie, f["inicio"], f["fim"] + 0.001)
            if r:
                r.pop("_ev")
                res["por_frase"].append({"n": f["n"], "texto": f["texto"][:60], "de": f["inicio"], "ate": f["fim"],
                                         "nota": r["nota"], "eventos": r["eventos"], "paradas": r["paradas"]})
    res["passou"] = res["nota"] >= a.meta and not res["paradas"]
    print(f"NOTA DE MOVIMENTO: {res['nota']}/10 (meta {a.meta}) · {'PASSOU' if res['passou'] else 'CORRIGIR'}")
    print(f"  {res['eventos']} eventos em {res['duracao_s']} s · primeiro em {res['primeiro_evento_s']} s · "
          f"um a cada {res['intervalo_medio_s']} s · {res['segundos_com_evento']} segundos com evento · "
          f"{res['flash_pct']}% de quadros com corte seco")
    print("  partes:", ", ".join(f"{k} {v}" for k, v in res["partes"].items()))
    for f in res.get("por_frase", []):
        print(f"  frase {f['n']:>2} ({f['de']:.1f}-{f['ate']:.1f} s) nota {f['nota']:>4} · {f['texto']}")
    for f in res["trechos_fracos"]:
        print(f"  FRACO {f['de']:.1f}-{f['ate']:.1f} s: {f['motivo']} -> {f['correcao']}")
    if a.json:
        json.dump(res, open(a.json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

if __name__ == "__main__":
    main()