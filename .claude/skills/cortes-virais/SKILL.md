---
name: cortes-virais
description: Escolhe os melhores cortes de uma live a partir da transcrição e dos momentos, e escreve o cortes.json com tempos, gancho, flash, título, zoom e selos. Use quando pedirem "escolhe os cortes", "quais os melhores momentos", "acha os virais", ou ao começar uma live nova.
---

# Escolher os cortes de uma live

## 1. Junte o material

- `projetos/<p>/momentos.json`: os picos (nota, motivos, texto, frase forte, flash sugerido). Se não existir,
  rode `py cortes.py momentos <p> --quantos=15`. Se não tem transcrição, rode `transcrever` antes (avise que demora).
- `projetos/<p>/transcricao.txt`: a live inteira com horários. **Leia por inteiro** (em partes, se for grande).
  Os picos de som pegam grito e risada, mas perdem histórias, opiniões fortes e respostas boas ditas em tom
  normal. Esses você só acha lendo.
- `canais/<canal>/canal.json`: o `nicho` diz pra quem é o corte.
- Pra conferir um trecho com mais precisão: `py cortes.py trecho <p> 1:02:00 1:03:30`.

## 2. O que vira corte

Procure, nesta ordem:

1. **Reação forte com motivo claro**: susto, gol, vitória, derrota, raiva, choro, risada que contagia.
2. **História com começo, meio e fim** em menos de 60 s ("uma vez eu...", "sabe o que aconteceu...").
3. **Opinião polêmica ou frase de efeito** que dá vontade de comentar (comentário alimenta o algoritmo).
4. **Revelação, segredo, número surpreendente** ("ganhei X", "ninguém sabe que...").
5. **Interação**: resposta afiada ao chat, convidado, ligação, briga, zoeira entre pessoas.
6. **Fracasso ou erro engraçado** (fail, bug, mico).

Descarte: momento que depende de algo de 5 minutos antes; piada interna que quem chega não entende; trecho só
de gameplay sem fala nem reação; qualquer coisa que exponha terceiros de forma que dê processo.

Escolha pela força, não pela quantidade: numa live de 3 h costumam sair de 6 a 15 cortes bons.

## 3. Os tempos

- `de`: o início da primeira frase necessária. Comece no meio da ação, não na preparação. Se precisar de contexto,
  o gancho dá.
- `ate`: logo depois do pagamento (a risada, a resposta, a virada). Corte seco.
- Duração do vertical: 20 a 60 s; mire 25 a 45.
- `flash`: 1,5 a 3 s do auge (a frase ou a reação mais forte), que abre o vídeo antes do começo. Precisa estar
  dentro do corte. Use quase sempre. Se o auge é o começo do corte, use `"abertura": "direto"`.
- `remover`: desvios no meio ("pera, deixa eu ver o chat"), em `[["1:02:20", "1:02:24"]]`.
- `zoom`: 1 a 3 instantes de impacto (o grito, a cara, a revelação). Não mais.
- `selos`: informação que o espectador precisa e não está na fala (nome do convidado, placar, contexto).

## 4. Gancho e título

Siga a skill `ganchos-e-retencao`. Em resumo: gancho de 3 a 7 palavras, maiúsculas, uma palavra-chave em `*…*`,
`|` pra quebrar em duas linhas. O título (no alto do vertical) diz o assunto; o gancho cria a curiosidade.

## 5. Escreva o cortes.json

Leia o arquivo atual e **acrescente** (não apague os cortes existentes, principalmente os com `"aprovado": true`).
Nome de cada corte: curto, minúsculas e hífen (`reacao-penalti`). Exemplo:

```json
{"nome": "reacao-penalti", "de": "1:02:10", "ate": "1:02:48", "origem": "diretor",
 "gancho": "ELE NÃO *ACREDITOU*|NO PÊNALTI", "abertura": "flash", "flash": ["1:02:39", "1:02:41.5"],
 "titulo": "A REAÇÃO AO *PÊNALTI*", "zoom": ["1:02:39"],
 "selos": [["1:02:12", "1:02:16", "PALMEIRAS 1 x 1 SANTOS"]]}
```

Corrija nomes que a transcrição errou em `"correcoes": {"palmeras": "PALMEIRAS"}` (no topo do arquivo, vale pra
todos). Se a live tem a câmera do streamer num canto e gameplay, sugira `"enquadrar": "dividido"` com
`"camera": [x, y, largura, altura]` (frações da tela; confira olhando um quadro: `ffmpeg -ss <t> -i <vídeo>
-frames:v 1 quadro.png` e leia a imagem).

## 6. Responda

Uma linha por corte: horário, duração, gancho e por que ele prende. Depois ofereça montar o rascunho do melhor.
