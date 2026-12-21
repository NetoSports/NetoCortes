#!/usr/bin/env python3
"""Neto Cortes: estúdio de cortes de lives. Tudo que o estúdio do navegador faz, dá pra fazer por aqui.

    py cortes.py novo <projeto> "<link ou arquivo>" [--canal=<id>]   cria o projeto (link: baixa depois)
    py cortes.py baixar <projeto>                                    baixa a live do link (e o chat, se tiver)
    py cortes.py chat <projeto> "<arquivo>"                           importa o chat salvo à parte
    py cortes.py transcrever <projeto> [--modelo=small|medium]       transcreve a live inteira
    py cortes.py momentos <projeto> [--quantos=12] [--duracao=40]    acha os melhores momentos
    py cortes.py sugerir <projeto> [--quantos=6]                     cortes automáticos (sem IA) a partir dos momentos
    py cortes.py montar <projeto> [corte ...] [--rascunho]           monta os cortes (vertical e/ou horizontal)
    py cortes.py quadros <projeto> <corte>                           folha de quadros do corte pronto
    py cortes.py publicar <projeto> [corte ...]                      textos por plataforma e capas
    py cortes.py publicacao <pasta do filme ...> [--consertar]       confere o publicacao.md (checklist da 433)
    py cortes.py vidiq saldo | palavra | titulos | nota-titulo | nota-capa   título, SEO e capa com nota do vidIQ (433)
    py cortes.py trecho <projeto> <de> <ate>                         o que foi dito num trecho (com horários)
    py cortes.py tendencias google [--geo=BR]
    py cortes.py tendencias youtube "<termo>" [--periodo=hoje|semana|mes]
    py cortes.py tendencias canal "<link do canal>"
    py cortes.py referencia nova <nome> "<link ou arquivo>"          vídeo de referência pra engenharia reversa
    py cortes.py referencia analisar <nome>                          planos, ritmo, fala, gancho, som e folhas de quadros
    py cortes.py referencia profunda <nome>                          rea-video: como cada plano foi feito + plano de remake
    py cortes.py narrar <pasta>                                      narração ElevenLabs frase por frase (narracao.json)
    py cortes.py custo <pasta> [--sessao=<.jsonl> --de="<msg>" --ate="<msg>"]   custo estimado (tokens, US$, R$)
    py cortes.py imagem recortar <foto> [--modelo=general|portrait|rapido]   recorte de fundo (BiRefNet, no PC)
    py cortes.py imagem capa <capa.jpg> [--modelo=2|lite|pro]          melhora a foto da capa com o Nano Banana
    py cortes.py imagem ia "<pedido>" --saida=x.png [--foto=a.png]     imagem com o Nano Banana (pago, por imagem)
    py cortes.py abertura <pasta> [--marca=433] [--video=..] [--pedido=03] vinheta + overlay de inscrição da marca
    py cortes.py canais                                              lista os canais
    py cortes.py diretor "<mensagem>" [--projeto=<id>]               conversa com o Diretor (Claude)
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from motor import util  # noqa: E402


def opcao(nome, padrao=None):
    for a in sys.argv[1:]:
        if a.startswith(f"--{nome}="):
            return a.split("=", 1)[1]
    return padrao


def novo(nome, fonte, canal_id=None):
    if not util.nome_valido(nome):
        util.falha("O nome é curto, em minúsculas, sem espaço nem acento. Ex.: live-2026-11-26")
    P = os.path.join(util.PROJETOS, nome)
    if os.path.isfile(os.path.join(P, "projeto.json")):
        util.falha(f"O projeto {nome} já existe.")
    os.makedirs(P, exist_ok=True)
    proj = {"nome": nome, "canal": canal_id or "padrao", "idioma": "pt"}
    if fonte.startswith(("http://", "https://")):
        proj["link"] = fonte
    else:
        if not os.path.isfile(fonte):
            util.falha(f"Não achei o arquivo: {fonte}")
        proj["video"] = os.path.abspath(fonte).replace("\\", "/")
        proj["duracao"] = util.duracao(fonte)
    util.grava_json(os.path.join(P, "projeto.json"), proj)
    print(f"PRONTO. Projeto {nome} criado." + (" Próximo: baixar." if proj.get("link") else " Próximo: transcrever."))


def trecho(nome, de, ate):
    P, _ = util.projeto(nome)
    tr = util.le_json(os.path.join(P, "transcricao.json"))
    if not tr:
        util.falha("Ainda não tem transcrição.")
    a, b = util.seg(de), util.seg(ate)
    for x0, x1, t in tr["falas"]:
        if x1 >= a and x0 <= b:
            print(f"[{util.hms(x0, True)} – {util.hms(x1, True)}] {t}")


def main():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    if not a:
        print(__doc__)
        return
    cmd = a[0]
    if cmd == "novo" and len(a) >= 3:
        return novo(a[1], a[2], opcao("canal"))
    if cmd == "baixar" and len(a) >= 2:
        from motor import baixar
        return baixar.baixar(a[1], qualidade=int(opcao("qualidade", 1080)))
    if cmd == "chat" and len(a) >= 3:
        from motor import baixar
        return baixar.importar_chat(a[1], a[2])
    if cmd == "transcrever" and len(a) >= 2:
        from motor import transcrever
        return transcrever.transcrever(a[1], opcao("modelo"))
    if cmd == "momentos" and len(a) >= 2:
        from motor import momentos
        return momentos.achar(a[1], int(opcao("quantos", 12)), float(opcao("duracao", 40)))
    if cmd == "sugerir" and len(a) >= 2:
        from motor import publicar
        return publicar.sugerir(a[1], int(opcao("quantos", 6)))
    if cmd == "montar" and len(a) >= 2:
        from motor import montar
        return montar.montar(a[1], a[2:], rascunho="--rascunho" in sys.argv)
    if cmd == "quadros" and len(a) >= 3:
        from motor import montar
        return montar.folha_quadros(a[1], a[2])
    if cmd == "publicacao" and len(a) >= 2:
        from motor import publicar
        return publicar.conferir(a[1:], consertar="--consertar" in sys.argv)
    if cmd == "vidiq":
        from motor import vidiq
        return vidiq.main(a[1:], opcao)
    if cmd == "publicar" and len(a) >= 2:
        from motor import publicar
        return publicar.publicar(a[1], a[2:])
    if cmd == "trecho" and len(a) >= 4:
        return trecho(a[1], a[2], a[3])
    if cmd == "tendencias" and len(a) >= 2:
        from motor import tendencias as T
        if a[1] == "google":
            return T.google(opcao("geo", "BR"))
        if a[1] == "youtube" and len(a) >= 3:
            return T.youtube(a[2], opcao("periodo", "semana"))
        if a[1] == "canal" and len(a) >= 3:
            return T.canal(a[2])
    if cmd == "referencia" and len(a) >= 3:
        from motor import referencia as R
        if a[1] == "nova" and len(a) >= 4:
            R.nova(a[2], a[3])
            return R.analisar(a[2]) if "--analisar" in sys.argv else None
        if a[1] == "baixar":
            return R.baixar(a[2])
        if a[1] == "analisar":
            return R.analisar(a[2])
        if a[1] == "profunda":
            return R.profunda(a[2])
    if cmd == "custo" and len(a) >= 2:
        from motor import custos
        P = a[1] if os.path.isabs(a[1]) else os.path.join(util.RAIZ, a[1])
        if opcao("sessao"):
            custos.de_sessao(P, opcao("sessao"), opcao("de"), opcao("ate"), opcao("descricao") or "trabalho no chat do Claude Code")
        print(custos.texto(custos.resumo(P)))
        return
    if cmd == "narrar" and len(a) >= 2:
        from motor import narrar
        return narrar.narrar(a[1])
    if cmd == "desempenho":
        from motor import desempenho
        return desempenho.main(a[1:])
    if cmd == "futebol":
        import subprocess as _sp
        py_fut = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".programas", "futebol-venv", "Scripts", "python.exe")
        env = dict(os.environ, PYTHONUTF8="1", SOCCERDATA_DIR="F:/NetoCortes/.programas/soccerdata")
        return _sp.run([py_fut, os.path.join(os.path.dirname(os.path.abspath(__file__)), "motor", "futebol.py"), *sys.argv[2:]], env=env).returncode
    if cmd == "escudo" and len(a) >= 2:
        from motor import escudos
        return escudos.baixar(a[1:], opcao("pais"), int(opcao("tam", 700)), opcao("pasta"))
    if cmd == "abertura" and len(a) >= 2:
        from motor import abertura
        return abertura.main(a[1:], opcao)
    if cmd == "imagem":
        from motor import imagem
        return imagem.main(sys.argv[2:])
    if cmd == "filme":
        from motor import filme
        return filme.main(a[1:], opcao)
    if cmd == "canais":
        for c in util.lista_canais():
            print(f"  {c['id']:<16} {c['nome']}  {c.get('arroba', '')}")
        return
    if cmd == "diretor" and len(a) >= 2:
        from motor import diretor
        return diretor.conversar(a[1], opcao("projeto"), nova="--nova" in sys.argv, modelo=opcao("modelo"))
    print(__doc__)


if __name__ == "__main__":
    try:
        main()
    except util.Falha as e:
        print(f"ERRO: {e}", flush=True)
        sys.exit(1)
    except KeyboardInterrupt:
        sys.exit(130)
