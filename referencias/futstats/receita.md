# Receita: infográfico narrado de dados ("433 DADOS")
Referência: @_fut.stats (perfil) · reels DgODnEUN6GZ (chance de escapar do Z4, 85,9 mil plays, outlier ~30x),
DgSUcciqiep (Vila Nova de volta à Série A, 13,6 mil), DgU8mC2hOfO (Vojvoda no Fortaleza, 2,3 mil).
Média do perfil nos últimos 12 reels: ~2 a 3 mil plays; picos em 10 a 86 mil.
(DgSUcciqiep não baixou: o Instagram exigiu login. Analisei os outros dois e as capas do perfil.)

## Em uma frase
Um "slide" de dados que se monta enquanto a voz lê: plano único de 50 a 60 s, numa moldura fixa de estádio
ilustrado, com título, gráfico, números e uma legenda curta que destaca o número que está sendo dito.

## Especificação
- Formato/duração: vertical 1080x1920, 48 a 60 s (um ou outro passa de 70 s), **um plano só** (0 cortes): o
  movimento vem dos elementos entrando.
- Gancho (0 a 3 s): a notícia em uma frase com número, falada logo no primeiro quadro, sobre a capa do tema (escudos
  dos times ou retrato ilustrado). Molde: "[Fato do dia]: [número que surpreende]." ex.: "Faltam 2 rodadas e 2 vagas
  do Z4 seguem abertas."
- Estrutura: capa com escudos/retrato (0 a 5 s) → 3 ou 4 "telas" de dado com título próprio (cada uma 8 a 15 s:
  barras de chance, blocos V/E/D, títulos por ano, tabela de jogos, confronto direto) → pergunta final + logo (4 s).
- Ritmo: a cada 1 a 2 s entra uma linha, uma barra, um número ou um selo, sempre na palavra falada; títulos de seção
  trocam a cada ~10 s. Fala 130 a 175 palavras/min (voz sintética masculina, tom de jornal).
- Visual: moldura fixa (ilustração em meio-tom de estádio no topo e no rodapé, a mesma em todo vídeo); papel creme
  com grade fina (ou escuro, na versão de perfil); cabeçalho com logo à esquerda e o tema em mono à direita; "kicker"
  em mono espaçado na cor de destaque; título em condensada pesada; dados na cor de destaque (laranja); fonte da
  informação em mono pequeno no rodapé da tela.
- Legenda: uma frase curta por vez, centralizada acima do rodapé, em condensada; o número/palavra-chave dentro de
  uma caixa cheia na cor de destaque.
- Som: voz por cima de trilha discreta; sem efeitos marcados.
- Fim: pergunta pra comentar ("Quem escapa?") + logo e @.
- Texto do post: o vídeo inteiro reescrito em parágrafos, com a metodologia ("pelos nossos cálculos...") e as fontes
  dos dados. Isso dá autoridade e é parte do formato.

## Por que performa
1. **Conta própria**: o maior pico ("pelos nossos cálculos, a chance de escapar") traz um número que ninguém mais
   tem. Notícia + cálculo original = transformação de verdade (bom pra monetizar).
2. **Assunto quente do dia** (rebaixamento, acesso, demissão) com um recorte numérico.
3. **Leitura sem som**: a legenda e o gráfico contam tudo.
4. **Moldura fixa**: o público reconhece a marca no primeiro quadro, e o custo de produção é baixo.

## O que é deles (não usar)
As ilustrações de estádio e os retratos ilustrados, o logo e o nome "fut.stats", a cor laranja + creme como
identidade, os textos e os cálculos deles.

## Como fazemos com o nosso conteúdo: "433 DADOS"
- Motor: um modelo fixo em canvas (como os nossos filmes, render pelo lemo-opuscar), alimentado por um
  `video.json` por vídeo: tema, cabeçalho, cenas (tipo de componente + dados + palavra que dispara) e a narração.
  Fazer um vídeo novo = escrever o JSON + gravar a voz + render. Sem montar tela à mão.
- Identidade: paleta 433 (slate/titânio/lima). Moldura de estádio **desenhada em código, nossa** (meio-tom em
  titânio, telão com barras em lima). Duas versões: escura (slate com cetim, padrão) e clara (titânio).
  Tipos: Barlow Condensed (títulos/números) + Courier Prime (mono, kicker e fontes). Esboço:
  `referencias/futstats/modelo-433/` (`escuro_0.5.jpg` e `claro_0.5.jpg`).
- Componentes da primeira versão: capa com escudos · barras horizontais (%, gols, pontos) · número grande com
  contador · blocos V/E/D · chips de anos/títulos · tabela de jogos (data, escudo, placar) · confronto direto ·
  pergunta final. Legenda com a palavra-chave em caixa lima.
- Material nosso: só os escudos (PNG) e, quando tiver, uma foto recortada; o resto é dado + voz.
- Voz: Will - Dynamic Voiceover (ou a voz clonada do canal).
- 3 ideias pro 433:
  1. "Quem cai? A chance de cada time no Z4, pelas nossas contas" (o formato que deu 86 mil).
  2. "Neymar 501: de onde vieram os gols" (já temos os dados; serve de piloto).
  3. "O técnico que mais trocou de clube no Brasileirão 2026", com tabela de passagens e aproveitamento.
