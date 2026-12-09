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
