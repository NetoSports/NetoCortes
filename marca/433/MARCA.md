# Identidade visual da O CLÁSSICO 433 (padrão desde 30/11/2026)

Referência: a 2ª paleta do reel @quanovaai (https://www.instagram.com/reel/DgBFdxJhoul/), regra 60/30/10.

| Papel | Cor | Hex | Uso |
|---|---|---|---|
| 60% base | Midnight Slate | `#1E2227` | fundos, cartões, barras de legenda (com transparência) |
| 30% apoio | Warm Titanium | `#B5AFA6` | texto secundário, linhas, molduras, placas, gráficos neutros |
| 10% destaque | Ultra Lime | `#C8FF1F` | UMA coisa por tela: a palavra-chave, o número, o círculo no jogador, o gol |

Texto principal em off-white `#F4F2EE`. O adversário/segundo elemento usa titânio (não inventar outra cor viva).
Vermelho, azul etc. só quando são a cor real de algo (camisa, escudo).

## Fundo: nunca preto chapado
Toda tela "vazia" (cartões, citações, dados, transições) tem textura por baixo. `tema.js` desenha, animado:
- `cetim`: dobras de tecido em slate com luz titânio (padrão);
- `campo`: cetim + linhas de campo em titânio bem apagadas (telas de placar/dados);
- `malha`: cetim + trama diagonal de camisa;
- `titanio`: versão clara (usar pouco, ex.: cartão de citação);
- `brilhoLima(x, y)`: foco suave de lima atrás do elemento de destaque.
Amostras: `marca/433/amostras/*_limpo_2.jpg` (servem de fundo de capa). Página de teste: `marca/433/index.html`
(`?tipo=cetim|campo|malha|titanio&amostra=1`).

## Como usar num filme
Copie `marca/433/tema.js` pra pasta do filme (o render serve só a pasta do filme) e:
`<script src="tema.js"></script>` → `T433.fundo(g, t, "cetim")` antes de desenhar a cena; cores em `T433.COR`.
Fotos pequenas ou de baixa resolução: `T433.duotone(img)` (slate→titânio) e recorte sem fundo (rembg).
Legenda: barra slate translúcida, texto off-white, palavra-chave em lima, filete lima embaixo.
Tipos: Barlow Condensed (títulos, números, itálico 800/900) e Inter 900 (frases curtas); latin-ext se houver acentos de outras línguas.
Capas: fundo das amostras + recorte + 1 palavra em lima.

O `canais/classico-433/canal.json` já tem `destaque: #C8FF1F` (cortes de live usam isso).

## Estilos de vídeo aprovados (30/11/2026)
Dois formatos, com kit e modelos em `estilos/` (leia `estilos/README.md` antes de fazer um vídeo da 433):
1. **433 TELESTRATOR**: lances com imagem real enviada pelo usuário, congela e desenha em cima.
2. **433 DADOS**: infográfico narrado num estádio desenhado em código, com telão de LED que reage ao vídeo.
Voz dos dois: Will - Dynamic Voiceover (ElevenLabs). Escudos: originais.

## Abertura padrão: vinheta e pedido de inscrição (desde 09/12/2026)
Arquivos prontos em `marca/433/abertura/` (fonte editável em `filmes/2026-12-09-vinheta-overlay-433-youtube/`).
- **Vídeo longo 16:9 (YouTube):** gancho → **vinheta** (`vinheta-433-16x9-imagem.mp4` + `vinheta-433-16x9-som.wav`, 7,4 s)
  → fala de **pedido de inscrição** com o **overlay** (`overlay-inscreva-se-16x9-transparente.mov`, 5,6 s, ProRes 4444 com alfa,
  som em `overlay-inscreva-se-som.wav`) → resto do vídeo. Montagem de exemplo: `filmes/2026-12-09-selecao-brasileirao-2026-433-dados/juntar_longo.py`.
- **Shorts/Reels/TikTok 9:16:** **sem vinheta**. Gancho → fala curta de pedido de inscrição com o overlay vertical
  (`overlay-inscreva-se-9x16-transparente.mov`) → resto. A legenda some enquanto o overlay está na tela.
- O pedido é direto, sem bordão. Modelo de fala: "Se você curte futebol explicado com número, se inscreve no canal,
  ativa o sininho e deixa o like." No fim, repetir de leve ("comenta / curte / segue o 433").
- **Automático:** o `py cortes.py filme final` (kit) aplica isso sozinho, achando a fala com "inscreve"; montagem própria
  roda `py cortes.py abertura <pasta>` no fim. Config em `marca/433/abertura/abertura.json`.

## Roteiro, título e publicação (desde 10/12/2026)
Base: análise de 4 canais (five.futebol, Santuário Futebolístico, Foot Splaining, Posse de Dados) e 6 perfis de Instagram,
em `marca/433/analise-referencias-2026-12-10.md`.

**Pauta**
- Evento grande sai **antes** do jogo (1 a 3 dias). Formatos que mais rendem: raio-x do adversário ("Conheça o ___"),
  "a conta" (chances, pontos, dinheiro), comparação 1 x 1 de jogadores do mesmo clube, polêmica provada com número.
- Longo 16:9: **8 a 12 min** quando o tema aguentar (dossiê, ranking, conta); 4 a 5 min só para notícia quente.
- Instagram/Shorts: preferir **série fixa com episódio numerado** (capa com o mesmo molde e "EP. N").

**Roteiro**
1. **Gancho (até 15 s)**, um destes quatro: crença derrubada ("todo mundo diz X; os números dizem Y"),
   antes x agora ("em março era o último; hoje é o terceiro"), cena com hora e lugar, ou o que está em jogo.
2. **Até 30 s:** promessa em lista ("neste vídeo: A, B e a pergunta C") e um **laço aberto** que só fecha no fim.
3. Falar com o torcedor do time pelo menos uma vez ("se você é vascaíno...").
4. Datar os números ("status de 10/12", "tabela da 33ª rodada") e citar a fonte.
5. Cada capítulo termina puxando o próximo. Fim com **pergunta de dois lados** para os comentários.

**Título**
- Time ou jogador no começo, 1 ou 2 palavras em CAIXA ALTA (REAL, CONTA, DETALHE, ERROU), promessa ou pergunta, até ~70 caracteres.
- **Vídeo longo nunca leva `#shorts`** (nem hashtag nenhuma) no título. `#shorts` só em vertical, e é opcional.

**Descrição**
- 1ª linha = o gancho com o termo de busca. Depois "Neste vídeo:" com 3 tópicos, capítulos, fontes com data, créditos
  ("Fonte dos escudos: football-logos.cc") e no máximo 3 hashtags no fim.

**Tags**
- De 8 a 12, da mais específica para a mais ampla, com variações de busca ("vasco reforços 2027", "contratações do vasco").
- Nunca: "youtube shorts", "433", "<time> ao vivo", "<time> tv", nem a mesma tag repetida com outra caixa.

**Shorts e longo juntos**
- O Shorts sai antes ou junto com o longo e liga o longo em "Vídeo relacionado"; o comentário fixado do longo cita o Shorts.

**vidIQ (obrigatório desde 21/12/2026, maior nota possível)**
- Palavra-chave: `py cortes.py vidiq palavra "<termo>" --pasta=filmes/<pasta>`. O termo de maior volume com concorrência que dá pra disputar abre o título, entra nos primeiros 150 caracteres da descrição e puxa as tags.
  **Vídeo de mistério** ("Quem é?", a resposta só no fim): o nome do jogador ou do clube nunca vai no título, na descrição nem na capa. Ele entra só nas tags; título e descrição usam o termo sem o nome ("atacante", "mercado da bola", "Série A").
- Título: `py cortes.py vidiq titulos filmes/<pasta> "<ideia>" --tipo=short|long` (gera e pontua) e `vidiq nota-titulo` nos nossos. Fica o de maior nota que respeita as regras acima (fato certo, sem entregar a resposta do mistério, sem hashtag no longo); o que não serve vai pra `vidiq descartar` com o motivo.
- Capa: `py cortes.py vidiq nota-capa filmes/<pasta> capas/<arquivo> --titulo="<título>"` em cada capa. Ajuste pelos comentários ("melhorar") e pontue de novo até parar de subir; a de maior nota é a capa A.
- Tudo fica em `filmes/<pasta>/vidiq.json`, e o `py cortes.py publicacao` avisa se faltar nota ou se houver título melhor.
- Créditos: 5 por nota (`py cortes.py vidiq saldo`). A capa gerada por IA do vidIQ (22) só para fundo ou ilustração; nunca rosto, corpo ou camisa de pessoa real.
