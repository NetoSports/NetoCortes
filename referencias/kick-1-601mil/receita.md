# Receita: "gêmeo estatístico" (modelo de dados explicado em passos)
Referência: https://www.instagram.com/reel/Dfj2jZ6J4Sl/ (@kickonomics_, 22 mil seguidores) · 601 mil views ·
48,2 mil curtidas · 260 comentários · 150 s · EP. 03 de uma série ("Who is Pedri's statistical twin?")

## Em uma frase
Pergunta curiosa sobre um craque respondida com um modelo de verdade (vizinho mais próximo em 19 estatísticas),
explicado em "passo 1, 2, 3" com gráficos editoriais limpos, e um contraponto humano no fim ("o modelo diz Kimmich,
o olho diz Iniesta").

## Especificação
- Formato/duração: vertical 1080x1920, 2 min 30 s, um plano contínuo de motion graphics.
- Gancho (0 a 3 s): foto recortada do jogador sobre círculo amarelo, selo "EP.03" e pergunta em caixa preta com
  marca-texto amarelo: "Who is Pedri's statistical twin?". A voz já diz o método: "rodamos toda temporada de meio-campo
  das 5 grandes ligas desde 2019".
  → molde: "Quem é o gêmeo estatístico de [jogador]? Rodamos [N] temporadas pra descobrir."
- Estrutura: pergunta + método (0-10) → PASSO 1 os dados: gráfico de percentis com 19 linhas, destacando onde ele é
  1º/2º e a "surpresa" (o pior número) (10-45) → PASSO 2 o modelo: fórmula de distância e "4.202 temporadas" (45-60)
  → PASSO 3 o mapa: dispersão com milhares de pontos e ele no canto (60-75) → contagem regressiva 5º a 1º (75-90)
  → "funciona dos dois lados" + impressão digital lado a lado (90-110) → o que o número não mede ("la pausa"),
  com dado de evento (110-135) → conclusão de duas faces + "Who's next? Drop a name" (135-150).
- Ritmo: sem corte; cada frase acende uma linha/ponto do gráfico. Destaque amarelo na palavra-número da frase.
- Visual: papel branco, gráficos estilo jornal de dados (pontos de percentil, enxame de abelhas, dispersão), título
  condensado em caixa alta preta ("19 STATS.", "4,202 SEASONS, ONE MAP."), etiqueta "STEP 1 · THE INPUTS" pequena em
  mono, foto do jogador redonda no canto, legenda palavra a palavra embaixo (preto, com a palavra-chave em amarelo),
  rodapé com a fonte dos dados em cada tela.
- Som: narração em inglês, 220 palavras/min, calma e segura; trilha contínua quase no volume da voz (-17,5 dB sem fala).
- Fim: pergunta pro público escolher o próximo jogador (comentários viram pauta).

## Por que performou
1. **Rigor de verdade em formato curto**: método explicado, números com fonte, até a fraqueza do jogador aparece.
2. **Resposta surpreendente com contagem regressiva** (5º ao 1º) segura até o fim.
3. **Discussão garantida**: o fim opõe modelo x olho e pede nomes; série numerada.

## O que é deles (não usar)
"Statistical twin" com Pedri, o texto, os gráficos exatos, a marca Kickonomics e o trecho de jogo ("la pausa").

## Como fazemos com o nosso conteúdo
- Motor: kit, estilo **433 DADOS** (paleta 433 em vez de papel branco, ou um "modo papel" claro como variação).
  Gráficos em código (percentis, dispersão) ou mplsoccer/matplotlib exportado em PNG por quadro.
- Dados: `terceiros/futebol` (soccerdata/FBref quando disponível, transfermarkt-datasets). Modelo simples em Python:
  z-score por liga e temporada + distância euclidiana. Sem trecho de jogo real (Content ID); no lugar, prancheta.
- 3 ideias pro canal 433:
  1. "Quem é o gêmeo estatístico de Estêvão? Rodamos 5 temporadas do Brasileirão"
  2. "O Arrascaeta de 2025 é parecido com qual meia da Europa? Pelas nossas contas"
  3. "Achamos o próximo Casemiro no Brasileirão (o modelo e o olho discordam)"
