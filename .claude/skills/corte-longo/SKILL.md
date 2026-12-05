---
name: corte-longo
description: Monta um vídeo horizontal de 8 a 15 minutos com o melhor de uma live (compilado em capítulos) para o YouTube, a peça que mais gera receita. Use quando pedirem "vídeo longo", "melhores momentos da live", "compilado", "vídeo pro YouTube".
---

# Corte longo (compilado com capítulos)

## Estrutura

1. **Abertura (0 a 30 s)**: `flash` com o auge mais forte do vídeo inteiro e o gancho do vídeo. Nada de vinheta.
2. **Capítulos de 45 s a 3 min**, cada um um momento completo (contexto curto, o momento, a reação). Ordem: o
   segundo melhor primeiro (segura quem chegou), o melhor perto de 2/3 do vídeo, um forte no fim.
3. **Uma linha narrativa**: "a live em que ele perdeu tudo", "as 10 maiores reações", "a noite do título". O
   título do vídeo promete essa linha; os capítulos cumprem.

## No cortes.json

Um corte com `trechos` no lugar de `de`/`ate`, cada trecho com o nome do capítulo (vira selo na tela e a lista de
capítulos):

```json
{"nome": "melhores-momentos-final", "formato": "horizontal", "origem": "diretor",
 "trechos": [["0:12:40", "0:14:05", "A provocação"], ["1:02:10", "1:04:30", "O pênalti"], ["2:40:00", "2:42:10", "A comemoração"]],
 "gancho": "A NOITE MAIS *INSANA*|DA LIVE", "abertura": "flash", "flash": ["1:02:39", "1:02:42"],
 "legenda": "classica", "chamada": "cartao"}
```

- `tirar_pausas` vale aqui também (deixa o ritmo bom). Se o momento precisa respirar, `"tirar_pausas": false` no
  corte.
- Os trechos podem estar em qualquer ordem da live; o vídeo segue a ordem da lista.
- Duração alvo: 8 a 15 minutos (acima de 8 min o YouTube permite anúncio no meio).

## Montar e entregar

- Primeiro o rascunho: `py cortes.py montar <p> <nome> --rascunho` (rápido) e diga a duração.
- Depois o final (em segundo plano; pode levar 10 a 30 min neste notebook).
- O arquivo `saida/<nome>-capitulos.txt` vai pra descrição (skill `publicar`).
