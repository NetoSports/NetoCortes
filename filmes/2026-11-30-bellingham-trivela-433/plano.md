# Plano de cenas (telestrator vertical 1080x1920)

Programa fictício: **"433 ANÁLISE"** (selo amarelo no canto, linha de modo AO VIVO / ANÁLISE / REPLAY).
Cores (as 3 funções do estilo): Real Madrid/bola/traço principal `#FFD400` · PSV `#3FD8FF` · espaço/realce `#FF3B30`
· giz `#F4F1E8` · quadro `#0C1411`.

Campo: meia-cancha do PSV em perspectiva (vista de câmera alta atrás do gol do Real, inclinada), linhas de giz,
grama escura com faixas. Jogadores = pinos com sombra e número; bola com rastro curto.

| Cena | O que acontece | Movimentos do estilo |
|---|---|---|
| 1 gancho | quadro congelado no instante do voleio, anel amarelo no 5, flash + punch, "ELE ENTROU NO INTERVALO" | congela e desenha |
| 2 jogo | cartão do jogo: REAL MADRID 0 – 1 PSV · 32' Perišić (pên.) · Bernabéu · 24/11 | barra de placar |
| 3 troca | placa de substituição: entra 5 BELLINGHAM / sai 14 TCHOUAMÉNI (+ Konaté, Huijsen pequenos) | wipe amarelo |
| 4 empate | barra vira 1 – 1, 50' VALVERDE | virada do placar com flash |
| 5 lance | jogo a 1×: chute do Güler → defesa, chute do Mbappé → defesa, bola sobra; REWIND 0,6 s com ◀◀ | rewind |
| 6 congela ① | anel no Bellingham, seta da sobra até a meia-lua, etiqueta "SOBRA NA ENTRADA DA ÁREA" | anel + seta + etiqueta |
| 7 congela ② | câmera lenta: toque pra cima (arco pontilhado), congela; linha tracejada do chute + régua "≈ 23 m" | linha tracejada = futuro |
| 8 gol | bola com rastro cruzando o goleiro até o canto, rede, placar 2 – 1 com flash e brass | virada do placar |
| 9 citação | cartão preto com aspas, foto do Bellingham (Commons, CC BY, com ano) | |
| 10 dados | quadro de giz: 50' Valverde · 60' Bellingham · 64' 84' Mbappé (75º na UCL) · 87' Vini (passe do Bellingham) | cartão de dados |
| 11 CTA | lance de novo em câmera lenta + "FOI O GOL MAIS BONITO DA RODADA?" | herói em câmera lenta |

Legenda: barra preta com borda amarela, palavra por palavra (tempos do ElevenLabs).
Som: trilha sintetizada (groove ~120 BPM), na congelada a bateria para (stab + timpano + obturador), rabisco de
marcador em cada linha, whoosh no wipe, torcida sintetizada no gol. -14 LUFS.
Render: canvas `window.render(t)` + `core/render/video.mjs` do lemo-opuscar, como no filme do Endrick.
