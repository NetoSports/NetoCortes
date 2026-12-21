---
name: video-do-zero
description: Cria um vídeo novo do zero (sem live): roteiro, narração, imagem animada em código, legenda, som e render, em vertical e/ou horizontal, escolhendo o motor certo (lemo-opuscar, reel-por-codigo/HyperFrames ou Neto Studio). Use quando pedirem "cria um vídeo sobre...", "faz um reel/short/explicativo", "vídeo animado", "vídeo no estilo X", ou depois de uma engenharia reversa pra recriar o formato.
---

# Vídeo do zero

## 1. Pauta (uma pergunta por vez, só o que não der pra assumir)

Tema, canal (`canais/<id>/canal.json`; o `perfil.md` tem público e tom), formato (vertical 1080x1920, horizontal
1920x1080 ou os dois) e duração. Assuma o resto e diga em uma linha. Se houver receita
(`referencias/<nome>/receita.md`), ela manda na estrutura, no ritmo e no visual.

Cada vídeo mora em `filmes/<data>-<slug>/` (caminho curto, sem acento, sem `#` nem `?`).

**Pauta da 433** (`marca/433/MARCA.md`, seção "Roteiro, título e publicação"): evento grande sai **antes** do jogo (1 a 3 dias). Formatos que mais rendem: raio-x do
adversário ("Conheça o ___"), "a conta" (chances, pontos, dinheiro), 1 x 1 de jogadores do mesmo clube, polêmica
provada com número. Longo 16:9 de **8 a 12 min** quando o tema aguenta (dossiê, ranking, conta); 4 a 5 min só pra
notícia quente. Instagram/Shorts: série fixa com **episódio numerado** (capa no mesmo molde com "EP. N").
Roteiro da 433: os 4 ganchos, promessa em lista até 30 s, laço aberto e pergunta de dois lados (skill `ganchos-e-retencao`).

## 2. Roteiro (para antes de gravar voz)

Use a skill `content-script-writer` (lê o `perfil.md`) ou escreva seguindo `ganchos-e-retencao`:
- Gancho nos primeiros 1 a 3 s, promessa paga antes do fim, uma ideia por frase.
- Vertical 30 a 60 s (130 a 170 palavras/min). Horizontal: o tamanho que o tema pede.
- **Perspectiva própria em todo vídeo** (opinião, análise, dado, história do canal). Canal sem rosto feito em lote
  com o mesmo molde não monetiza (`docs/guias-resumo.md`). Varie o formato entre vídeos.
- Todo número com fonte conferida; sem fonte, a frase sai.
Grave o roteiro em `filmes/<pasta>/roteiro.md` e mostre à pessoa antes de seguir. Narração gasta crédito: só depois do ok.

## 3. Escolha o motor

**Se o pedido já traz um estilo** ("Estilo escolhido: ... Leia a ficha em <caminho>"): leia só essa ficha e siga ela;
o motor vem junto quando o estilo é do lemo-opuscar ou do hypit. Se o estilo é de uma coleção de skills
(`terceiros/acervo/...`), a ficha é um SKILL.md com a técnica: faça o filme no motor que melhor executa aquilo
(normalmente reel-por-codigo/HyperFrames ou o lemo-opuscar) e aplique a técnica da ficha.
**Se o pedido deixa o estilo com você**: procure no índice `terceiros/acervo/indice.json` (campos nome, grupo,
descricao, usos, caminho, motor) os 2 ou 3 que combinam com o tema, leia só as fichas deles e diga qual escolheu e por quê.
Nunca carregue o acervo inteiro nem leia várias fichas à toa (gasta tokens).

| O vídeo é... | Motor | Como |
|---|---|---|
| Explicativo/curiosidade/história animada, com narração, trilha e efeitos, num estilo de arte | **lemo-opuscar** | skill `lemo-opuscar` (101 estilos em `terceiros/lemo-opuscar/styles/`) |
| Reel rápido de tipografia + fotos/trechos nossos, com nota de movimento | **reel-por-codigo** | skill `reel-por-codigo` (HyperFrames) |
| Clone de formato viral (UGC, podcast, entrevista de rua, ranking) com legenda karaokê, B-roll e grafismo amarrados às palavras; ou variações em série do mesmo formato | **hypit** | skill `hypit` (ver abaixo) |
| Motion 3D de marca/dado (canal 433, Neto Sports) | **Neto Studio** | `F:\NetoStudio` tem o próprio CLAUDE.md; diga à pessoa pra abrir lá, ou rode os scripts dele |
| Notícia/documentário com material real (acervo, prints, dados) | **lemo-opuscar**, grupo Edit & Documentary / Evidence | idem |
| Corte de live nossa | não é aqui: `cortes-virais` | |

### lemo-opuscar neste computador
- A biblioteca já está instalada em `terceiros/lemo-opuscar` (`LEMO_OPUSCAR_HOME` no `.claude/settings.json`),
  com o núcleo e a voz offline. **Não** rode o setup que clona em `~/lemo-opuscar`.
- Comandos rodam de dentro da biblioteca com `sh` (Git Bash): `cd "$LEMO_OPUSCAR_HOME" && node core/render/still.mjs
  "F:/NetoCortes/filmes/<pasta>" 1.5 3`. O Python da biblioteca é `.venv/Scripts/python.exe`.
- Peça o tamanho certo desde o começo: vertical **1080x1920** (o vertical é outro layout, não recorte). Pros dois
  formatos, renderize duas vezes com `--size`.
- Voz em pt-BR: Kokoro offline `pm_alex`, `pm_santa` (masc.) ou `pf_dora` (fem.), `lang: pt-br`; ou edge-tts
  `pt-BR-AntonioNeural`. Números por extenso na fala e em dígito na legenda. Se a pessoa quiser a voz do canal
  (ElevenLabs), gere os WAV por fora e entregue como "gravação própria".
- Sem crédito do LemoLab nem do Opus no filme. O `CREDITS` do projeto fica na pasta.

### reel-por-codigo neste computador
- Onde a skill diz `~/reels`, use **`F:/NetoCortes/reels`** (passe `--pasta F:/NetoCortes/reels/biblioteca` e
  `--estilo F:/NetoCortes/reels/estilo.md`). O modelo do estilo está em `.claude/skills/reel-por-codigo/estilo-modelo.md`.
- `python3` = `py` no Windows. O HyperFrames roda com `npx -y hyperframes ...` (baixa o próprio Chrome na 1ª vez).
- Voz: `elevenlabs` (chave no `.env`) ou `kokoro`; o Piper não está instalado.

### hypit neste computador
- Já instalado **dentro do estúdio** (`node_modules/@hypit/hypit`, versão 0.3.5). **Não** instale global nem rode
  `npx skills add`. Comando: `node F:/NetoCortes/node_modules/@hypit/hypit/bin/hypit.mjs <args>` (ou
  `F:/NetoCortes/node_modules/.bin/hypit`), sempre de dentro da pasta do filme.
- Projeto novo: crie `filmes/<pasta>/`, copie `modelos/hypit/package.json` (troque o `name`) e
  `modelos/hypit/hypit.runtime.json`, e rode `hypit runtime use hypit.runtime.json`. O perfil já aponta o navegador
  de render pra `F:/NetoCortes/.programas/hypit-chrome` (não baixe outro no C:). `HYPIT_STATE_HOME` vem do
  `.claude/settings.json`.
- **Sem serviço pago**, o hypit compila legenda, motion graphics e visual desenhado em código e renderiza local.
  Gerar imagem/vídeo/voz por modelo (Seedance, GPT Image, MiniMax...) usa o HypiHub ou a chave de um serviço:
  **pergunte antes** (conta, orçamento) e diga o custo estimado. A voz pode vir do ElevenLabs do canal.
- Personagem gerado por IA: nunca o rosto, a voz ou o nome de uma pessoa real. Cena realista gerada por IA pede
  "Uso de IA: Sim" no envio do YouTube. O hypit pede pra manter o nome/logo dele nos relatórios e na CLI; no vídeo
  final não há marca d'água.

### Primeiro: o KIT (`kit/LEIA-ME.md`) — padrão desde 01/12/2026
Todo filme novo começa com `py cortes.py filme novo <pasta> --marca=...` e é montado no `filme.json`
(cartões, filmagem com congela/volta, desenhos, placar, CTA, som e capas já prontos no `kit/kit.js`).
Só escreva código em `cenas.js` pro que o kit não faz. Fechamento: `py cortes.py filme tudo <pasta>` (em segundo plano).
Conferência: `filme quadros` gera UMA folha; prefira um subagente barato olhando a folha. O passo a passo abaixo
fica como referência de como as peças funcionam por dentro.

### O caminho que já funcionou (canvas próprio + render do lemo-opuscar)
**Vídeos da loja Neto Sports: siga `marca/neto-sports/MARCA.md`** (Navy Heather / Birch Ivory / Spearmint Neon).
**Canal de cortes 10 E FAIXA: siga `marca/10-e-faixa/MARCA.md`** (Gunmetal Grey / Sage Mist / Lime Shock; `--marca=10-e-faixa`).
**Canal 433: siga `marca/433/MARCA.md`** (paleta Midnight Slate / Warm Titanium / Ultra Lime 60/30/10, fundo com
textura `tema.js`, nunca tela preta chapada). Os dois filmes abaixo são anteriores a essa paleta: copie a estrutura,
não as cores.
**Abertura padrão da 433 (sempre, sem a pessoa pedir; `marca/433/MARCA.md`, "Abertura padrão"):** o roteiro tem,
logo depois do gancho, uma fala curta de pedido de inscrição, direta, sem bordão (ex.: "Se você curte futebol
explicado com número, se inscreve no canal, ativa o sininho e deixa o like."). O motor acha essa fala sozinho (palavra
"inscreve") e, no `filme final`/`filme tudo`: 16:9 põe a vinheta no respiro antes dela e o overlay de inscrição por
cima (a .srt anda junto); 9:16 só o overlay, sem vinheta, e o kit esconde a legenda enquanto ele aparece. Filme com
montagem própria (index.html sem kit): no fim rode `py cortes.py abertura <pasta>` em vez de juntar na mão, e a
legenda desenhada precisa respeitar `ancoras.sem_legenda` do timeline.json. Pra desligar num vídeo: `"abertura": false`
no filme.json; pra apontar a fala: `"abertura": {"pedido": "03"}`.
Usado nos dois filmes prontos; copie a pasta mais parecida e adapte em vez de começar do nada:
- `filmes/2026-11-26-endrick-dois-fios/`: colagem editorial (receita da referência `reel-dfhfu9`).
- `filmes/2026-11-27-bellingham-trivela-psv/`: **Sports Telestrator** vertical. Lance reconstituído em código
  (campo em perspectiva, `bola(p)` e `JOG` com posições aproximadas) e, com `?real=1`, a mesma análise sobre imagem
  real (`gol-real/a1|a2/NNNN.jpg`, quadros-chave e pontos marcados no quadro de origem 1080x1920).

Passo a passo (de dentro da pasta do filme, com `PYTHONUTF8=1`):
1. `fontes.md` (cada fato com a fonte) e `roteiro.md`; **pare e mostre o roteiro**.
2. `narracao.json` (`tela` = legenda com grafia real; `fala` = grafia fonética e números por extenso), depois
   `py cortes.py narrar filmes/<pasta>`. Confira os nomes próprios transcrevendo a narração com o faster-whisper.
3. `preparar.py`: devolve a grafia real à legenda, cria as âncoras (palavra → tempo), o `timeline.json` e
   `saida/<nome>.srt`.
4. `index.html`: canvas 1080x1920, `window.render(t)` determinístico, `window.DUR`, `window.READY` (depois das
   fontes; copie as `.woff2` de `node_modules/@fontsource`, com **latin-ext** se houver š, ć, ğ...). Suporte
   `?limpo=1` (sem legenda/etiquetas) pros quadros de capa.
5. Antes do render completo, confira quadros soltos:
   `cd "$LEMO_OPUSCAR_HOME" && PLAYWRIGHT_BROWSERS_PATH=F:/NetoCortes/.programas/ms-playwright node core/render/still.mjs <pasta> 1 5 10 ... --size 1080x1920 --out <pasta>/quadros`
   e monte uma folha de contato com o ffmpeg. Erros comuns: jogador pequeno demais (aproxime a câmera), faixa de
   grama com profundidade além da câmera (cobre a tela toda), `ellipse` sem `moveTo` no holofote (faz uma faixa
   diagonal), flash no quadro 0 (vira miniatura; comece a congelada antes de 0).
6. Render: `node core/render/video.mjs <pasta> --fps 30 --workers 3 --size 1080x1920 [--q 'real=1'] --out <pasta>/saida/imagem.mp4`
   (~4 min por minuto de vídeo; rode em segundo plano).
7. `mixar.py`: trilha e efeitos sintetizados com numpy (nada de música de terceiros), ducking pela voz. **Nunca**
   `np.convolve` com janela grande nem laço Python por amostra: use média móvel por soma acumulada.
8. Junte e normalize: loudnorm em duas passadas (`I=-14:TP=-1.5:LRA=11`, medido e depois `linear=true`), vídeo
   com `-c:v copy`, áudio AAC 192k → `saida/<nome>.mp4`. Confira com `ebur128`.
9. `capas.py` (PIL, fontes TTF em `F:/NetoCortes/fontes/`): 2 hipóteses (A/B) em 1080x1920 e 1280x720, a partir de
   quadros `?limpo=1`. `publicacao.md` com os textos por rede e os créditos. `CREDITOS.md` com cada imagem.
10. `py cortes.py custo filmes/<pasta>` pra mostrar o custo; trabalho feito no chat:
    `--sessao=<.jsonl> --de="<1ª mensagem do pedido>"`.
- Nomes em `saida/`: o que tiver `imagem`, `rascunho` ou `parcial` no nome **não** aparece na Biblioteca
  (use isso pros intermediários).
- Imagens: Wikimedia Commons só CC BY / CC0 / domínio público (baixe com `curl`, devagar), recorte com
  `py cortes.py imagem recortar <foto> --aparar` (BiRefNet, ~1 min por foto; `--modelo=portrait` pra cabelo em
  rosto de perto). Polir foto/capa com IA: skill `capas` (`py cortes.py imagem ...`, pago por imagem).
  Imagem de jogo (UEFA/emissoras) só numa versão separada, com o aviso de risco de Content ID, e sem o áudio original.

## 4. Revisão antes de mostrar

- Skill `olho-de-artista`: folha de contato e nota de hierarquia, timing, easing, composição e legibilidade.
- Nota de movimento em qualquer MP4 (serve também pros cortes):
  `py .claude/skills/reel-por-codigo/scripts/nota_movimento.py <video.mp4> --meta 7.5`.
- Conferir no `ffprobe`: tamanho, fps, áudio presente, duração.
- Se houver referência: `py cortes.py referencia nova <nome>-nosso "<mp4>"` + `analisar` e compare com a receita.

## 5. Entrega

**`publicacao.md` no formato da Biblioteca** (ela separa por rede e põe um botão de copiar em cada campo):
```
## YouTube Shorts
**Título:** ...
**Descrição:** ...
**Tags:** ...
## TikTok
**Legenda:** ...
## Reels
**Legenda:** ...
## YouTube
**Título:** ...
**Descrição:** ... (com capítulos, se tiver)
```
Um `## <rede>` por rede, um `**Rótulo:**` por campo; observações gerais no topo, antes do primeiro `##`.
Data limite de postagem (jogo, rodada): diga ao usuário; ele marca na Biblioteca ("Postar até").

O MP4 (e o segundo formato), a capa, o `.srt` e os textos (skill `publicar`, salvando em
`filmes/<pasta>/publicacao.json` no mesmo formato dos cortes). Diga a duração, a nota de movimento e o caminho.
Tudo que for entregue aparece sozinho na aba **Biblioteca** do estúdio (vídeo, `.srt`, capas em `capas/`, `publicacao.md`/`.json`,
`CREDITOS.md`, `roteiro.md`), então use esses nomes.
Se o vídeo tem cena realista gerada por IA de pessoa/evento real, avise que precisa marcar "Uso de IA" no YouTube.
**Vídeo da 433:** título, descrição/SEO, tags e capa com o vidIQ, na maior nota (`py cortes.py vidiq palavra`,
`titulos`, `nota-titulo`, `nota-capa`; regra 10 do CLAUDE.md). Depois rode `py cortes.py publicacao filmes/<pasta>`
(checklist 2c da skill `publicar` + notas do vidIQ), corrija o que ele apontar e só então mostre os textos, com a nota
do título e da capa escolhidos.
