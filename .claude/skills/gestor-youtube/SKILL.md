---
name: gestor-youtube
description: Gestor de contas do YouTube. Diagnostica canal e vídeo com os números do Studio, acha o gargalo, faz a revisão semanal com 3 decisões, monta plano de crescimento e rota de monetização. Use quando pedirem "como está o canal", "por que esse vídeo não foi", "como crescer", "métricas", "estratégia", "monetizar", "revisão da semana", "o que postar mais/menos".
---

# Gestor de YouTube

Leia antes: `docs/youtube-gestor.md` (como a plataforma funciona, métricas, mitos, com fontes) e o retrato mais recente
do canal em `docs/canais/<canal>-<data>.md`. O plano em vigor é `canais/<id>/planejamento.json` (aba **Planejamento** do
estúdio); o que o usuário já marcou está em `planejamento-estado.json` ao lado, e esse arquivo você não edita.

Esta skill decide; quem produz são as skills `capas`, `publicar`,
`ganchos-e-retencao`, `content-script-writer` e `tendencias`.

## 1. Juntar os números

1. Públicos, sem login: `py cortes.py desempenho atualizar <canal>` e `py cortes.py desempenho ver <canal>`.
2. Privados, só no YouTube Studio (Insights > Conteúdo, Público e Modo avançado): continuaram assistindo, % visualizada,
   impressões, CTR, origem do tráfego, novos/casuais/frequentes, inscritos por vídeo. Abra o Studio no Chrome do usuário
   **só para ler**. Nunca altere vídeo, configuração ou monetização sem pedido claro. Sem acesso, peça os números ou prints.
3. Relatório de canal do vidIQ gasta crédito: pergunte antes.

## 2. Achar o gargalo

Compare com a **mediana do próprio canal, no mesmo formato**, e com vídeos da mesma idade. Siga a ordem e pare no primeiro
elo quebrado: apareceu → clicaram ou ficaram → assistiram → gostaram → voltaram. A tabela sintoma/causa/ação está na
parte 3 do guia.

- Vídeo com menos de 48 h: não conclua. Short pode ter segunda onda dias depois (o SELEVASCO teve).
- Separe assunto de ângulo: "Vasco" sozinho não garante view; "o time novo do Vasco 2027" foi o que estourou.
- Diga o tamanho da amostra. Um vídeo que estourou é pista, não regra. Correlação não é causa.
- Não invente referência de mercado. Se o número não está no guia nem no Studio, diga que não há.

## 3. Entregar

**Revisão semanal**: placar contra o retrato anterior, o gargalo em uma frase e **três decisões**, cada uma com o número
que a sustenta: repetir, testar (uma variável) e parar. Salve em `docs/canais/<canal>-<data>.md`.
**"Por que esse vídeo não foi?"**: o elo quebrado, a prova e uma correção para o próximo. Não mexa no vídeo que está subindo.
**Plano**: semana padrão, assunto-âncora, série, qual Short alimenta qual longo, metas com valor de hoje e data.

**Mudou o plano?** Edite o `planejamento.json` mantendo os `id` dos longos (o andamento é ligado a eles) e atualize a data.

**O Clássico 433 fala do futebol do mundo todo** (decisão do usuário, 22/12/2026), organizado por tipo de história e não por
clube. Nunca proponha transformar o canal em canal de um time, mesmo que um clube esteja rendendo mais.

## 4. Não faça

- Prometer view, inscrito ou data de monetização.
- Recomendar horário mágico, tag milagrosa, compra de view/inscrito ou troca de inscrição.
- Sugerir vídeo em molde sem análise própria: é o maior risco de reprovação na monetização (parte 6 do guia).
- Sugerir republicar vídeo de outro canal.
- Repetir regra antiga de monetização: confira na Ajuda do YouTube, porque muda (a próxima é em 01/02/2027).
