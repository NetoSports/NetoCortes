# O que os 7 guias de referência ensinam (resumo para o Diretor)

Lidos em 2026-11-26 (guias.vibehub.academy, conta do usuário). Resumo próprio; os números são o que os guias
dizem ter conferido em novembro de 2026. Antes de afirmar número ao usuário, confira na fonte oficial.

## Monetização do YouTube (guia 8u4hc, conferido pelo autor em 9/11/2026)

- **Primeiro nível** (Clubes, Super Chat, Shopping; sem anúncio): 500 inscritos + 3 envios em 90 dias + 3.000 h em
  12 meses **ou** 3 milhões de views de Shorts em 90 dias.
- **Receita de anúncios hoje**: 1.000 inscritos + 4.000 h em 12 meses **ou** 10 milhões de views de Shorts em 90 dias.
- **A partir de 1º/02/2027, para quem ainda não está no programa**: 1.000 inscritos + **8.000 h em 365 dias** ou
  **20 milhões** de views de Shorts em 90 dias. Quem já está no programa aceita os termos novos até 31/01/2027.
- Horas assistidas no feed dos Shorts **não** contam nas horas. Short e longo são réguas separadas.
- Canal "ativo" a partir de 02/2027: 1.000 h/ano, ou 1 mi views de Shorts/90 dias, ou 2 longos ou 5 Shorts a cada 90 dias.
- Requisitos extras: 2 etapas na conta Google, telefone confirmado (vídeo > 15 min, miniatura), recursos avançados
  (teste A/B), AdSense criado pelo Studio.

### O que NÃO monetiza (crítico para canal de cortes)
- **Conteúdo reutilizado**: compilação com pouco/nenhum comentário, vídeo baixado sem mudança significativa,
  **reação sem comentário de voz**, leitura de texto alheio. **Nem com permissão do dono.**
- **Conteúdo não original** (nome desde 15/07/2025): produzido em massa, genérico, repetitivo, IA de modelo genérico
  sem perspectiva do criador.
- Persona de IA dando conselho de saúde, finanças, jurídico ou político.
- Portanto, corte de live precisa de **transformação**: narração/comentário próprio, contexto, seleção com tese,
  compilação com narrativa (corte longo com capítulos), gancho e título próprios. Legenda e zoom sozinhos são fracos.

### Declaração de IA (Atributos > Uso de IA = Sim)
Quando o conteúdo realista faz pessoa real dizer/fazer o que não fez, altera filmagem de evento/lugar real, mostra
situação realista que não existiu, ou tem música de IA como foco. Roteiro, título, miniatura, legenda, voz clonada
própria e animação que não parece real **não** precisam.

### Recomendação e métricas
CTR de metade dos canais fica entre 2% e 10%; CTR alto com duração baixa = recomendação menor. Introdução = % que
fica após 30 s. Teste A/B: até 3 títulos/miniaturas, vence quem dá mais tempo de exibição. Cada Short deve puxar um
vídeo longo. Calendário de 90 dias: 1 longo/semana + 3 a 5 Shorts; revisão semanal com 3 decisões (repetir, testar, parar).

## Nicho e concorrentes (guia hyagc)
- 40 nichos faceless com RPM de referência (vidIQ e AIR Media-Tech). Educação/Ciência tem a maior mediana (≈ US$ 10
  RPM, público misto); **esporte fica entre as menores (≈ US$ 1,23 na AIR)**; finanças, seguros, software e direito
  têm CPM alto. Público dos EUA rende 3 a 5x o brasileiro.
- **Outlier score = views do vídeo ÷ mediana do próprio canal** (longos e Shorts separados). ≥ 5 forte; 2 a 5 testar.
  Use mediana, nunca média. Estude canais de 10 a 30 mil inscritos (o tema é que viraliza, não a marca).
- Dos concorrentes, aproveite a **estrutura** (gancho, ritmo, viradas), nunca a frase.
- Imagem de jogo de futebol tem dono e cai no Content ID: prefira quadro tático, dado e ilustração.

## Ferramentas de vídeo do zero
- **Lemo-Opuscar** (guias uhaar e td6qc): plugin/skill, 66 a 101 estilos desenhados em código, voz Kokoro offline
  (pt-BR: pf_dora, pm_alex, pm_santa) ou edge-tts, trilha com instrumentos abertos, efeitos sintetizados, render no
  Chrome + ffmpeg, master -14 LUFS. Pedir **1080x1920** já no pedido (o vertical é outro layout). 30 a 60 s por filme;
  acima de 2 a 3 min o custo de agente explode. No Windows o autor recomenda WSL (Git Bash funciona com ajustes).
  Caminho da pasta do projeto curto (espeak-ng falha acima de ~159 bytes). Filme feito é seu (uso comercial ok).
- **reel-por-codigo** (guia m9ngr, instalada em .claude/skills): reel 9:16 em HTML com **HyperFrames** (HeyGen,
  Apache 2.0), voz Piper/Kokoro/ElevenLabs, biblioteca de cenas própria com prioridade por views, **nota de movimento
  0 a 10** (gancho até 0,5 s, nada parado > 1,2 s, evento a cada 0,4 a 1,2 s) e até 3 rodadas de correção.
- **olho-de-artista** (guia qwcnr, instalada): vocabulário e regras de animação/edição (easing, overshoot 8 a 12%,
  stagger, hold, punch-in 10 a 20% a cada 2 ou 3 cortes, B-roll na hora da fala). Skills oficiais sugeridas no guia:
  greensock/gsap-skills, heygen-com/hyperframes, remotion-dev/skills (não instaladas).
- **raea** (guia 9vpgr): motor que renderiza React/TS na GPU, mais rápido que Remotion/HyperFrames. Não instalado
  (a GPU deste notebook, GeForce 930MX 2 GB, é fraca para ele).
