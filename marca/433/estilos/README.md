# Os 2 estilos de vídeo da O CLÁSSICO 433 (aprovados em 30/11/2026)

Os dois usam a paleta e as texturas de `../MARCA.md` + `../tema.js`, a voz **Will - Dynamic Voiceover**
(ElevenLabs `0YziWIrqiRTHCxeg1lyc`, velocidade 1,1, estabilidade 0,35, estilo 0,55: use `narrar_will.py`) e a torcida
sintetizada com vozes (`torcida.py`, nunca ruído filtrado: soava chiado). Roteiro sempre aprovado antes da voz.
Áudio final: limitador com sobreamostragem + loudnorm linear -14 LUFS, AAC 256k (192k estoura o pico).

## 1. 433 TELESTRATOR: lances com imagem real (o usuário manda os vídeos)
Pra: gol, lance, jogador. Telestrator sobre a imagem real: congela, círculo lima no jogador, setas, rótulos,
"GOOOL" com flash; cartões de placar/contexto com fundo `cetim`/`campo`/`malha`; foto recortada (rembg) no fim.
- Modelos prontos: `filmes/2026-11-30-nico-paz-juventus/` (1 jogo, 2 ângulos + falta) e
  `filmes/2026-11-30-neymar-500-gols/` (vários gols, painel pra vídeo quadrado/TV, cartões por clube).
- Passo a passo: skill `video-do-zero`, "O caminho que já funcionou" (quadros em `gol-real/<cam>/NNNN.jpg`,
  pontos marcados no quadro de origem 1080x1920 com grade numerada).
- Direitos: sem áudio original, crédito da conta na tela e no texto, trechos de TV curtos/congelados.

## 2. 433 DADOS: infográfico narrado (referência @_fut.stats, `referencias/futstats/receita.md`)
Pra: tabela, chances, cálculos, recordes, "o que cada um precisa". Plano único de 50 a 60 s.
- `moldura.js`: estádio desenhado em código (arquibancada, gramado, torcida que se mexe) embaixo; cobertura com
  **telão de LED** no topo que reage ao vídeo: `{modo: "logo" | "numero" | "texto" | "pergunta", valor}`.
- `modelo-index.html` (do vídeo do Vasco): cabeçalho "433 DADOS", kicker mono lima, título condensado, telas
  (capa com escudos, grade de escudos com ✓, tabela pts/V/SG, barras de %, checklist, comparação lado a lado,
  selo em caixa lima, fim com jogos + pergunta) e a legenda de frase curta com a palavra-chave em caixa lima.
  Copie pra `filmes/<data>-<slug>/`, troque as telas (`tela1..telaN`), o `telao(t)` e as âncoras.
- `modelo-preparar.py` (TROCAS, LIMA, âncoras), `modelo-mixar.py` (groove leve, pop/clique nos números).
- Fontes: Barlow Condensed 800 + Courier Prime (`fontes/`).
- Escudos: **originais** (o usuário preferiu assim). Faltando algum: `py cortes.py escudo <clube> --pasta=<filme>/material`
  (baixa o PNG 700x700 do football-logos.cc e anota o crédito no CREDITOS.md) e **creditar "Fonte dos escudos:
  football-logos.cc"** no texto do post e no `CREDITOS.md` (exigência da licença deles; uso editorial).
  `estilizar_escudos.py` faz a versão em tons da marca, se um dia quiserem.
- Exemplos: `filmes/2026-11-30-vasco-libertadores/` e `filmes/2026-11-30-rebaixamento/`.
- Perspectiva própria: "pelas nossas contas" (o cálculo é o que transforma e o que performa: o pico do @_fut.stats
  foi a conta da chance de escapar). Toda tela tem a fonte do dado embaixo.
