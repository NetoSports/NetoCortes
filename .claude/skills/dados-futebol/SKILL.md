---
name: dados-futebol
description: Dados e ferramentas de futebol do estúdio — perfil, valor de mercado e transferências de jogador (Transfermarkt), jogos/placares/tabela (openfootball), campo desenhado e mapas de chute/passe/calor nas cores da marca (mplsoccer), rastreamento de jogadores e vista de cima a partir de imagem de jogo (roboflow/sports), dados de evento/rastreamento padronizados (kloppy) e coleta de FBref/Understat/ESPN (soccerdata). Use ao pesquisar fatos/números pra um vídeo, montar quadro de dados (433 DADOS), desenhar campo/lance (Telestrator) ou checar valor/transferência de jogador. Boato de transferência: skill transfer-rumor-check.
---

# Dados de futebol no estúdio

Tudo roda no ambiente `.programas/futebol-venv` (Python com mplsoccer, kloppy, soccerdata, supervision e o pacote
`sports` da Roboflow). Repositórios em `terceiros/futebol/`. **Nunca** instale nada disso no C:.

## Atalhos (use primeiro; saída curta)
```
py cortes.py futebol jogador "endrick"            # perfil, valor (histórico) e transferências
py cortes.py futebol rodada [N] [--liga=br.1] [--temporada=2026]
py cortes.py futebol tabela [--liga=br.1] [--temporada=2026] [--ate=N]
py cortes.py futebol campo <saida.png> --marca=433|neto-sports|10-e-faixa [--meio] [--horizontal]
py cortes.py futebol atualizar                    # puxa o football.json e renova o Transfermarkt (>30 dias)
py cortes.py escudo <clube...> --pasta=...        # escudos (football-logos.cc)
```
Pra algo além dos atalhos, escreva um script curto e rode com `.programas/futebol-venv/Scripts/python.exe -I`.

## Fontes, validade e crédito (leia antes de afirmar um número)
| Fonte | O que tem | Validade | Crédito |
|---|---|---|---|
| `terceiros/futebol/transfermarkt-dados/*.csv.gz` (transfermarkt-datasets, CC0) | jogadores, valores de mercado, transferências, jogos, escalações, eventos; inclui Brasileirão (BRA1) e as grandes ligas | foto periódica: data em `data.txt` (hoje 05/09/2026) | "dados: Transfermarkt" |
| `terceiros/futebol/football.json/<temporada>/<liga>.json` (openfootball, CC0) | calendário e placares: br.1 (2026), en.1 en.2 es.1 it.1 de.1 fr.1 pt.1 nl.1 (2026-27) | voluntário e atrasa (Brasileirão 2026 tem placar só até 20/09) | livre |
| soccerdata (FBref, Understat, ESPN, Club Elo, SoFIFA, WhoScored, Sofascore...) | estatística avançada (xG, passes) | ao vivo, mas **raspa sites**: os termos de uso de vários proíbem automação; uso pontual pra conferir, nunca em lote, nunca Sofascore/WhoScored | cite o site de origem |
| kloppy + dados abertos (StatsBomb open data, SkillCorner, Metrica) | eventos e rastreamento de jogos selecionados | jogos históricos | cite o provedor (StatsBomb pede crédito) |

Regra: número que vai pro roteiro precisa de fonte com data no `fontes.md`. Dado velho (foto do Transfermarkt,
placar atrasado do openfootball) não vira "atual": confira numa fonte recente (site oficial, ge.globo, CBF) e diga
a data. Quando nenhuma fonte confirmar, o número sai do roteiro.

## mplsoccer (quadros de campo na marca)
- `Pitch`/`VerticalPitch(pitch_type="statsbomb", pitch_color=<base>, line_color=<apoio>)`; coordenadas 120x80.
- Mapas: `pitch.scatter` (chutes, tamanho = xG), `pitch.arrows`/`pitch.lines` (passes), `pitch.kdeplot`/`heatmap`
  (calor), `pitch.flow`, `Radar` (comparação de jogadores). Destaque (lima/menta) só no elemento principal.
- Exporte PNG transparente ou na cor base e use no `filme.json` como `imagens` (cartão) — ou desenhe a mesma
  geometria no canvas do kit se precisar animar.

## roboflow/sports (imagem real → rastreamento)
- `sports` dá a configuração do campo (`SoccerPitchConfiguration`), anotadores e a transformação de vista
  (`ViewTransformer`) pra levar jogadores da imagem de TV pro campo visto de cima (o "achatar" do Telestrator).
- Detectar jogadores/bola/linhas exige modelos (YOLO via `ultralytics` ou `inference`): instale só quando for usar
  (`.programas/futebol-venv/Scripts/python.exe -m pip install ultralytics`, com `PIP_CACHE_DIR` no F:), e saiba
  que sem placa de vídeo é lento: rode em trechos curtos (os 3 a 6 s do lance).
- Serve pra gerar os pontos `x,y` dos `desenhos` (anel que segue o jogador) em vez de marcar na mão.

## kloppy
`from kloppy import statsbomb, metrica, skillcorner` → carrega eventos/rastreamento num formato só
(`dataset.to_df()`); bom pra reconstituir lances históricos com posições reais em vez de "aproximadas".
