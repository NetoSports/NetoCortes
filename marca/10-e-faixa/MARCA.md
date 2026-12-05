# Identidade visual do 10 E FAIXA (canal de cortes do YouTube) · repaginada em 01/12/2026

Vale pra todo vídeo do canal 10 E FAIXA (cortes verticais, corte longo, capas). A 433 continua com `marca/433` e a
loja com `marca/neto-sports`: são marcas diferentes. Canal no estúdio: `canais/10-e-faixa/canal.json`.

Referência: reel @quanovaai https://www.instagram.com/reel/DgQic-hJYvg/ (`paleta-ref/`), regra 60/30/10. Base e apoio
da **2ª paleta** do vídeo; o destaque é o da **1ª paleta** (o 10% original da 2ª era Coral Laser, trocado a pedido).
HEX lidos nos cartões do vídeo (`paleta-ref/c_gun.jpg`, `c_sage.jpg`, `c_lime.jpg`).

| Papel | Cor | Hex | RGB | Uso |
|---|---|---|---|---|
| 60% base | Gunmetal Grey | `#2C2F33` | 44, 47, 51 | fundos, cartões, barras de legenda (com transparência) |
| 30% apoio | Sage Mist | `#B9C4B4` | 185, 196, 180 | texto secundário, linhas, placas, selos, fundo claro |
| 10% destaque | Lime Shock | `#C8FF1A` | 200, 255, 26 | UMA coisa por tela: a palavra-chave, o número, o gol, o "SE INSCREVE" |

Texto principal em off-white `#F3F5F1` sobre grafite, ou grafite sobre sálvia. Lima sobre sálvia não lê: no fundo
claro, o destaque vai numa placa grafite (texto lima) ou some. A base é escura, então as texturas são as mesmas das
outras marcas; a versão clara (`salvia`) é a exceção, pra telas de respiro e capas.

Parentesco: o Lime Shock é quase o mesmo lima da 433 (`#C8FF1F`) e o grafite é vizinho do slate. O que separa o
10 E FAIXA da 433 é o apoio verde-acinzentado (sálvia, fria) no lugar do titânio quente, e o logo.

## Logo
`logo.png` (150x150, RGBA): escudo preto com "10" branco, borda amarela (~`#F5D800`) e faixa de capitão verde
(~`#00983A`) e amarela. **Nunca recolorir.** Combina com a paleta porque o escudo preto senta no grafite sem brigar
(a borda amarela faz o recorte) e o verde/amarelo da faixa conversam com a lima, que é um amarelo-esverdeado neon.
Por isso mesmo: **lima nunca encostada no logo** (brilho, filete ou palavra lima ao lado dele deixam os dois
amarelos sujos). Logo em cima de grafite ou sálvia, com respiro. Tamanho máximo sem perder nitidez: ~200 px; pra
capa grande ou abertura, peça ao usuário o arquivo em alta (ou vetor).

## Fundo: nunca preto chapado
`tema.js` (objeto `T10F`, também `window.MARCA`) desenha, animado: `cetim` (dobras de grafite com luz sálvia,
padrão), `campo` (cetim + linhas de campo apagadas: lances, placar, dados), `malha` (cetim + trama de camisa),
`salvia` (versão clara) e `brilhoLima(x, y)` atrás do destaque. Amostras em `amostras/*_2.jpg` (com logo, paleta e
legenda) e `amostras/*_limpo_2.jpg` (servem de fundo de capa); folha em `amostras/folha.jpg`. Página de teste:
`index.html?tipo=cetim|campo|malha|salvia&amostra=1`.

## Nos cortes de live (`cortes.py montar`)
O `canal.json` do 10 E FAIXA tem `"fundo": "marca/10-e-faixa/fundo-cetim.mp4"` (cetim animado de 16 s, ida e volta,
em loop sem emenda) e `"logo": "marca/10-e-faixa/logo.png"`: no vertical em `faixa`, o montar põe esse fundo no
lugar da live desfocada, o logo no alto (centro, 170 px) e a caixa do gancho em grafite (`paleta.base`). Lima nos
filetes da faixa, na palavra-chave da legenda/título/gancho e na barra de progresso. Outro canal adota o mesmo
pondo essas chaves no `canal.json` dele.

**Podcast/entrevista: Short em close** (`"enquadrar": "cheio"`), como os Shorts campeões do nicho (rosto tomando a
tela, ver `referencias/capas-nicho/ANALISE.md`). Campos: `"aperto": 1.2` (close mais fechado), `"altura": 0`
(recorte encostado no topo), `"planos": [[de, ate, x_do_rosto]]` (o recorte segue quem está na tela; ache as trocas
de câmera com `ffmpeg -ss <de> -t <dur> -i live.mp4 -vf "select='gt(scene,0.3)',metadata=print:file=-" -f null -`)
e `"gancho_y": 1180` (o gancho no peito, sem cobrir o rosto). Nos dois modos o logo fica em (40, 150), 130 px, e o **título do corte vai ao lado dele** (encolhe pra caber); o @
fica centralizado abaixo da legenda, bem transparente (marca d'água), e sai quando entra a chamada. A chamada
"SE INSCREVE ▶ @" é apertada 0,9 s depois de aparecer (vira "INSCRITO ✓", cinza) com som de clique de mouse
(`sons/clique-mouse.wav`). A `faixa` com
fundo da marca fica pra live com gameplay/tela, onde não há rosto em close. Exemplo: `projetos/charla-jeffinho-cherki`. Capa no padrão: `projetos/charla-jeffinho-cherki/publicacao/capa.py`.

## Capas (padrão desde 01/12/2026)
Pesquisa em `referencias/capas-nicho/ANALISE.md`. A fórmula:
1. **Rosto do convidado em close, com emoção forte** (careta, boca aberta, gesto), ocupando a tela no vertical
   e a metade direita no 1280x720. Quadro tirado do próprio corte, em resolução cheia (`ffmpeg -ss <t> ... q.png`).
   Escolha olhando uma grade de quadros de 0,5 em 0,5 s: a expressão vende mais que a frase.
2. **Frase de até 5 palavras**: a fala dele entre aspas ("ELE É MUITO *MALA*") ou frase aberta ("JOGA MUITO,
   *MAS...*"). Nunca repete o título: completa. Nunca põe na boca dele o que ele não disse (sem aspas, 3ª pessoa).
3. **Uma palavra em lima** (o nome famoso ou a palavra que choca) + filete lima embaixo. Resto branco com contorno.
4. No topo, **o mesmo que o vídeo mostra**: logo em (40, 150), 130 px, e o título do corte ao lado dele (`--titulo`),
   sem lima (o 10% é da frase). Frase e filete centralizados pela tinta das letras.
5. No vertical, a frase fica entre 55% e 75% da altura (fora da interface do app); no 1280x720, o canto inferior
   direito fica livre (duração).
6. Sem foto de agência/clube do craque citado (tem dono): o nome vai no texto.

Comando (gera vertical, 1280x720 e a folha de conferência a 320/160 px):
`py marca/10-e-faixa/capa.py --quadro q.png --rosto x,y,altura_da_cabeça --frase "ELE É MUITO *MALA*" --aspas
--titulo "JEFFINHO SOBRE O CHERKI" --saida projetos/<p>/capas/capa-a`. Faça 3 (A citação, B frase aberta, C nome) e
teste no YouTube Studio quando der. No Shorts, imagem própria só sobe pelo Studio no computador e em conta
verificada/YPP; senão, escolha no app o quadro de rosto mais forte.

## Como usar num filme
`py cortes.py filme novo <pasta> --marca=10-e-faixa`: o `filme preparar` copia este `tema.js` e o kit lê
`window.MARCA` (cores em `T10F.COR`: `grafite`, `salvia`, `lima`). Código de um filme da 433 ou da Neto Sports
funciona trocando só o arquivo: `slate/titanio/lima` e `navy/marfim/menta` são apelidos das cores daqui.
Logo no filme: copie `logo.png` pra pasta do filme e declare em `"imagens": {"logo": "logo.png"}`.
Legenda: barra grafite translúcida, texto off-white, palavra-chave em lima, filete lima embaixo.
Capa: fundo das amostras limpas + recorte do lance/jogador + 1 palavra em lima, logo num canto longe da lima.
Foto pequena → `T10F.duotone(img)` (grafite → sálvia clara).
