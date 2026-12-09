# Kit de vídeo (filmes do zero mais baratos)

Um filme = **`filme.json`** (o que aparece e quando) + narração + **`cenas.js`** só pro que for realmente novo.
Exemplo completo e testado: `filmes/_teste-kit/filme.json` (o Bellingham com imagem real, só configuração).

## Fluxo
```
py cortes.py filme novo <pasta> --marca=433|neto-sports|10-e-faixa     # copia kit/modelo
(roteiro.md aprovado) -> narracao.json -> py cortes.py narrar filmes/<pasta>
py cortes.py filme preparar <pasta>     # kit + marca + fontes + timeline.json + .srt
py cortes.py filme quadros <pasta> 1 5 12 30 [--q=real=1]   # UMA imagem: quadros/folha.jpg
py cortes.py filme tudo <pasta>         # som + render (cada versão) + final -14 LUFS + capas + custo
```
Etapas soltas: `render`, `som`, `final` (`--sem-abertura` pra pular), `capas`. **Marca com abertura** (hoje a 433,
`marca/433/abertura/abertura.json`): o `final` põe sozinho a vinheta (16:9) e o overlay de inscrição na fala que tem
"inscreve" (ou `"abertura": {"pedido": "03"}`; `"abertura": false` desliga); no 9:16 o kit some com a legenda nesse trecho. Escudos: `py cortes.py escudo <clube...> --pasta=<pasta>` (vira `escudo-<slug>.png`; use em `imagens` do filme.json). Quadros de filmagem: `<pasta>/<cam>/0001.jpg...` (30 fps,
1080x1920): `ffmpeg -i video.mp4 -t 10 -vf fps=30,scale=1080:1920 -q:v 3 <cam>/%04d.jpg`.

## Economia (por que o kit existe)
- Não reescreva peças: placar, selo, legenda, wipe, anel, seta, etiqueta, congela/volta, cartões, CTA já existem.
- Confira quadros com `filme quadros` (uma folha só) e, se possível, peça a um subagente barato (Haiku/Sonnet)
  pra olhar a folha e responder em texto o que está errado: imagem que entra no chat é relida a cada passo.
- Rode `filme tudo` em segundo plano e não acompanhe o log; ele imprime ~6 linhas no fim.
- Uma sessão por vídeo; Sonnet quando for repetir um formato pronto.

## filme.json (campos)
| Campo | O que é |
|---|---|
| `nome`, `marca` (433/neto-sports/10-e-faixa), `programa` (selo), `marcaWipe`, `minuto` | identidade |
| `versoes` | `[{"nome": "x", "q": ""}, {"nome": "x-gol-real", "q": "real=1"}]` (cada uma vira um MP4) |
| `imagens` | `{"apelido": "arquivo.png"}` pra usar em cartões |
| `creditos` | `{"a2": "IMAGEM: @conta"}` aparece quando a câmera `a2` está na tela |
| `texto` | `trocas` [[fala, tela]], `destaque` e `apoio` (palavras coloridas na legenda), `aspas` (id da fala citada), `ancoras` `{"nome": "palavra@idfala"}` (`palavra@id>ancoraAnterior` pra segunda ocorrência) |
| `placar` | `{"casa", "fora", "estados": [[tempo, gols casa, gols fora, "minuto"], ...]}` |
| `cortes` | tempos dos wipes · `flashes`: tempos de flash branco |
| `cenas` | `{de, ate, tipo: "cartao"|"filmagem"|<nome em cenas.js>, legenda: false, legendaY, fundo}` |
| `filmagem` | trechos `{de, ate, cam, f: n | [n0,n1] | "seq:NOME", u:[0,1], congela, volta, lento, modo, z, fx, fy | vista:[[t,z,fx,fy]...]}` |
| `sequencias` | `{"GOL": [[202,214],[226,262]]}` (pula quadros) |
| `desenhos` | `{de, ate, tipo, entra, cor}`: `anel {x,y,r}`, `seta {pts, tracejado}`, `curva {a,ctrl,b}`, `mancha`, `feixe` (coordenadas do quadro de origem) · `etiqueta {txt, sub, x?, y?}`, `tag {txt, x, y, tam}`, `holofote {x,y,rx,ry}` (tela) |
| `cta` | `{de, linhas: [[txt, em, cor]], botao: [txt, em], arroba: [txt, em]}` |
| `som` | `{bpm, acordes, gols: [tempos], efeitos: [[tempo, "impacto|pop|clique|whoosh|riser", ganho]], torcida: true}` (congeladas, voltas, wipes, setas e anéis já geram som sozinhos) |
| `capas` | `[{id, t, q, escurece: [y0,y1], textos: [[txt,x,y,tam,cor,fundo?,"titulo"|"frase"]], youtube: {recorte: [x,y,w,h], escurece, textos}}]` |

Tempos: número, `"ancora"`, `"ancora+0.3"`, `"linha:05"` (início da fala 05), `"fim:05"`.
Cores: `destaque`, `apoio`, `apoioT` (apoio translúcido), `texto`, `base`, `preto` ou `#hex`.
Fontes (`fonte`): `rotulo`, `sub`, `corpo`, `nome`, `grande`, `titulo`, `numero`, `enorme`, `frase`, `fraseP` ou CSS.

Itens de `cartao`: `{txt, x, y, fonte, cor, em, al}`, `{img, x, y, h}`, `{imgBaixo, y}`, `{escudo, x, y, tam}`,
`{bloco: true, x, y, w, h, cor}`, `{numero, x, y, fonte}`, `{lista: [[min, nome, nota, em, cor]], y0, passo}`,
`{circulo: [x, y, rx, ry]}`, `{credito, x, y}`; todos com `em` (quando entra) e opcional `ate`.

## cenas.js (só o novo)
```js
K.cena("campoAnimado", async (t, cena) => { K.fundo(t, "campo"); /* desenhe com K.g, K.texto, K.anel... */ });
```
Tudo do kit fica em `K` (`K.g`, `K.T`, `K.seg`, `K.eo`, `K.texto`, `K.etiqueta`, `K.marcador`, `K.anel`, `K.C`...).
Se uma cena nova servir pra outros vídeos, mova pro `kit.js` (assim o próximo filme não paga por ela de novo).
