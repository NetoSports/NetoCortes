"""O Diretor: o Claude Code rodando dentro da pasta do estúdio, com o CLAUDE.md e as skills daqui.

O estúdio do navegador manda a mensagem, o Claude trabalha (lê a transcrição, escolhe cortes, escreve ganchos,
roda os comandos) e a resposta volta pro navegador. Usa a assinatura do Claude de quem está logado no `claude`.
"""
import glob
import json
import os
import shutil
import subprocess
import time

from . import util

FERRAMENTAS = ["Read", "Write", "Edit", "Glob", "Grep", "WebSearch", "WebFetch", "Bash(py cortes.py:*)",
               "Bash(python cortes.py:*)", "mcp__*"]


def achar_claude():
    e = util.env()
    if e.get("CLAUDE_CLI") and os.path.isfile(e["CLAUDE_CLI"]):
        return e["CLAUDE_CLI"]
    p = shutil.which("claude")
    if p:
        return p
    casa = os.path.expanduser("~")
    for c in (os.path.join(casa, ".local", "bin", "claude.exe"), os.path.join(casa, ".local", "bin", "claude")):
        if os.path.isfile(c):
            return c
    base = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Claude-Data")
    achados = glob.glob(os.path.join(base, "*", "claude-code", "*", "*", "claude.exe"))
    if achados:
        return max(achados, key=os.path.getmtime)
    return None


def estado():
    exe = achar_claude()
    if not exe:
        return {"ok": False, "motivo": "Não achei o Claude Code instalado."}
    try:
        r = subprocess.run([exe, "-p", "Responda só: OK", "--output-format", "json", "--max-turns", "1"],
                           cwd=util.RAIZ, capture_output=True, timeout=90, stdin=subprocess.DEVNULL)
        d = json.loads(r.stdout.decode("utf-8", "replace") or "{}")
    except Exception as ex:  # noqa: BLE001
        return {"ok": False, "motivo": f"O Claude não respondeu: {ex}", "exe": exe}
    if d.get("is_error"):
        return {"ok": False, "motivo": d.get("result") or "erro", "exe": exe}
    return {"ok": True, "exe": exe}


def pasta_do_custo(projeto, inicio):
    """Onde anotar o gasto: a live, a referência, ou o filme que o Diretor mexeu nesta rodada."""
    if projeto and projeto.startswith("_ref-"):
        return os.path.join(util.RAIZ, "referencias", projeto[5:])
    if projeto and not projeto.startswith("_"):
        return os.path.join(util.PROJETOS, projeto)
    base = os.path.join(util.RAIZ, "filmes")
    if os.path.isdir(base):
        mexidos = []
        for d in os.listdir(base):
            P = os.path.join(base, d)
            if os.path.isdir(P):
                m = max((os.path.getmtime(os.path.join(r, f)) for r, _, fs in os.walk(P) for f in fs), default=0)
                if m >= inicio:
                    mexidos.append((m, P))
        if mexidos:
            return max(mexidos)[1]
    return os.path.join(util.RAIZ, "cache", "diretor-geral")


def registrar_custo(d, projeto, inicio, mensagem):
    from . import custos
    u = d.get("usage") or {}
    tokens = {"input": u.get("input_tokens", 0), "output": u.get("output_tokens", 0),
              "cache_read": u.get("cache_read_input_tokens", 0), "cache_write": u.get("cache_creation_input_tokens", 0)}
    modelos = list((d.get("modelUsage") or {}).keys())
    usd = d.get("total_cost_usd")
    if usd is None:
        usd = custos.usd_tokens(modelos[0] if modelos else "", tokens)
    try:
        custos.registrar(pasta_do_custo(projeto, inicio), {
            "tipo": "claude", "descricao": "Diretor: " + mensagem[:80], "modelo": ", ".join(modelos),
            "tokens": tokens, "usd": round(float(usd), 4), "origem": "diretor", "passos": d.get("num_turns")})
    except Exception as e:  # noqa: BLE001
        print(f"(não consegui anotar o custo: {e})", flush=True)


def conversar(mensagem, projeto=None, nova=False, modelo=None):
    exe = achar_claude()
    if not exe:
        util.falha("Não achei o Claude Code. Instale (irm https://claude.ai/install.ps1 | iex) e rode `claude` uma vez pra entrar.")
    sess_arq = os.path.join(util.RAIZ, "cache", "diretor.json")
    sess = util.le_json(sess_arq, {}) or {}
    chave = projeto or "_geral"
    if projeto == "_zero":
        contexto = "[Estúdio no navegador · área: criar vídeo do zero (skill video-do-zero)]\n"
    elif projeto and projeto.startswith("_ref-"):
        contexto = f"[Estúdio no navegador · referência aberta: referencias/{projeto[5:]} (skill engenharia-reversa)]\n"
    elif projeto:
        contexto = f"[Estúdio no navegador · projeto aberto: {projeto}]\n"
    else:
        contexto = "[Estúdio no navegador]\n"
    args = [exe, "-p", contexto + mensagem, "--output-format", "stream-json", "--verbose",
            "--permission-mode", "acceptEdits", "--allowedTools", *FERRAMENTAS]
    if modelo in ("opus", "sonnet", "haiku"):
        args += ["--model", modelo]
    if sess.get(chave) and not nova:
        args += ["--resume", sess[chave]]
    inicio = time.time()
    r = subprocess.Popen(args, cwd=util.RAIZ, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    sid = None
    for linha in r.stdout:
        t = linha.decode("utf-8", "replace").strip()
        if not t:
            continue
        try:
            d = json.loads(t)
        except json.JSONDecodeError:
            print(t, flush=True)
            continue
        sid = d.get("session_id") or sid
        if d.get("type") == "assistant":
            if d.get("message", {}).get("model") == "<synthetic>":
                continue  # aviso do próprio programa (ex.: não logado), não é resposta do Claude
            for b in d.get("message", {}).get("content", []):
                if b.get("type") == "text" and b["text"].strip():
                    print("DIRETOR " + json.dumps(b["text"], ensure_ascii=False), flush=True)
                elif b.get("type") == "tool_use":
                    inp = b.get("input", {})
                    o_que = inp.get("description") or inp.get("command") or inp.get("file_path") or inp.get("pattern") or ""
                    print(f"FERRAMENTA {b.get('name')}: {str(o_que)[:160]}", flush=True)
        elif d.get("type") == "result":
            if d.get("is_error"):
                motivo = d.get("result") or "O Diretor parou com erro."
                if "login" in motivo.lower() or "logged in" in motivo.lower():
                    motivo = ("O Claude Code deste computador ainda não está conectado à sua conta. Abra o PowerShell, "
                              "rode `claude`, digite /login e entre com a sua conta do Claude (uma vez só). "
                              "Depois é só mandar o comando de novo.")
                util.falha(motivo)
            custo = d.get("total_cost_usd")
            registrar_custo(d, projeto, inicio, mensagem)
            print(f"PRONTO. ({d.get('num_turns', 0)} passos{f', US$ {custo:.3f}' if custo else ''})", flush=True)
    r.wait()
    if sid:
        sess[chave] = sid
        util.grava_json(sess_arq, sess)
    if r.returncode not in (0, None):
        util.falha("O Diretor terminou com erro.")
