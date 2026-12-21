---
name: publicar
description: Escreve título, descrição, tags, hashtags e texto da capa de cada corte por plataforma (YouTube Shorts, TikTok, Reels, YouTube) e confere direitos e monetização. Use quando pedirem "textos pra postar", "título e tags", "descrição", "hashtags", "capa".
---

# Publicação

## 1. Base

Rode `py cortes.py publicar <p>`: ele cria `publicacao/<corte>.json` (plano B, `"origem": "automatico"`) e as
capas (`<corte>-capa-vertical.jpg` e `-horizontal.jpg`). Depois **reescreva cada .json** com critério e troque
`origem` para `"diretor"`. O estúdio mostra e deixa a pessoa copiar e editar.

Formato do arquivo (mantenha as chaves):

```json
{
  "youtube-shorts": {"titulo": "...", "descricao": "..."},
  "tiktok": {"legenda": "..."},
  "reels": {"legenda": "..."},
  "youtube": {"titulo": "...", "descricao": "...", "tags": "tag1, tag2, ..."},
  "origem": "diretor"
}
```

Se quiser outra frase na capa, ponha `"texto_capa": "FRASE *DESTAQUE*"` no corte (cortes.json) e rode
`py cortes.py publicar <p> <corte>` de novo.

## 2. Por plataforma

**YouTube Shorts**: título até ~60 caracteres visíveis, com a palavra que as pessoas buscam (nome do streamer,
time, jogo) no começo. `#shorts` no fim do título ou da descrição. Descrição: 1 a 2 linhas, crédito, 3 hashtags.

**TikTok**: legenda curta que puxa comentário (pergunta ou opinião), 3 a 5 hashtags (2 amplas do nicho + 2 a 3
específicas). Nada de 20 hashtags.

**Reels**: primeira linha é o gancho (é o que aparece). Crédito. 3 a 5 hashtags no fim.

**YouTube (horizontal/longo)**: título com busca + curiosidade, até 70 caracteres. Descrição: 2 linhas de resumo
com as palavras-chave, os capítulos (`saida/<corte>-capitulos.txt` no corte longo), o crédito com link, link pro
canal. Tags: até 500 caracteres, da mais específica pra mais ampla, com variações de grafia do nome.

## 2b. SEO que puxa inscrito (padrão desde 01/12/2026)
- **Pesquise antes** com o vidIQ (`vidiq_keyword_research`, `country: BR`) o nome do craque, do convidado e do time.
  A palavra mais buscada abre o título. Nome ambíguo ganha qualificador na descrição (ex.: "Jeffinho, atacante
  ex-Botafogo", porque "jeffinho" também é cantor de pagode).
- **Título**: teste 2 ou 3 no `vidiq_score_title` (`type: short`) e fique com a maior nota (anote em
  `"nota_titulo_vidiq"`). O formato "X revela como é Y por trás das câmeras" e a frase entre aspas pontuam bem.
- **Descrição** (nessa ordem):
  1. Os primeiros 150 caracteres (aparecem na busca): a pergunta/assunto com as palavras-chave e quem fala.
  2. Uma frase com o que o vídeo entrega (a fala principal entre aspas).
  3. Bloco fixo do canal: o que o canal entrega e "Inscreva-se e ative o sininho: @arroba".
  4. Crédito: canal e link do vídeo original.
  5. Três hashtags (as três aparecem acima do título): craque, convidado, time.
- **Tags**: 15 a 20, da mais específica à mais ampla, com as variações da pesquisa (nome completo, só sobrenome,
  "X man city", "X lyon"), convidado, time, programa de origem, "podcast de futebol", "cortes de futebol" e o canal.
  No Shorts também preencha (Studio no computador).
- **Legenda**: suba `saida/<corte>-youtube.srt` (o montar gera junto com o vídeo). É o texto falado com pontuação e
  nomes certos: ajuda a busca e a acessibilidade. Pra sair certo, escreva os valores de `correcoes` com maiúsculas
  normais ("Cherki", "panelinha"); a legenda queimada no vídeo continua em caixa alta.
- Exemplo completo: `projetos/charla-jeffinho-cherki/publicacao/*.json`.

## 2c. Canal 433: checklist antes de publicar (`marca/433/MARCA.md`, seção "Roteiro, título e publicação")
Vale por cima do 2b quando o canal é a 433:
- **Título do longo sem hashtag nenhuma** (nunca `#shorts`): time ou jogador no começo, 1 ou 2 palavras em CAIXA
  ALTA (REAL, CONTA, DETALHE, ERROU), promessa ou pergunta, até ~70 caracteres. `#shorts` só no vertical, opcional.
- **Descrição do longo**: 1ª linha = o gancho com o termo de busca; "Neste vídeo:" com 3 tópicos; capítulos; fontes
  com data; créditos ("Fonte dos escudos: football-logos.cc"); no máximo 3 hashtags no fim.
- **Tags: 8 a 12**, da mais específica à mais ampla, com variações de busca. Nunca "youtube shorts", "433",
  "<time> ao vivo", "<time> tv" nem a mesma tag com outra caixa.
- **Shorts ligado ao longo**: o Shorts sai antes ou junto e aponta o longo em "Vídeo relacionado"; o comentário
  fixado do longo cita o Shorts.
- **vidIQ obrigatório (desde 21/12/2026), maior nota**: `py cortes.py vidiq palavra` (termo de busca), `vidiq titulos`
  + `vidiq nota-titulo` (título), `vidiq nota-capa` (cada capa, refeita pelos comentários até parar de subir).
  Fica o título e a capa de maior nota que respeitam o checklist; título que erra o fato ou entrega o mistério vai
  pra `vidiq descartar` com o motivo. Tudo em `<pasta>/vidiq.json`; o `publicacao` cobra. 5 créditos por nota.
  Vídeo de mistério ("Quem é?"): o nome do jogador ou do clube fica só nas tags; título, descrição e capa usam o
  termo sem o nome ("atacante", "mercado da bola").
- O `py cortes.py publicar` confere sozinho: tira hashtag do título do longo e limpa as tags; o resto vira aviso.
- **Filmes (vídeo do zero):** no fim rode `py cortes.py publicacao filmes/<pasta>`. Ele confere o `publicacao.md` e o
  `publicacao.json` pelo checklist acima, nos dois formatos (seções "## Títulos / ## Descrição / ## Tags" ou
  "## YouTube" com **Título:**/**Descrição:**/**Tags:**). `--consertar` tira hashtag do título do longo, limpa as tags,
  deixa até 3 hashtags no fim e um `#shorts` só; "Neste vídeo:", capítulos e fontes você escreve. O `filme tudo` já roda isso.

## 3. Crédito e direitos (sempre)

- Corte de live de terceiro: "Corte da live de <autor>: <link>" em todas as plataformas. O autor e o link estão no
  `projeto.json` (`autor_original`, `link`, `link_autor`).
- Se o projeto não diz que há permissão do criador, lembre a pessoa uma vez, sem sermão.
- Música de fundo da live (com direitos autorais) pode gerar reivindicação: avise se o corte tem música alta.

## 4. Monetização (YouTube)

- Requisitos do Programa de Parcerias mudam; confira em https://support.google.com/youtube/answer/72851 antes de
  afirmar números.
- Canal de cortes só monetiza com **conteúdo transformado**: seleção, gancho e título próprios, legenda, edição,
  contexto, compilação com narrativa (corte longo com capítulos). Repostar a live crua, sem nada, é "conteúdo
  reutilizado".
- Shorts dão alcance; vídeo horizontal médio/longo dá a maior parte da receita. Todo bom Short deve apontar pro
  corte longo do mesmo assunto (descrição ou comentário fixado).
- Anúncio cai com palavrão no início e no título, violência explícita e temas sensíveis: use `"bipar": true`.

## 5. Responda

Uma linha por corte com o título do Shorts. Diga onde estão as capas.
