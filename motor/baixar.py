"""Traz a live pro projeto: baixa de um link (YouTube, Twitch VOD, Kick...) com o yt-dlp, ou aponta um arquivo do disco."""
import glob
import json
import os
import subprocess
import sys

from . import util


def _ytdlp():
    try:
        import yt_dlp  # noqa: F401
    except ImportError:
        util.falha("Falta o yt-dlp. Instale com: py -m pip install --user yt-dlp")
    return [sys.executable, "-m", "yt_dlp"]


def baixar(nome, url=None, qualidade=1080):
    P, proj = util.projeto(nome)
    url = url or proj.get("link")
    if not url:
        util.falha("O projeto não tem link pra baixar.")
    dst = os.path.join(P, "fonte")
    os.makedirs(dst, exist_ok=True)
    print(f"Baixando {url}")
    args = [*_ytdlp(), "--newline", "--no-playlist", "--no-part", "--restrict-filenames",
            "-f", f"bv*[height<={qualidade}]+ba/b[height<={qualidade}]/b", "--merge-output-format", "mp4",
            "--write-info-json", "--write-subs", "--sub-langs", "live_chat", "--sub-format", "json",
            "-o", os.path.join(dst, "live.%(ext)s"), url]
    r = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    ultimo = -10
    for linha in r.stdout:
        t = linha.decode("utf-8", "replace").rstrip()
        if "[download]" in t and "%" in t:
            try:
                pct = float(t.split("%")[0].split()[-1])
                if pct - ultimo >= 2 or pct >= 100:
                    print(f"PROGRESSO {pct:.0f}  {t.strip()}", flush=True)
                    ultimo = pct
            except ValueError:
                pass
        elif t and not t.startswith("[debug]"):
            print(t, flush=True)
    if r.wait() != 0:
        util.falha("O download não terminou. Confira o link (live privada, com idade ou ainda ao vivo pode falhar).")
    video = os.path.join(dst, "live.mp4")
    if not os.path.isfile(video):
        cand = [f for f in glob.glob(os.path.join(dst, "live.*")) if f.endswith((".mp4", ".mkv", ".webm"))]
        if not cand:
            util.falha("O download terminou, mas não achei o vídeo.")
        video = cand[0]
    info = util.le_json(os.path.join(dst, "live.info.json"), {}) or {}
    proj.update({"video": os.path.relpath(video, P).replace("\\", "/"),
                 "titulo_original": info.get("title"), "autor_original": info.get("uploader") or info.get("channel"),
                 "link_autor": info.get("uploader_url") or info.get("channel_url"), "link": url,
                 "duracao": info.get("duration") or util.duracao(video)})
    chat = glob.glob(os.path.join(dst, "live.live_chat.json"))
    if chat:
        n = converter_chat_youtube(chat[0], os.path.join(P, "chat.json"))
        proj["chat"] = True
        print(f"Chat da live: {n} mensagens.")
    util.grava_json(os.path.join(P, "projeto.json"), proj)
    print(f"PRONTO. {util.relativo(video)}  ·  {util.hms(proj['duracao'] or 0)}")


def converter_chat_youtube(arq, dst):
    """live_chat.json do YouTube (uma linha JSON por ação) -> [[segundo, autor, texto], ...]."""
    msgs = []
    with open(arq, encoding="utf-8") as f:
        for linha in f:
            try:
                d = json.loads(linha)
            except json.JSONDecodeError:
                continue
            rep = d.get("replayChatItemAction", {})
            ms = rep.get("videoOffsetTimeMsec")
            for a in rep.get("actions", []):
                it = a.get("addChatItemAction", {}).get("item", {})
                r = it.get("liveChatTextMessageRenderer") or it.get("liveChatPaidMessageRenderer")
                if not r or ms is None:
                    continue
                txt = "".join(x.get("text", "") or (":" + x.get("emoji", {}).get("shortcuts", [""])[0].strip(":") + ":"
                                                   if x.get("emoji") else "") for x in r.get("message", {}).get("runs", []))
                autor = r.get("authorName", {}).get("simpleText", "")
                msgs.append([round(int(ms) / 1000, 2), autor, txt])
    msgs.sort()
    util.grava_json(dst, msgs)
    return len(msgs)


def importar_chat(nome, arq):
    """Chat salvo à parte: o live_chat.json do YouTube, ou um .txt/.csv com 'H:MM:SS autor: texto' por linha."""
    P, proj = util.projeto(nome)
    dst = os.path.join(P, "chat.json")
    if arq.endswith(".json"):
        n = converter_chat_youtube(arq, dst)
    else:
        import re
        msgs = []
        for linha in open(arq, encoding="utf-8", errors="replace"):
            m = re.match(r"\s*\[?(\d+:\d{2}(?::\d{2})?)\]?\s*([^:]{1,40}):\s*(.*)", linha)
            if m:
                msgs.append([util.seg(m.group(1)), m.group(2).strip(), m.group(3).strip()])
        util.grava_json(dst, msgs)
        n = len(msgs)
    proj["chat"] = True
    util.grava_json(os.path.join(P, "projeto.json"), proj)
    print(f"PRONTO. Chat: {n} mensagens.")
