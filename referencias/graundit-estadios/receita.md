# Receita: FICHA DE ESTÁDIO (formato "estádios" da Graundit)
Referência: https://www.instagram.com/reel/DfuoUZeoJQx/ (Delle Alpi → Allianz, "Grounds History #016") ·
85,6 mil views · 3.437 curtidas · 27 comentários · publicado 14/11/2026 · 1,0x a média do perfil.
Outros do perfil analisados (01/12/2026, grade do Instagram + vidIQ):
- DfHizH3IYXk "This replaces San Siro" (Grounds News #004) · **221 mil · 3,3x** (o maior)
- DffUXM7IUWW "Dragão, redesigned" (conceito próprio, "not an official project") · 193 mil
- DfkYWIdoo34 "You've seen the renders. These are the plans" (novo estádio da Roma) · **158 mil · 2,2x**
- DgaC9ueIJyM "Fifty years. Now they might leave" (PSG/Parc des Princes) · 5,2 mil (recém-postado, ainda sem tração)
Folha de quadros a cada 5 s: `folha-5s.jpg` (a análise automática só viu 2 "planos": é motion contínuo, o corte
de cena não é detectado; use a folha).

## Em uma frase
Um estádio vira uma **ficha técnica animada**: render isométrico/planta no centro, manchete curta no topo,
ano e capacidade rolando num rodapé fixo, capítulos numerados, e cada número da narração aparece desenhado
(cota, contador, grade de pontos, carimbo, foto "presa com fita").

## Por que funciona (3 motivos)
1. **Promessa de revelação concreta no 1º segundo**: o objeto (o estádio) já está na tela e a manchete diz o
   que mudou ("This replaces San Siro", "These are the plans", "Built for the World Cup. Gone in 19 years").
   Os dois maiores outliers são *notícia de projeto novo* + *"veja o que ninguém mostrou"* (as plantas, o
   redesenho). História pura (PSG, Juventus) rende menos.
2. **Todo número vira desenho**: capacidade num contador, distância numa cota ("7,5 m"), ocupação numa grade de
   100 pontos ("34% cheio"), decisão num carimbo ("TO BE DEMOLISHED", "APPROVED"). O olho sempre tem algo novo
   (troca de estado a cada 3 a 6 s) sem corte seco.
3. **Ficha fixa = série reconhecível**: mesmo cabeçalho, mesmo rodapé (ano · capacidade · coordenadas ·
   "#016"), mesma pergunta no fim ("Delle Alpi or Allianz?", "Level two, or level three? Tell us."). Gera
   comentário (escolha binária) e coleção.

## Especificação (deles)
- Formato/duração: vertical 1080x1920, **2:54 a 2:58** (todos os 5 analisados). Um plano contínuo de motion.
- Gancho (0 a 3 s): estádio isométrico já montado + manchete serifada em 2 linhas, fala começa no 0,0 s com o fato
  ("In 1990, Italy built this stadium for the World Cup. 19 years later, Juventus knocked it down.").
  → modelo: "**[Fato com data]. [Virada em X anos/lugares/reais].**" ou "**Você viu [o boato/o render]. Isso é [a conta/a planta].**"
- Estrutura: gancho (0 a 15 s) → capítulos numerados "ONE · THE MOVES", "TWO · ITALIA 90"... (6 a 8 capítulos de
  15 a 40 s) → "the question" (escolha binária) → ficha-resumo final (render + tabela de dados).
- Ritmo: ~24 estados de tela em 3 min (1 a cada 4 a 8 s); dentro de cada estado, 2 a 3 elementos entram em
  sequência (manchete → foto → número). Contadores rolam sempre que o ano muda.
- Visual: fundo papel off-white com grade de desenho técnico; render 3D isométrico do estádio (dia/noite,
  corte, "explodido"); mapa vetorial minimalista com pinos numerados e linha tracejada (a "mudança de casa");
  fotos de arquivo P&B como polaroides com fita; contadores tipo odômetro (ANO, CAPACIDADE) no rodapé
  esquerdo; coordenadas GPS e "#série" no rodapé direito; destaque em vermelho escuro (só 1 coisa por tela);
  uma tela escura para o clímax (a semifinal de 1990). Manchete em serifa editorial, rótulos em mono.
- Legenda: **não tem** legenda karaokê; a manchete do capítulo resume a fala. Subtítulo pequeno com a fonte/data.
- Som: narrador masculino calmo, documental, **125 a 155 palavras/min** (medido: 155 na referência); trilha
  ambiente de pads/piano baixa (-20 dB nos vazios); efeitos: tique de contador, papel/fita na entrada de foto,
  baque grave na troca de capítulo, torcida ao fundo nas fotos de jogo.
- Fim: pergunta binária na tela e na voz + ficha-resumo; loop limpo (volta ao fundo da ficha).

## O que é deles (não usar)
Nome e selo "Graundit", "Grounds History #0xx"/"Grounds News", o papel creme + serifa + vermelho (é a marca
deles), os renders 3D que eles fizeram, as fotos de arquivo que usam, os textos e a voz. Também não usar o
conteúdo dos vídeos de São Januário do Impérios FC (as medições e a tese deles): fatos públicos sim, a conta
e o roteiro deles não.

## Como fazemos com o nosso conteúdo
- **Look nosso**: a "ficha" vira **prancheta técnica 433**: fundo `campo`/`cetim` slate com grade titânio bem
  apagada, linhas de desenho em titânio, **lima só no elemento da vez** (a arquibancada nova, a cota, o número);
  títulos Barlow Condensed 800, rótulos em Courier Prime (já estão em `marca/433/estilos/433-dados/fontes`).
  Neto Sports: mesma ficha na paleta navy/marfim/menta (`marca/neto-sports`), fecho com a camisa do clube.
- **Estádio desenhado em código** (não render baixado): planta e isométrico paramétricos a partir da geometria
  aberta do **OpenStreetMap** (crédito "© colaboradores do OpenStreetMap", ODbL). A medição é nossa.
- Fotos: Wikimedia Commons (CC BY/CC0/PD) como polaroide, ou fotos do usuário. Nada de foto de agência.
- Voz: Will (ElevenLabs, `narrar_will.py`) mais calmo que no TELESTRATOR (velocidade 1,0 a 1,05).
- Duração pra nós: **60 a 80 s** no vertical (Shorts/Reels/TikTok; o 3 min deles é Instagram-only e pede
  público fiel). Versão longa de 3 min só se o tema render (ex.: história completa de um estádio).
- Motor: **kit** (`py cortes.py filme novo ... --marca=433`) + `cenas.js` com as peças novas abaixo.
- Perspectiva própria: "a gente mediu no mapa" / "pelas nossas contas" + opinião no fim (a pergunta binária).

### Peças do kit (`kit/kit.js`) que já servem
| Precisa | Kit |
|---|---|
| Manchete/rótulos | `cartao` itens `txt` com `fonte` (`titulo`, `rotulo`, `sub`) e `em` |
| Número grande | `cartao` `{numero}` e `K.tag` ("≈ 30 mil") |
| Seta / tracejado do mapa | desenho `seta {pts, tracejado}`, `curva {a, ctrl, b}` |
| Pino / destaque | `anel`, `mancha`, `holofote`, `etiqueta {txt, sub}` |
| Foto de arquivo | `cartao` `{img}` / `K.foto` (sem moldura) |
| Bloco colorido | `{bloco: true}` |
| Lista de dados (ficha final) | `{lista: [[...]]}` |
| Fundo, legenda, wipe, flash, CTA, som, capas A/B | tudo pronto |

### Peças que faltam (fazer em `cenas.js` do 1º filme e depois mover pro kit)
1. **`estadio`** (a principal): estádio paramétrico em planta e isométrico. Entrada: polígonos do OSM ou
   medidas (gramado 105x68, setores com nº de fileiras, degrau, altura). Saída: desenho por setor, com
   `cresce` (fileiras subindo uma a uma), `fantasma` (o projetado, tracejado), cor por setor, câmera
   (planta ↔ isométrico ↔ corte lateral). Reutilizável em todo vídeo de estádio das três marcas.
2. **`cota`**: linha de medida de engenharia com terminais e o texto no meio ("92 m", "50 m", "7,5 m"),
   entrando desenhada. Serve também no TELESTRATOR (distância do chute).
3. **`contador`** tipo odômetro (dígitos rolando) + **`rodape`** fixo da ficha (ANO · CAPACIDADE ·
   coordenadas · nº da série). O contador serve em qualquer vídeo de dados.
4. **`grade`** de 100 pontos (ocupação / percentual), enchendo com a cor de destaque.
5. **`polaroide`**: foto com moldura clara, leve rotação e fita, entra "caindo" com som de papel.
6. **`carimbo`**: palavra em caixa ("TOMBADA", "VETADO", "APROVADO", "ESTUDO") que bate com escala e baque.
7. **`antesDepois`**: dois estados do mesmo estádio com cortina arrastável (hoje × projeto).
8. **`capitulo`**: cabeçalho "01 · O BURACO" com filete, trocando com baque.
Sugestão: 1, 2, 3 e 6 valem o kit já (aparecem em quase todo vídeo de estádio e de dados); 4, 5, 7 e 8 depois do
2º filme, se repetirem. A mudança no `kit.js` fica com a conversa do código do estúdio.

### 3 ideias nesse formato
433:
1. "São Januário quer fechar a ferradura. Tem uma capela no caminho." (este filme)
2. "O novo Morumbis? Não: as 3 vezes que o Pacaembu mudou de tamanho" (história em fichas, contador de capacidade)
3. "Maracanã: 1950 tinha 200 mil. Hoje cabem 78 mil. Onde foram parar os outros?" (antes/depois + grade de pontos)
Neto Sports (fecho com a camisa do clube):
1. "A casa do Real Madrid em 3 números" (Bernabéu reformado: teto retrátil, gramado que some) → camisa Real 26/27
2. "Por que o Flamengo ainda não tem estádio" (terreno do Gasômetro, contador de capacidade) → camisa Flamengo
3. "O Allianz Parque cabe dentro do antigo Palestra?" (antes/depois na mesma planta) → camisa Palmeiras
