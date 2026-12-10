# Receita: "seu time na Europa" (série de comparação clube BR x clube europeu)
Referência: @trechodefutebol (3.845 seguidores, 21 reels). A série ocupa os 3 maiores do perfil:
- EP. 01 Botafogo x Napoli: https://www.instagram.com/reel/DgafWOOOFUa/ · 260 mil views · 23x a média · 14,1 mil curtidas · 359 comentários · 57 s
- EP. 03 São Paulo x Milan: https://www.instagram.com/reel/DgnVeZbOHJa/ · 185 mil · 27x · 16,9 mil curtidas · 62 s (pasta `trecho-2-185mil`)
- EP. 04 Corinthians x Manchester United (escolhido na votação dos stories): https://www.instagram.com/reel/DgtLuEBulJg/ · 124 mil · 19x · 268 comentários · 60 s (pasta `trecho-3-124mil`)
Os outros reels do perfil (notícia, curiosidade) ficam em 8 a 20 mil. **O que estoura é a série, não o perfil.**

## Em uma frase
Série numerada que acha o "irmão europeu" de um clube brasileiro por 3 ou 4 paralelos (ídolo, rival rico, quase-título,
virada), contada em 1 minuto de motion graphics claro, sem cortes, com narração rápida e um resumo em pilha de cartões no fim.

## Especificação
- Formato/duração: vertical 1080x1920, 57 a 62 s, um plano contínuo (a câmera nunca corta; os elementos entram e saem).
- Gancho (0 a 3 s): selo "EPISÓDIO 1" + pergunta na tela e na voz: "Se o seu time jogasse na Europa, quem ele seria?"
  sobre uma nuvem de escudos desfocados. Em 3 s uma roleta de escudos para no par (tela dividida azul x preto).
  → molde: "Se o seu [time/jogador] fosse [lugar/época], quem ele seria?"
- Estrutura: pergunta (0-3) → revelação do par (3-8) → paralelo 1 ídolo eterno, cartões de jogador com ficha
  (jogos, gols, títulos) (8-20) → paralelo 2 "os rivais ricos" (20-28) → paralelo 3 "bater na trave" com a tabela do
  ano do vice (28-40) → virada: "mas a virada veio pros dois", taças e anos de jejum (40-50) → resumo: pilha de 5
  cartões com tudo (50-54) → CTA "Qual vai ser o próximo?" + botão "Seguir" que vira "Seguindo" (54-57).
- Ritmo: sem corte; algo novo entra a cada 1,5 a 3 s (cartão, número, escudo, tabela). Palavra-chave da fala vira
  título grande na tela ("ídolo eterno,", "rivais ricos", "bater na trave,").
- Visual: fundo cinza-claro com luz difusa; cartões brancos estilo iOS com sombra suave e cantos redondos; escudos
  oficiais; tela dividida nas cores dos dois clubes; tipografia serifada leve + sans pesada nos destaques; selo do
  perfil fixo no topo; números grandes ("91 PONTOS", "33 ANOS").
- Som: narração humana em PT-BR, 210 a 256 palavras/min (muito rápida), fala cobre ~80%; trilha suave por baixo
  (-24 dB sem fala); "whoosh" nas entradas de cartão.
- Fim: CTA de série ("Siga pra ver o próximo clube") + legenda pedindo votação nos stories (o EP. 03 diz
  "A VOTAÇÃO NO NOSSO STORY ESCOLHEU!"). Laço: o público escolhe o próximo episódio.

## Por que performou
1. **Identidade de torcedor**: cada episódio é sobre o time de alguém; a torcida compartilha ("somos o Napoli!") e
   a rival comenta pra discordar (359 comentários no EP. 01).
2. **Série com votação**: o número do episódio e a enquete transformam um reel solto em compromisso de voltar.
3. **Paralelos verificáveis em 1 minuto**: 4 fatos concretos com número, nada de opinião solta.

## O que é deles (não usar)
O nome "Seu time na Europa", os pares que já fizeram (Botafogo x Napoli, São Paulo x Milan...), o texto da legenda,
o layout exato dos cartões e a voz.

## Como fazemos com o nosso conteúdo
- Motor: kit (`kit/` + `filme.json`), estilo **433 DADOS**, vertical. Cartões e roleta de escudos em código
  (`cenas.js`); escudos do football-logos.cc com crédito; narração Will (ElevenLabs).
- **Nosso diferencial (perspectiva própria):** o par sai de uma **conta**, não de gosto: "O GÊMEO EUROPEU" calculado
  pelo vizinho mais próximo (receita `kick-1-601mil`) em números de clube (títulos, jejum, média de público, % de
  pontos, saldo de vices). A narração mostra a conta. Série "433 GÊMEOS · EP. N", capa no mesmo molde.
- Material nosso: dados do `terceiros/futebol` (transfermarkt-datasets, football.json), escudos, fotos livres de
  ídolos (Wikimedia, com crédito).
- 3 ideias pro canal 433:
  1. "O gêmeo europeu do Vasco, pelas nossas contas" (EP. 1; enquete nos stories escolhe o EP. 2)
  2. "Qual clube europeu tem o jejum mais parecido com o do Corinthians?"
  3. "O Flamengo de 2019 seria qual time na Europa? Rodamos 10 temporadas de 30 clubes"
