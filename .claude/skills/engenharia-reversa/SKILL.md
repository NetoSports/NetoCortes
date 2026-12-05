---
name: engenharia-reversa
description: Desmonta um vídeo de referência (Reels, TikTok, Shorts, YouTube) e escreve a receita pra recriar o mesmo formato com conteúdo próprio, ou seja, gancho, estrutura, ritmo de edição, linguagem visual, legenda, som e duração. Use quando pedirem "engenharia reversa desse vídeo", "como esse vídeo foi feito", "quero um igual", "copia esse formato", "faz no estilo desse", ou mandarem um link/arquivo de referência.
---

# Engenharia reversa de um vídeo de referência

O objetivo é **modelar o formato**, que é o que faz o vídeo funcionar, e não clonar o vídeo. Copia-se a estrutura do
gancho, o ritmo, o tipo de plano, o estilo da legenda, a duração e o desenho de som. As imagens, a fala, a voz, a
marca e o roteiro do outro criador **não** entram: são dele (direito autoral) e, no YouTube, reupload é "conteúdo
reutilizado", que não monetiza (veja `docs/guias-resumo.md`). Se pedirem a cópia literal (baixar e repostar,
clonar a voz da pessoa, reescrever o roteiro trocando palavras), explique isso em uma frase e ofereça a recriação do
formato.

## 1. Traga a referência e meça

```
py cortes.py referencia nova <nome> "<link ou arquivo>"
py cortes.py referencia analisar <nome>
```
Sai em `referencias/<nome>/`: `analise.md` (ficha, ritmo, fala, som, plano a plano), `analise.json`,
`gancho.jpg` (0 a 3 s a cada 0,25 s) e `storyboard.jpg` (um quadro por plano). `referencia.json` tem views,
curtidas e comentários quando veio de link.

**Leia as duas imagens** (ferramenta de ler imagem). A análise automática não vê texto na tela, cor, enquadramento
nem tipo de imagem; você vê.

Quando precisar saber **como cada plano foi produzido** (filmado, IA, 3D, motion em código, print, banco de
imagem), quais textos e grafismos entram por cima e onde caem os efeitos sonoros:
```
py cortes.py referencia profunda <nome>
```
(rea-video; demora e baixa modelos na primeira vez). Leia `referencias/<nome>/rea/VIDEO.md` primeiro e só abra o
resto pelo mapa dele. A skill `rea-video` explica a revisão; a fala em português o rea-video não transcreve bem, use
a do `analise.json`.

## 2. Ache o porquê

Antes de escrever a receita, responda em uma frase cada:
1. **Gancho**: o que acontece no primeiro 0,5 s e nos 3 primeiros segundos (imagem, texto, fala)? Que tipo é
   (pergunta, número, reação, conflito, promessa, "olha isso")?
2. **Promessa e pagamento**: o que o vídeo promete e em que segundo entrega?
3. **Estrutura**: blocos e viradas, com os segundos.
4. **Retenção**: com que frequência algo muda na tela (planos por minuto, zoom, texto, efeito)? Onde estão as
   quebras de padrão?
5. **Linguagem visual**: tipo de imagem, enquadramento, cores, fonte e posição da legenda, grafismos.
6. **Som**: voz (humana/IA, ritmo em palavras por minuto), trilha, efeitos e onde caem.
7. **Fim**: loop, chamada, corte seco?
8. **Por que performou**: compare com a média do canal quando der (`py cortes.py tendencias canal "<link>"`
   dá o outlier). Separe o que é formato (copiável) do que é a pessoa/marca (não copiável).

## 3. Escreva a receita

`referencias/<nome>/receita.md`, neste formato:

```markdown
# Receita: <nome curto do formato>
Referência: <link> · <views> · outlier <x> (se souber)

## Em uma frase
<o formato, ex.: "reação em 1ª pessoa com número na tela e corte a cada 1,5 s">

## Especificação
- Formato/duração: <vertical 1080x1920, 28 a 35 s>
- Gancho (0 a 3 s): <o que acontece, com os segundos> → modelo: "<frase-molde com [lacunas]>"
- Estrutura: <bloco 1 (s) → bloco 2 (s) → virada (s) → pagamento (s) → fim>
- Ritmo: <planos/min, plano médio, zoom/efeito a cada X s>
- Visual: <tipo de imagem, enquadramento, paleta, fonte, legenda (estilo, posição, destaque)>
- Som: <voz, palavras/min, trilha, efeitos e onde caem>
- Fim: <loop / chamada / corte seco>

## O que é deles (não usar)
<imagens, falas, personagem, marca, bordões>

## Como fazemos com o nosso conteúdo
- Motor: <cortes (live nossa) | lemo-opuscar estilo X | reel-por-codigo | Neto Studio>
- Material nosso: <o que precisa>
- 3 ideias de vídeo nesse formato pro canal <canal>: <títulos>
```

## 4. Recrie (se pediram)

Pra formatos de fala amarrada a grafismo (UGC, podcast, entrevista, ranking, "tier list"), o **hypit** é o motor
mais direto: ele lê a referência e reescreve o formato em SVML com o nosso roteiro (skill `hypit`, notas em
`video-do-zero`). O A-roll/B-roll gerado por modelo é pago: combine antes com a pessoa.

Siga a skill `video-do-zero` com a receita como base (ou `cortes-virais` se for corte de live nossa). No fim,
compare o resultado com a referência pela receita, item a item: duração, tempo do gancho, planos/min, palavras/min.
Rode `py cortes.py referencia nova <nome>-nosso "<mp4 nosso>"` + `analisar` e ponha os números lado a lado.

## Responda

O formato em uma frase, os 3 motivos de ter funcionado, onde está a receita e as 3 ideias. Se recriou, o caminho do
vídeo e a comparação.
