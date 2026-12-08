"""Custo estimado de cada vídeo: tokens do Claude, caracteres do ElevenLabs, em US$ e R$.

Cada pasta de trabalho (projetos/<p>, filmes/<f>, referencias/<r>) guarda um custos.json com uma linha por gasto:
    {"quando", "tipo": "claude"|"elevenlabs"|"imagem"|"outro", "descricao", "modelo", "tokens": {...}, "caracteres", "usd"}

Preços (conferidos em 2026-11, tabela oficial da Anthropic): US$ por milhão de tokens. No plano Pro/Max o Claude
não cobra por token; o valor é o equivalente em API, bom pra comparar vídeos e saber quanto custaria fora do plano.
ElevenLabs: proporção do plano (US$ do plano ÷ créditos do mês), ajustável no .env.
"""
import datetime
import json
import os
import subprocess

from . import util

PRECOS = {  # entrada, saída, leitura de cache, escrita de cache (US$ / 1M tokens)
    "claude-opus-5-5": (4.00, 20.00, 0.20, 5.00),
    "claude-opus-5": (5.00, 25.00, 0.50, 6.25),
    "claude-sonnet-5-5": (2.00, 10.00, 0.10, 2.50),
    "claude-sonnet-5": (2.00, 10.00, 0.20, 2.50),
    "claude-haiku-5-5": (0.10, 0.50, 0.01, 0.125),
    "claude-fable-5-2": (8.00, 40.00, 0.20, 10.00),
}
COTACAO_ARQ = os.path.join(util.RAIZ, "cache", "cotacao.json")


def preco_modelo(modelo):
    for k, v in PRECOS.items():
        if modelo and modelo.startswith(k):
            return v
    return PRECOS["claude-opus-5-5"]


def usd_tokens(modelo, t):
    pi, po, pr, pw = preco_modelo(modelo)
    return (t.get("input", 0) * pi + t.get("output", 0) * po + t.get("cache_read", 0) * pr
            + t.get("cache_write", 0) * pw) / 1e6


def usd_elevenlabs(caracteres):
    e = util.env()
    plano = float(e.get("ELEVENLABS_USD_MES") or 22)        # Creator
    creditos = float(e.get("ELEVENLABS_CREDITOS_MES") or 121000)
    return caracteres * plano / creditos


def registrar(pasta, item):
    os.makedirs(pasta, exist_ok=True)
    arq = os.path.join(pasta, "custos.json")
    dados = util.le_json(arq, []) or []
    item = {"quando": datetime.datetime.now().isoformat(timespec="seconds"), **item}
    dados.append(item)
    util.grava_json(arq, dados)
    return item


def _curl_json(url):
    r = subprocess.run(["curl", "-s", "--max-time", "15", url], capture_output=True)
    return json.loads(r.stdout.decode("utf-8", "replace") or "null")


def cotacao():
    """Dólar comercial (PTAX de venda do Banco Central), guardado por 12 horas."""
    c = util.le_json(COTACAO_ARQ)
    agora = datetime.datetime.now()
    if c and (agora - datetime.datetime.fromisoformat(c["buscado"])).total_seconds() < 12 * 3600:
        return c
    try:
        for d in range(0, 8):
            dia = (agora - datetime.timedelta(days=d)).strftime("%m-%d-%Y")
            url = ("https://olinda.bcb.gov.br/olinda/servico/PTAX/versao/v1/odata/CotacaoDolarDia(dataCotacao=@dataCotacao)"
                   f"?@dataCotacao='{dia}'&$format=json")
            v = (_curl_json(url) or {}).get("value") or []
            if v:
                c = {"usd_brl": round(float(v[-1]["cotacaoVenda"]), 4), "fonte": "PTAX Banco Central",
                     "data": v[-1]["dataHoraCotacao"][:10], "buscado": agora.isoformat(timespec="seconds")}
                break
        else:
            raise ValueError("sem cotação nos últimos dias")
    except Exception:  # noqa: BLE001
        reserva = float(util.env().get("USD_BRL") or 5.65)
        c = c or {"usd_brl": reserva, "fonte": "valor do .env (sem internet)", "data": agora.date().isoformat(),
                  "buscado": agora.isoformat(timespec="seconds")}
    util.grava_json(COTACAO_ARQ, c)
    return c


def resumo(pasta):
    itens = util.le_json(os.path.join(pasta, "custos.json"), []) or []
    tok = {"input": 0, "output": 0, "cache_read": 0, "cache_write": 0}
    usd = {"claude": 0.0, "elevenlabs": 0.0, "imagem": 0.0, "outro": 0.0}
    chars = 0
    for i in itens:
        for k in tok:
            tok[k] += int((i.get("tokens") or {}).get(k, 0))
        usd[i.get("tipo", "outro") if i.get("tipo") in usd else "outro"] += float(i.get("usd") or 0)
        chars += int(i.get("caracteres") or 0)
    total = sum(usd.values())
    c = cotacao()
    return {"itens": len(itens), "tokens": tok, "tokens_total": sum(tok.values()), "caracteres": chars,
            "usd": {k: round(v, 4) for k, v in usd.items()}, "usd_total": round(total, 4),
            "brl_total": round(total * c["usd_brl"], 2), "cotacao": c}


def br(x, casas=2):
    s = f"{x:,.{casas}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def texto(r):
    t = r["tokens"]
    return (f"{br(r['tokens_total'], 0)} tokens (entrada {br(t['input'], 0)} · saída {br(t['output'], 0)} · cache lido "
            f"{br(t['cache_read'], 0)} · cache gravado {br(t['cache_write'], 0)}) · {br(r['caracteres'], 0)} letras de voz\n"
            f"US$ {br(r['usd_total'])} (Claude {br(r['usd']['claude'])} + ElevenLabs {br(r['usd']['elevenlabs'])}"
            f" + imagens {br(r['usd']['imagem'])} + outros {br(r['usd']['outro'])}) · R$ {br(r['brl_total'])} "
            f"(dólar a R$ {br(r['cotacao']['usd_brl'], 4)}, {r['cotacao']['fonte']}, {r['cotacao']['data']})")


def de_sessao(pasta, jsonl, de_txt=None, ate_txt=None, descricao="trabalho no chat do Claude Code"):
    """Soma o uso de tokens de uma conversa do Claude Code (o .jsonl da sessão) entre duas mensagens do usuário."""
    linhas = [json.loads(l) for l in open(jsonl, encoding="utf-8") if l.strip()]
    ini, fim = 0, len(linhas)
    if de_txt:
        ini = next(i for i, d in enumerate(linhas) if d.get("type") == "user" and de_txt in json.dumps(d, ensure_ascii=False))
    if ate_txt:
        fim = next((i for i, d in enumerate(linhas) if i > ini and d.get("type") == "user"
                    and ate_txt in json.dumps(d, ensure_ascii=False)), len(linhas))
    vistos, por_modelo = set(), {}
    for d in linhas[ini:fim]:
        m = d.get("message") or {}
        if d.get("type") != "assistant" or not m.get("usage"):
            continue
        mid = m.get("id") or d.get("uuid")
        if mid in vistos:
            continue
        vistos.add(mid)
        u = m["usage"]
        t = por_modelo.setdefault(m.get("model") or "?", {"input": 0, "output": 0, "cache_read": 0, "cache_write": 0})
        t["input"] += u.get("input_tokens", 0)
        t["output"] += u.get("output_tokens", 0)
        t["cache_read"] += u.get("cache_read_input_tokens", 0)
        t["cache_write"] += u.get("cache_creation_input_tokens", 0)
    for modelo, t in por_modelo.items():
        if modelo.startswith("<"):
            continue
        registrar(pasta, {"tipo": "claude", "descricao": descricao, "modelo": modelo, "tokens": t,
                          "usd": round(usd_tokens(modelo, t), 4), "origem": "sessao", "chamadas": len(vistos)})
    return por_modelo
