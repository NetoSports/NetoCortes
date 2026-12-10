---
name: ganchos-e-retencao
description: Escreve e melhora os ganchos (os 2 primeiros segundos), os títulos e a edição de retenção dos cortes. Use quando pedirem "melhora os ganchos", "o vídeo não segura", "deixa mais viral", ou depois de escolher os cortes.
---

# Ganchos e retenção

O algoritmo de vídeo curto mede, antes de tudo, quantos passam do primeiro segundo e quantos assistem até o fim
(e de novo). Gancho é o que segura no segundo 1; edição é o que segura no resto.

## O gancho (texto na tela, 3 a 7 palavras)

Formatos que funcionam com corte de live:

| Formato | Exemplo |
|---|---|
| Reação sem o motivo | `ELE NÃO *ACREDITOU*` · `O CHAT *EXPLODIU*` |
| Promessa do final | `ESPERA O *FINAL*` (só se o final paga mesmo) |
| Número ou fato | `PERDEU *R$ 40 MIL*|EM 10 SEGUNDOS` |
| Opinião forte | `ESSE TIME *NÃO* É GRANDE` (a frase é do streamer, com aspas na descrição) |
| Pergunta | `QUEM *ERROU* AQUI?` (puxa comentário) |
| Conflito | `ELE *PERDEU A PACIÊNCIA*|COM O CHAT` |
| Identificação | `TODO *PALMEIRENSE*|EM 2024` |

Regras:
- Fala a língua do nicho e dá pra ler em 1 segundo. Uma palavra-chave em `*…*` (fica na cor do canal).
- Combina com o `flash`: o gancho diz o que, o flash mostra a cara. Juntos geram a pergunta "por quê?".
- Nunca entrega o desfecho. Nunca mente.
- Evite palavrão e termos que tiram anúncio ("morte", "arma", drogas) no gancho e no título.

## Canal 433: os 4 ganchos e os primeiros 30 s (`marca/433/MARCA.md`, seção "Roteiro, título e publicação")
Vídeo narrado da 433 abre com um destes quatro (até 15 s), escrito pra esse vídeo, nunca um molde pronto:
1. **Crença derrubada**: "todo mundo diz X; os números dizem Y".
2. **Antes x agora**: "em março era o último; hoje é o terceiro".
3. **Cena com hora e lugar**: o lance, o vestiário, a coletiva, com quando e onde.
4. **O que está em jogo**: o título, a vaga, o dinheiro, o emprego de alguém.
Até 30 s: **promessa em lista** ("neste vídeo: A, B e a pergunta C") e um **laço aberto** que só fecha no fim.
Fale com o torcedor do time pelo menos uma vez ("se você é vascaíno..."). Cada capítulo puxa o próximo, e o fim é
uma **pergunta de dois lados** para os comentários. Logo depois do gancho vem a fala do pedido de inscrição (abertura padrão).

## Abertura

- `"abertura": "flash"` (padrão): 1,5 a 3 s do auge, piscar, e o corte começa. O melhor pra reação.
- `"abertura": "direto"`: quando a primeira frase já é o gancho. O texto fica 2,8 s por cima.
- `"abertura": "quadro"`: quadro parado com o gancho (e narração, se `narrar` e a chave do ElevenLabs).
  Bom pra história; mais fraco pra reação.

## Edição de retenção (já automática; você só ajusta)

- Pausas acima de 0,6 s saem sozinhas (`tirar_pausas`). Desvios saem com `remover`.
- Zoom (`zoom`) no instante do pico, 1 a 3 por corte. Selo (`selos`) pra dar contexto sem parar o vídeo.
- Título no alto (vertical): o assunto em 2 a 5 palavras. Ele fica o vídeo todo; o gancho some depois da abertura.
- Fim: o corte termina no pagamento. Chamada pra se inscrever fica por cima nos últimos 2,6 s (`"chamada":
  "sobreposta"`); cartão no fim (`"cartao"`) só pro horizontal.
- Legenda: `destaque` (padrão), `palavra` (uma por vez, mais energia, bom pra reação rápida), `caixa`, `classica`
  (frase inteira, bom pro horizontal longo).

## Como revisar um corte pronto

`py cortes.py quadros <p> <corte>` e leia a folha (o JPG em `saida/`). Confira: o gancho legível no primeiro
quadro, nada importante embaixo da legenda, rosto não cortado no `cheio`/`dividido`, o título não cobre a cara.

## Responda

Para cada corte: o gancho antigo, o novo e em uma frase por que é melhor.
