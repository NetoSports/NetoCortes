---
name: capas
description: Cria e testa capas e thumbnails pra aumentar o CTR (miniatura 1280x720 do YouTube, capa vertical 1080x1920 de Shorts/Reels/TikTok), em 3 variações pra teste A/B, com foto real, texto curto e contraste, conferidas no tamanho do feed. Use quando pedirem "thumb", "thumbnail", "capa", "miniatura", "melhorar o CTR", ou ao fechar qualquer vídeo.
---

# Capas e thumbnails

A miniatura e o título nascem juntos e vendem o clique. CTR alto com retenção baixa derruba o vídeo: a capa promete
o que o vídeo entrega (veja `docs/guias-resumo.md`). Metade dos canais tem CTR entre 2% e 10%.

## 1. Antes de desenhar
- Título escolhido (ou 3 candidatos) e o gancho do vídeo. A capa **não repete** o título: completa.
- O que outros canais do nicho fazem (pra se diferenciar): com o vidIQ conectado, `vidiq_similar_thumbnails` e
  `vidiq_title_thumbnail_wins`; sem ele, `py cortes.py tendencias youtube "<termo>"` e olhe as miniaturas dos
  outliers (`https://i.ytimg.com/vi/<id>/hqdefault.jpg`).

- **Canal 433: nota do vidIQ obrigatória.** Depois de desenhar, `py cortes.py vidiq nota-capa filmes/<pasta>
  capas/<arquivo> --titulo="<título>"` em cada variação. Ajuste pelo que vier em "melhorar" (seta, foco, espaço,
  contraste), pontue de novo e fique com a maior nota como capa A. Gerar capa por IA no vidIQ só para fundo ou
  ilustração, nunca rosto, corpo ou camisa de pessoa real.

## 2. Regras de CTR
- **Um assunto só**, grande (40 a 60% da área): rosto com emoção forte, ou o objeto da história.
- **No máximo 4 palavras**, fonte pesada (Anton, Montserrat Black), legível a 160 px de largura. Uma palavra na cor
  de destaque do canal (`canais/<id>/canal.json`).
- **Contraste**: fundo simples/escurecido, sujeito recortado e claro; um elemento de tensão (seta, círculo, número,
  "X vs Y", preço, carimbo).
- Canto inferior direito livre (o YouTube põe a duração ali). No vertical, nada importante nos 15% de cima e nos
  25% de baixo (interface do app).
- Coerência de série: mesma fonte, mesma cor e mesmo lugar do logo/selo em todos os vídeos do canal.
- Sem clickbait falso, sem palavrão, sem sangue/violência (derruba anúncio).

## 3. Imagens: de onde vêm
1. **Fotos que a pessoa manda** (melhor opção). Peça no início do vídeo: "me manda 3 a 5 fotos boas de X".
2. **Licença aberta**: Wikimedia Commons, Unsplash/Pexels (sem pessoa famosa), acervos públicos; crédito na
   descrição.
3. **Frame do próprio vídeo** (corte de live nossa, filme do zero): `ffmpeg -ss <t> -i video.mp4 -frames:v 1`.
4. **Imagem do Google**: só pra referência visual. Foto de agência/clube encontrada no Google tem dono (Getty,
   AP, clubes); em capa de canal monetizado dá reivindicação. Use só se a pessoa disser que tem o direito.
5. **Imagem com IA (Nano Banana)**: `py cortes.py imagem ia "<pedido>" --saida=<pasta>/capas/x.png
   [--foto=a.png --foto=b.png] [--formato=16:9|9:16] [--tam=1K|2K] [--modelo=2|lite|pro]`. Pago, por imagem
   (Nano Banana 2 ≈ US$ 0,07 em 1K e US$ 0,10 em 2K; lite ≈ US$ 0,034; pro ≈ US$ 0,13), anotado sozinho no
   `custos.json` da pasta. Pode: fundo, cenário, objeto, ilustração, e **editar foto real licenciada** (limpar o
   recorte, igualar luz e cor, estender o fundo pro formato, montar jogador + escudo + estádio a partir das fotos
   dadas). **Nunca**: inventar ou mudar rosto, corpo, camisa ou patrocínio de pessoa real, nem criar uma cena que
   não aconteceu. A foto de origem continua precisando de licença e crédito. Sem cota grátis: se o Google recusar
   por cota, a cobrança da chave não está ativa; avise a pessoa e siga sem IA.
   (A skill `thumb-estilos` cita modelos antigos e "cota grátis": prefira o comando acima.)

### Recorte de fundo
`py cortes.py imagem recortar <foto> [--modelo=general|portrait|rapido] [--aparar]` grava `<foto>-recorte.png`.
BiRefNet no próprio PC, grátis, ~1 min por foto: `general` (padrão) pega corpo inteiro e objetos; `portrait`
capricha no cabelo em rosto de perto; `rapido` é o u2net antigo (1 s, bordas piores, só pra rascunho).

## 4. Produzir 3 variações
Use a skill `thumb-estilos` (11 estilos, composição em Pillow, gera o fundo por IA se houver chave) e/ou
`thumb-ctr` (princípios e prompt). Pra corte de live, `py cortes.py publicar <p>` já gera a capa base com a
fonte e a cor do canal (`publicacao/<corte>-capa-*.jpg`).

**Texto, fonte, selo e cor sempre pelo código** (Pillow/HTML), pra série manter a cara. A IA entra só na parte de
foto. Pra polir uma capa pronta: `py cortes.py imagem capa <capa.jpg>` (ou o botão "Melhorar" na Biblioteca) manda
a capa pro Nano Banana arrumar bordas do recorte, luz e nitidez mantendo texto e layout, e salva `<nome>-ia.jpg` ao
lado (≈ US$ 0,10). Confira se o texto saiu idêntico; se mudou uma letra, descarte a versão IA.

**10 E FAIXA**: use `marca/10-e-faixa/capa.py` (padrão e pesquisa do nicho na seção Capas de `marca/10-e-faixa/MARCA.md`).

Faça **3 variações que testem uma hipótese cada** (ex.: rosto vs objeto; número vs pergunta; cor A vs cor B).
Tamanhos: 1280x720 (miniatura YouTube, até 2 MB, JPG/PNG) e 1080x1920 (capa vertical). Salve em
`<pasta do vídeo>/capas/` como `capa-a.jpg`, `capa-b.jpg`, `capa-c.jpg`.

## 5. Conferir antes de entregar
- Abra cada capa no tamanho real e reduzida a 320 px e 160 px de largura (folha lado a lado). Se o texto não lê a
  160 px, corte palavras ou aumente.
- Com o vidIQ conectado: `vidiq_score_thumbnail` em cada uma e anote a nota.
- Entregue: as 3 capas, a hipótese de cada uma e a recomendação de **teste A/B no YouTube Studio** (até 3
  miniaturas; vence a que dá mais tempo de exibição; leva até 2 semanas; não mexer no meio).
