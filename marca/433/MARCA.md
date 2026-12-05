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
