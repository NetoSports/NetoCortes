# Neto Cortes: estúdio de cortes de lives

Entra uma live (link ou arquivo) e saem os melhores momentos em vertical (Shorts, TikTok, Reels) e horizontal
(YouTube), com gancho, legenda, zoom, pausas cortadas, título, descrição, tags e capa.

## Abrir

Dois cliques no ícone **Neto Cortes** da Área de Trabalho (ou em `Neto Cortes.vbs` nesta pasta). O estúdio liga
escondido, sem janela preta, e abre numa janela própria do Chrome em http://localhost:8765. A primeira tela é o
**Painel** (números do YouTube); a antiga tela inicial virou **Produção**.

- **Reiniciar Neto Cortes** (atalho nesta pasta): desliga e liga de novo. Use depois de atualizar o estúdio.
- **Desligar Neto Cortes**: fecha o servidor.
- Só um estúdio roda por vez: abrir de novo só mostra o que já está aberto.
- Se o estúdio não ligar, rode **Abrir Estudio.bat** pra ver o erro na janela preta.

## O caminho de uma live

1. **Nova live**: cole o link (YouTube, Twitch, Kick), o caminho do arquivo ou envie o vídeo.
   No YouTube, o chat da live vem junto e ajuda a achar os picos.
2. **Transcrever**: neste notebook, uma live de 3 h leva bastante tempo (roda em segundo plano e continua de onde
   parou se fechar).
3. **Achar momentos**: a linha de calor mostra onde o som, o chat e as reações sobem. Clique pra assistir.
4. **Escolher cortes**: pelo Diretor ("Escolher os cortes"), pelo "Sugerir 6 cortes" (automático) ou com
   "Virar corte" em cada momento. Edite gancho, tempos, flash, zoom e selos em "Editar".
5. **Rascunho** (rápido, meia resolução) e **Montar**.
6. **Textos e capas**: título, descrição, tags e hashtags por plataforma, com botão de copiar.

## O Diretor (Claude)

A caixa "Diretor" manda o comando pro Claude Code, que trabalha dentro desta pasta com as skills de
`.claude/skills/` (cortes-virais, ganchos-e-retencao, publicar, corte-longo, tendencias). Ele usa a sua assinatura
do Claude. **Uma vez só**: abra o PowerShell, rode `claude`, digite `/login` e entre. Se o Claude Code não estiver
instalado: `irm https://claude.ai/install.ps1 | iex`.

## Criar do zero

Aba **Criar do zero**, em 3 passos: (1) assunto, canal, formato e duração; (2) como vai ficar: o Diretor
escolhe, um estilo do acervo ou seguir uma referência analisada; (3) pedir. O Diretor escreve o roteiro, mostra
pra você aprovar, grava a voz, anima e renderiza. Os vídeos ficam em `filmes/`.

## Estilos de vídeo (acervo)

Aba **Estilos de vídeo**: ~150 jeitos de fazer vídeo com prévia, busca (entende português: quadro, notícia,
colagem, tipografia, mapa, retrô...) e filtro por grupo. "Usar" leva direto pro Criar do zero com o estilo marcado;
"Ficha" abre as instruções. Fontes: os estilos da casa, os 99 do lemo-opuscar, os formatos do hypit e coleções
abertas do GitHub em `terceiros/acervo/` (bang-motion, motion-graphics-skills, captioncat, agent-video-editor,
motionmaxxing, motion-design-skills, motion-craft e os pacotes iart-ai: TikTok, YouTube, tipografia cinética,
explicativo, dados, B-roll, lower thirds, mapas, conversa de mensagens, anúncio, talking head). Todas MIT ou
Apache-2.0. O índice é `terceiros/acervo/indice.json`; depois de clonar uma coleção nova, adicione ela em
`motor/acervo.py` (GRUPOS) e clique em "Atualizar a lista".

## Biblioteca

Aba **Biblioteca**: todos os vídeos prontos (cortes e do zero), com filtro vertical/horizontal. Clique num vídeo
pra assistir e baixar o vídeo, a legenda `.srt`, as capas e copiar os textos de cada plataforma.

**Melhorar** (embaixo de cada capa): manda a capa pro Nano Banana (Google) arrumar a foto: bordas do recorte, luz e
nitidez, mantendo texto e layout. O primeiro clique mostra o preço (≈ US$ 0,10), o segundo confirma. A capa nova
aparece ao lado com o selo IA, e a original fica. Precisa da `GEMINI_API_KEY` no `.env` com a cobrança ativada no
AI Studio (o plano grátis do Google não gera imagem). O gasto entra na aba Custos.

Motores instalados: **lemo-opuscar** (animação em código, voz offline em português), **reel-por-codigo**
(HyperFrames, reels de tipografia e fotos com nota de movimento), **hypit** (clona o formato de vídeos virais
em série; geração de imagem/vídeo por modelo é paga à parte, o resto roda local) e o **Neto Studio** (F:/NetoStudio, motion 3D).

## Referências (engenharia reversa)

Aba **Referências**: cole o link de um vídeo que funcionou. O estúdio mede ficha, cortes por minuto, fala, gancho
e som e monta as folhas de quadros; a "Análise profunda" (rea-video) diz como cada plano foi produzido. O Diretor
escreve a **receita** (o formato) e recria com o nosso conteúdo. Copia-se o formato, não o vídeo: imagens, fala,
voz e marca do outro criador não entram (direito autoral e "conteúdo reutilizado" no YouTube).

## Tendências

Aba **Tendências**: em alta no Google (por país), YouTube por assunto (por views, no período) e canal concorrente
(outliers: os vídeos que fizeram muito acima da média do canal). Com o vidIQ conectado ao Claude, peça análise ao
Diretor na mesma aba.

## Pelo terminal

Tudo também roda por `py cortes.py` (veja `py cortes.py` sem nada pra lista de comandos).

## Opcional

- `.env` (copie de `.env.exemplo`): voz do gancho no ElevenLabs, modelo de transcrição (`medium` acerta mais e é
  bem mais lento), porta.
- Corte de live de outra pessoa: só com permissão, sempre com crédito e link.

## Skills instaladas (.claude/skills)

Nossas: cortes-virais, ganchos-e-retencao, publicar, corte-longo, tendencias, engenharia-reversa, video-do-zero.
De terceiros: viral-brand-analyst e content-script-writer (Synaptica24/skills-nicho, leem `perfil.md`), rea-video
(JuneYaooo/rea-video, Apache 2.0), lemo-opuscar (lemomo-ai; filmes feitos são seus), reel-por-codigo e
olho-de-artista (dos guias do vibehub), hypit (hypit-ai/hypit, executável em `node_modules`, modelo de projeto em
`modelos/hypit`). Os repositórios ficam em `terceiros/`; programas e modelos em `.programas/`.
Resumo dos 7 guias: `docs/guias-resumo.md`.

## Pastas

`projetos/` (as lives e os cortes), `filmes/` (os vídeos do zero), `referencias/` (as engenharias reversas), `terceiros/acervo/` (coleções de estilos), `canais/` (a cara de cada canal), `tendencias/` (buscas salvas),
`motor/` (o código), `web/` (a página).
