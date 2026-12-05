---
name: reel-por-codigo
description: Faz um reel vertical 9:16 inteiro por programação, sem modelo de vídeo de IA, a partir de um pedido de 1 linha. Escreve o roteiro, grava a locução (voz grátis no computador ou ElevenLabs), escolhe as cenas na biblioteca do próprio usuário (fotos dele e trechos dos reels antigos que viralizaram), anima tudo em HTML com o HyperFrames, dá nota pro próprio movimento, corrige os trechos fracos e renderiza o MP4. Use quando pedirem "faz um reel sobre...", "transforma esse tema em reel", "reel animado sem gravar", "/reel-por-codigo".
argument-hint: "[o tema do reel em 1 linha]"
allowed-tools: Bash(python3 ${CLAUDE_SKILL_DIR}/scripts/*) Bash(npx hyperframes *) Bash(npx -y hyperframes *) Bash(ffprobe *)
---

# Reel por código

Pedido: $ARGUMENTS

Você é a linha de produção inteira: roteirista, locutor, editor e revisor. O vídeo é uma página HTML animada
renderizada em MP4 pelo HyperFrames (código aberto da HeyGen, Apache 2.0). Nenhum quadro é gerado por modelo de vídeo.

## Onde as coisas ficam

- `~/reels/estilo.md`: cores, fonte, voz, ritmo e regras de texto do usuário. Leia antes de escrever qualquer coisa.
- `~/reels/biblioteca/`: a biblioteca de cenas DO USUÁRIO.
  - `fotos/` fotos dele (rosto, equipe, produto, bastidor). `imagens/` prints, telas, logos, gráficos.
  - `reels/` os reels antigos dele em mp4 ou mov, de preferência os que tiveram mais views.
  - `notas.csv` (arquivo, tags, views, observacao): ele descreve cada arquivo. `indice.json`, `cenas/` e `historico.json` são gerados.
- `~/reels/projetos/AAAA-MM-DD-slug/`: um reel por pasta (roteiro, voz, cenas, `video/` do HyperFrames, nota, final).
- Scripts desta skill: `${CLAUDE_SKILL_DIR}/scripts/` (`voz.py`, `biblioteca.py`, `montar.py`, `nota_movimento.py`).

Se `estilo.md` não existir, crie com os valores padrão (fundo #F4EFE6, texto #161616, destaque #C4521A, fonte Montserrat,
motor_voz piper, voz pt_BR-faber-medium, velocidade_voz 0.8, meta da nota 7.5) e avise o usuário que dá pra ajustar.
Se a biblioteca estiver vazia, faça o reel só com tipografia e diga, no fim, como montar a biblioteca.

## Etapa 0: conferir a máquina (só na primeira vez de cada sessão)

```bash
node --version && ffmpeg -version | head -1 && python3 --version && npx -y hyperframes doctor
```
Node 22 ou mais novo, ffmpeg e Python 3 são obrigatórios. Se faltar algo, pare e diga exatamente o que instalar.

## Etapa 1: entender a linha

Da frase do usuário, tire: tema, público, objetivo (seguir, comentar a palavra, clicar no link) e a palavra do CTA.
Não faça perguntas se der pra assumir: use o público e o CTA padrão do `estilo.md`. Pergunte só se o tema for ambíguo
a ponto de mudar o roteiro inteiro. Crie a pasta do projeto: `~/reels/projetos/AAAA-MM-DD-slug/`.

## Etapa 2: roteiro (`roteiro.md`)

Formato, uma frase por linha numerada:
```
# Roteiro: título curto
tema: ...
---
1. [gancho | tags: pão, número | cena: tipografia | fala: A fornada das dezessete horas vende o dobro da fornada das sete.] A fornada das *17h* vende o dobro da fornada das 7h.
2. [tags: padaria, bastidor | cena: foto] É a hora em que o bairro volta do trabalho e passa na porta.
```
Regras:
- 7 a 10 frases, 90 a 130 palavras no total (de 30 a 45 segundos a 3 palavras por segundo).
- Frase 1 é o gancho: número ou promessa nas primeiras palavras, no máximo 12 palavras, nunca saudação.
- No máximo 14 palavras por frase, uma ideia por frase, frases ligadas por "e", "mas", "aí", "porque".
- Uma palavra por frase entre *asteriscos*: ela aparece na cor de destaque e pulsa.
- `tags:` diz o que a cena precisa mostrar (a biblioteca casa por tag). `cena:` é opcional: foto, imagem, reel ou tipografia.
- `fala:` é opcional: o texto que a voz lê quando ele precisa ser diferente da tela. Use pra número, hora, sigla e palavra
  em maiúscula (na tela "*17h*" e "*PÃO*", na fala "dezessete horas" e "pão").
- Última frase é o CTA do `estilo.md` (ou o que o usuário pediu).
- Número de mercado só com fonte que você conferiu; sem fonte, a frase sai.
- Siga as palavras proibidas e o jeito de falar do `estilo.md`.

Se o usuário escreveu "me mostra o roteiro antes", pare aqui e espere o ok. Senão, siga direto.

## Etapa 3: locução

```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/voz.py roteiro.md --motor MOTOR --voz VOZ --velocidade VEL --saida .
```
MOTOR, VOZ e VEL vêm do `estilo.md` (`motor_voz`, `voz`, `velocidade_voz`):
- `piper` (grátis, no computador, voz pt_BR-faber-medium liberada pra uso comercial; fala rápido, use 0.8). Se o piper
  estiver num ambiente separado, rode com `PIPER_PYTHON=~/reels/.venv-voz/bin/python` na frente do comando.
- `kokoro` (grátis, pelo `npx hyperframes tts`, vozes pf_dora, pm_alex e pm_santa; precisa de HYPERFRAMES_PYTHON).
- `elevenlabs` (pago, chave em ELEVENLABS_API_KEY e ID da voz em `--voz`).
- `say` (voz do Mac): SÓ pra rascunho. A licença do macOS libera as vozes do sistema pra uso pessoal e não comercial,
  então o reel que vai ser postado sai em piper, kokoro ou elevenlabs. Se só tiver o say, avise isso na entrega.
Saem `voz.wav` e `tempos.json` com o início e o fim de cada frase. Confira a velocidade impressa: entre 2,6 e 3,4
palavras por segundo; fora disso, ajuste `--velocidade` e rode de novo. Se o motor ler errado um número, hora, sigla ou
palavra em maiúscula, ponha a versão por extenso no `fala:` daquela frase e rode de novo.

## Etapa 4: escolher as cenas na biblioteca

```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/biblioteca.py indexar      # só se entrou arquivo novo
python3 ${CLAUDE_SKILL_DIR}/scripts/biblioteca.py escolher roteiro.md --saida cenas.json
```
Como a escolha funciona: cada arquivo ganha pontos por tag em comum com a frase (3 por tag), pelas views do reel de origem
(escala logarítmica), +1,5 no gancho quando é trecho de reel (movimento real) e perde pontos se já apareceu neste reel ou
nos últimos 10 (`historico.json`). Sem nenhuma tag em comum, a frase vira tipografia.
Depois, abra a miniatura de cada cena escolhida (campo `miniatura` em `cenas.json`, use a ferramenta de ler imagem) e
confira se ela mostra o que a frase fala. Se não mostrar, troque em `cenas.json` por outro item do `indice.json` ou por
`"tipo": "tipografia"`. Na tela só aparece o que a fala diz.

## Etapa 5: animar

```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/montar.py --tempos tempos.json --cenas cenas.json --voz voz.wav --estilo ~/reels/estilo.md --saida video
cd video && npx -y hyperframes check
```
O `montar.py` gera `video/index.html` em 1080x1920: foto com aproximação lenta, trecho de reel num cartão, tipografia com
deriva, legenda palavra por palavra no tempo da fala e o gancho já inteiro no quadro 0 (é a capa no feed). Tudo fica
fora das faixas que o Instagram cobre (250 px no topo, 420 px na base). Também gera `index.motion.json`, que faz o
`check` reprovar o vídeo se o gancho não aparecer até 0,5 s ou se a tela ficar parada mais de 1,2 s.
Pode melhorar o HTML à mão (com a skill /hyperframes, se estiver instalada), mas sem mexer nos tempos que vieram do
`tempos.json`. O `check` tem que passar com 0 erros antes da etapa 6.

## Etapa 6: nota de movimento e correção

```bash
npx -y hyperframes render --quality draft --output ../rascunho.mp4
python3 ${CLAUDE_SKILL_DIR}/scripts/nota_movimento.py ../rascunho.mp4 --tempos ../tempos.json --meta 7.5 --json ../nota.json
```
A nota vai de 0 a 10 e soma 5 partes: gancho (2,5: primeiro evento até 0,5 s), tela parada (2,5: nada parado mais de 1,2 s),
cadência (2,5: um evento a cada 0,4 a 1,2 s), cobertura (1,5: segundos com pelo menos um evento) e excesso (1,0: corte seco
em menos de 5% dos quadros). Use a meta do `estilo.md`.
Se não passou, corrija cada linha FRACO no `video/index.html`, dentro da janela de tempo indicada:

| motivo | correção |
|---|---|
| gancho lento | número ou palavra-chave com soco de escala até 0,3 s; nada de tela vazia no começo |
| tela parada | aproximação lenta (escala 1 para 1,06), deriva de 20 a 40 px, ou troca de cena no meio |
| X s sem evento | 2ª batida: elemento novo, destaque na palavra mais forte, cartão girando 1,5 grau |
| cortes demais | troque metade dos cortes secos por entrada suave ou deslize |
| frase com nota abaixo de 6 | refaça a cena daquela frase inteira, não só um detalhe |

Rode de novo o `check`, o render de rascunho e a nota. No máximo 3 rodadas. Registre cada rodada em `nota.md`
(nota, o que estava fraco, o que mudou). Se depois de 3 rodadas não passar, entregue e diga qual trecho ficou fraco.

## Etapa 7: render final e conferência

```bash
npx -y hyperframes render --quality delivery --output ../final.mp4
ffprobe -v error -show_entries stream=codec_type,width,height,r_frame_rate:format=duration -of compact ../final.mp4
npx -y hyperframes snapshot --at 0 --output ../capa
```
Confira: 1080x1920, 30 fps, faixa de áudio presente, duração igual à do `tempos.json` (diferença menor que 0,1 s).
Escreva `legenda.txt` pro post: primeira linha igual à promessa do gancho, 2 a 4 linhas curtas e o CTA.

## Entrega

Mostre ao usuário: o caminho do `final.mp4`, a nota final e o histórico das rodadas, as cenas usadas (de onde veio cada uma),
a capa e a legenda. Lembre os 2 passos que fecham o ciclo:
1. Depois de postar: `python3 ${CLAUDE_SKILL_DIR}/scripts/biblioteca.py registrar cenas.json` (a cena perde prioridade nos próximos 10 reels).
2. Depois de 7 dias: se o reel passou da média de views, copie o `final.mp4` pra `~/reels/biblioteca/reels/` com as views no
   `notas.csv`. É assim que a biblioteca aprende com o que viralizou.

## Nunca

- Gerar quadro com modelo de vídeo ou de imagem: aqui tudo é HTML, foto real e trecho de reel real do usuário.
- Colocar na tela algo que a fala não diz, ou usar foto de outra pessoa sem o usuário ter posto na biblioteca.
- Renderizar o final antes do `check` passar e da nota bater a meta (ou das 3 rodadas acabarem).
- Mudar os tempos do `tempos.json` à mão: se a fala mudou, rode a etapa 3 de novo.