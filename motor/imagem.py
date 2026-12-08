"""Imagens das capas: recorte local (BiRefNet) e Nano Banana (Gemini) pra melhorar ou criar imagem.

    py cortes.py imagem recortar <foto> [--saida=x.png] [--modelo=general|portrait|rapido] [--aparar]
    py cortes.py imagem capa <capa.jpg> [--modelo=2|lite|pro] [--pedido="..."]
    py cortes.py imagem ia "<pedido>" --saida=x.png [--foto=a.png --foto=b.png] [--formato=9:16] [--tam=2K]
                                       [--modelo=2|lite|pro] [--pasta=filmes/<f>]

recortar  BiRefNet no próprio PC (grátis, ~1 min por foto no processador). "general" (padrão) pega o corpo inteiro e
          objetos; "portrait" capricha em cabelo de rosto; "rapido" é o u2net antigo (1 s, bordas piores).
capa      manda uma capa pronta pro Nano Banana melhorar só a parte de foto (bordas do recorte, luz, nitidez), mantendo
          texto, layout e cores. Salva ao lado: <nome>-ia.jpg (no mesmo tamanho), sem apagar a original.
ia        pedido livre com até 14 fotos de referência (montar cena, estender fundo, tratar na paleta).

Regra (CLAUDE.md e skill capas): a IA edita foto real licenciada; não inventa rosto, corpo nem cena de pessoa real.
Custo: tabela oficial do Gemini (aistudio.google.com/docs/pricing, conferida em 2026-12-06), gravado no custos.json
da pasta do filme (tipo "imagem"). Sem cota grátis: cada imagem é cobrada.
"""
import base64
import io
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request

from . import util

MODELOS = {"2": "gemini-3.1-flash-image", "lite": "gemini-3.1-flash-lite-image", "pro": "gemini-3-pro-image"}
# US$ por imagem gerada (por tamanho) e US$ por 1M tokens de entrada (texto/imagem)
PRECO_IMG = {"gemini-3.1-flash-image": {"512": 0.045, "1K": 0.067, "2K": 0.101, "4K": 0.151},
             "gemini-3.1-flash-lite-image": {"1K": 0.0336, "2K": 0.0504, "4K": 0.113},
             "gemini-3-pro-image": {"1K": 0.134, "2K": 0.134, "4K": 0.24}}
PRECO_ENTRADA = {"gemini-3.1-flash-image": 0.50, "gemini-3.1-flash-lite-image": 0.25, "gemini-3-pro-image": 2.00}
PRECO_PENSAR = {"gemini-3.1-flash-image": 3.0, "gemini-3.1-flash-lite-image": 1.5, "gemini-3-pro-image": 12.0}
RECORTE = {"general": "birefnet-general", "portrait": "birefnet-portrait", "rapido": "u2net_human_seg"}
FORMATOS = ["1:1", "2:3", "3:2", "3:4", "4:3", "4:5", "5:4", "9:16", "16:9", "21:9"]

REGRAS = ("Rules: never change the face, identity, expression, body, skin, hair, clothing, jersey or sponsor logos of any "
          "real person shown; never add or remove people; never invent an event. Keep crests and logos exactly as given.")

PEDIDO_CAPA = ("This is a finished video cover (thumbnail) for a football channel. Retouch ONLY the photographic quality: "
               "clean and refine the cutout edges of people and objects (no halos, no leftover background, natural hair "
               "edges), match the light and color of the cutout subject to the background, add subtle rim light and "
               "depth, make faces sharper with better local contrast, and remove compression artifacts and noise. "
               "Keep EXACTLY the same composition, framing, background design, brand colors, and every piece of text "
               "(same words, spelling, accents, font, size, color and position). Do not add any new text. " + REGRAS)


def _args(argv):
    pos, op, fotos = [], {}, []
    for x in argv:
        m = re.match(r"--([a-z]+)(?:=(.*))?$", x, re.S)
        if not m:
            pos.append(x)
        elif m.group(1) == "foto":
            fotos.append(m.group(2))
        else:
            op[m.group(1)] = m.group(2) if m.group(2) is not None else True
    return pos, op, fotos


def _abs(p):
    return p if os.path.isabs(p) else os.path.join(util.RAIZ, p)


def _pasta_custo(arq, pasta=None):
    if pasta:
        return _abs(pasta)
    rel = os.path.relpath(os.path.abspath(arq), util.RAIZ).replace("\\", "/").split("/")
    if len(rel) > 2 and rel[0] in ("filmes", "projetos", "referencias"):
        return os.path.join(util.RAIZ, rel[0], rel[1])
    return os.path.join(util.RAIZ, "cache", "imagem")


# ---------------------------------------------------------------- recorte local
def recortar(foto, saida=None, modelo="general", aparar=False):
    foto = _abs(foto)
    if not os.path.isfile(foto):
        util.falha(f"Não achei a foto {foto}")
    nome_modelo = RECORTE.get(modelo, modelo)
    if not os.path.isfile(os.path.join(util.RAIZ, ".programas", "u2net", "models", nome_modelo, nome_modelo + ".onnx")):
        util.falha(f"Modelo de recorte {nome_modelo} não está em .programas/u2net/models/{nome_modelo}/")
    saida = _abs(saida) if saida else os.path.splitext(foto)[0] + "-recorte.png"
    py = os.path.join(util.RAIZ, ".programas", "rea-venv", "Scripts", "python.exe")
    print(f"recortando com {nome_modelo} (BiRefNet leva ~1 min no processador)…", flush=True)
    r = subprocess.run([py, "-I", os.path.join(util.RAIZ, "motor", "_recorte.py"), foto, saida, nome_modelo] + (["--aparar"] if aparar else []),
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0 or not os.path.isfile(saida):
        util.falha("O recorte falhou: " + (r.stderr.strip().splitlines() or ["sem detalhe"])[-1][:300])
    print(r.stdout.strip())
    return saida


# ---------------------------------------------------------------- Nano Banana
def _parte_imagem(arq):
    from PIL import Image
    im = Image.open(_abs(arq))
    im.load()
    if max(im.size) > 3072:  # o modelo não precisa de mais que isso; manda menos bytes
        im.thumbnail((3072, 3072))
    buf = io.BytesIO()
    if im.mode in ("RGBA", "LA", "P"):
        im.convert("RGBA").save(buf, "PNG")
        mime = "image/png"
    else:
        im.convert("RGB").save(buf, "JPEG", quality=92)
        mime = "image/jpeg"
    return {"inline_data": {"mime_type": mime, "data": base64.b64encode(buf.getvalue()).decode()}}


def _chamar(modelo, corpo):
    chave = util.env().get("GEMINI_API_KEY")
    if not chave:
        util.falha("Falta a GEMINI_API_KEY no .env (aistudio.google.com, com cobrança ativada).")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent"
    req = urllib.request.Request(url, data=json.dumps(corpo).encode(), method="POST",
                                 headers={"x-goog-api-key": chave, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        try:
            err = json.loads(e.read()).get("error", {})
        except Exception:  # noqa: BLE001
            err = {}
        msg = err.get("message", str(e))
        if e.code == 429 or "billing" in msg.lower() or "quota" in msg.lower():
            util.falha("O Google recusou: a chave está sem cota pra gerar imagem (o plano grátis não inclui os modelos de "
                       "imagem). Ative a cobrança do projeto dessa chave em aistudio.google.com → Billing. Nada foi cobrado. "
                       f"(erro {e.code} do Google)")
        if e.code == 400 and "imageSize" in msg:
            raise ValueError("sem-tamanho")
        util.falha(f"Gemini respondeu {e.code}: {msg[:400]}")


def gerar(pedido, fotos=(), formato=None, tam="2K", modelo="2", pasta_custo=None, descricao="imagem com IA"):
    """Chama o Nano Banana e devolve (bytes da imagem, mime, texto, custo US$)."""
    mid = MODELOS.get(modelo, modelo)
    partes = [{"text": pedido}] + [_parte_imagem(f) for f in fotos]
    cfg = {"responseModalities": ["TEXT", "IMAGE"], "imageConfig": {}}
    if formato:
        cfg["imageConfig"]["aspectRatio"] = formato
    if tam:
        cfg["imageConfig"]["imageSize"] = tam
    corpo = {"contents": [{"role": "user", "parts": partes}], "generationConfig": cfg}
    print(f"Nano Banana ({mid}, {tam or 'padrão'}, {formato or 'formato livre'}) com {len(fotos)} foto(s)…", flush=True)
    try:
        r = _chamar(mid, corpo)
    except ValueError:  # modelo sem escolha de tamanho
        cfg["imageConfig"].pop("imageSize", None)
        tam = "1K"
        r = _chamar(mid, corpo)
    cand = (r.get("candidates") or [{}])[0]
    img, mime, texto = None, None, []
    for p in (cand.get("content") or {}).get("parts") or []:
        dado = p.get("inlineData") or p.get("inline_data")
        if dado and not p.get("thought"):
            img, mime = base64.b64decode(dado["data"]), dado.get("mimeType") or dado.get("mime_type")
        elif p.get("text") and not p.get("thought"):
            texto.append(p["text"])
    u = r.get("usageMetadata") or {}
    usd = (PRECO_IMG.get(mid, {}).get(tam or "1K", 0.067) if img else 0) + u.get("promptTokenCount", 0) * PRECO_ENTRADA.get(mid, 0.5) / 1e6 \
        + u.get("thoughtsTokenCount", 0) * PRECO_PENSAR.get(mid, 3.0) / 1e6
    if pasta_custo:
        from . import custos
        custos.registrar(pasta_custo, {"tipo": "imagem", "descricao": descricao, "modelo": mid, "usd": round(usd, 4),
                                       "tokens_google": {"entrada": u.get("promptTokenCount"), "saida": u.get("candidatesTokenCount"),
                                                         "pensamento": u.get("thoughtsTokenCount")}})
    if not img:
        motivo = cand.get("finishReason") or (r.get("promptFeedback") or {}).get("blockReason") or "sem imagem"
        util.falha(f"O Nano Banana não devolveu imagem ({motivo}). {' '.join(texto)[:300]}")
    print(f"custo estimado: US$ {usd:.3f}", flush=True)
    return img, mime, " ".join(texto).strip(), usd


def _formato_de(w, h):
    alvo = w / h
    return min(FORMATOS, key=lambda f: abs(int(f.split(":")[0]) / int(f.split(":")[1]) - alvo))


def _livre(base):
    n, c = f"{base}-ia", 2
    while os.path.exists(n + ".jpg"):
        n, c = f"{base}-ia-{c}", c + 1
    return n + ".jpg"


def capa(arq, modelo="2", pedido=None):
    from PIL import Image
    arq = _abs(arq)
    if not os.path.isfile(arq):
        util.falha(f"Não achei a capa {arq}")
    orig = Image.open(arq)
    w, h = orig.size
    texto = PEDIDO_CAPA + (f"\nExtra request from the editor (follow it within the rules above): {pedido}" if pedido else "")
    tam = "2K" if max(w, h) > 1100 else "1K"
    img, _, obs, usd = gerar(texto, [arq], _formato_de(w, h), tam, modelo, _pasta_custo(arq), f"capa melhorada com IA: {os.path.basename(arq)}")
    nova = Image.open(io.BytesIO(img)).convert("RGB")
    if nova.size != (w, h):  # volta pro tamanho exato da original (o formato já é o mesmo, só a escala muda)
        nova = nova.resize((w, h), Image.LANCZOS)
    base = re.sub(r"-ia(-\d+)?$", "", os.path.splitext(arq)[0])
    saida = _livre(base)
    nova.save(saida, quality=92)
    print(f"capa com IA: {util.relativo(saida)} (US$ {usd:.3f}){' · ' + obs[:200] if obs else ''}")
    return saida


def ia(pedido, saida, fotos=(), formato=None, tam="2K", modelo="2", pasta=None):
    saida = _abs(saida)
    img, mime, obs, usd = gerar(pedido + "\n" + REGRAS, fotos, formato, tam, modelo,
                                _pasta_custo(saida, pasta), f"imagem com IA: {os.path.basename(saida)}")
    from PIL import Image
    im = Image.open(io.BytesIO(img))
    os.makedirs(os.path.dirname(saida), exist_ok=True)
    if saida.lower().endswith((".jpg", ".jpeg")):
        im.convert("RGB").save(saida, quality=92)
    else:
        im.save(saida)
    print(f"imagem: {util.relativo(saida)} ({im.width}x{im.height}, US$ {usd:.3f}){' · ' + obs[:200] if obs else ''}")
    return saida


def main(argv):
    pos, op, fotos = _args(argv)
    cmd = pos[0] if pos else ""
    if cmd == "recortar" and len(pos) >= 2:
        return recortar(pos[1], op.get("saida"), op.get("modelo") or "general", bool(op.get("aparar")))
    if cmd == "capa" and len(pos) >= 2:
        return capa(pos[1], op.get("modelo") or "2", op.get("pedido"))
    if cmd == "ia" and len(pos) >= 2:
        if not op.get("saida"):
            util.falha("Diga onde salvar: --saida=filmes/<f>/capas/x.png")
        fmt = op.get("formato")
        if fmt and fmt not in FORMATOS:
            util.falha(f"Formato {fmt} não existe. Use: {', '.join(FORMATOS)}")
        return ia(pos[1], op["saida"], fotos, fmt, op.get("tam") or "2K", op.get("modelo") or "2", op.get("pasta"))
    print(__doc__)
