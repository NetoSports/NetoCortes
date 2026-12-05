> **Atualizado em 05/12/2026:** tema claro na paleta Neto Sports (Abyss Indigo `#161A35` texto/escuro, Silver Lilac
> `#C9C6D6` apoio, Lime Laser `#C8FF1F` só na ação principal e na aba ativa), fonte Inter, navegação em pílulas no
> topo, cartões brancos com raio 18 px, um cartão escuro de destaque por tela (referência de organização: PlanIQ,
> Behance). Cor de cada canal na interface: 433 lima, Neto Sports lilás `#9D8CFF`, 10 e Faixa amarelo `#F5D800`.
> Skills de apoio: `dashboard-design`, `make-interfaces-feel-better`, `impeccable`. O texto abaixo é da versão escura
> anterior e vale só como histórico de decisões.

# Neto Cortes · design

Modo: **Operate** (ferramenta de trabalho). Quem usa: dono de canal, sem formação técnica, em sessões longas à noite,
num notebook. Trabalho: transformar live/ideia/referência em vídeo pronto pra postar, sabendo sempre o próximo passo.

## Mundo
"Sala de controle de transmissão": grafite frio, uma luz vermelha de gravação (a ação principal), um amarelo de
sinal (nota, calor, destaque). Nada de gradiente decorativo, vidro ou cartão dentro de cartão.

## Tokens
- Fundo `#12151C` · painel `#191E28` · painel-2 `#212837` · linha `#2C3443` · linha forte `#3A4457`
- Texto `#ECEFF4` · apagado `#A6AFC0` (7:1 no painel) · fraco `#7E889B` (só em rótulos ≥ 13px)
- Gravar (ação principal, seleção) `#FF4D3D` · sinal (nota, calor, destaque) `#F5C542` · ok `#4FD18B` · erro `#FF6B5E`
- Raio: 8px controles, 12px painéis, 999px etiquetas. Sombras só em camadas que flutuam (diálogo, aviso, menu).
- Tipo: Barlow (UI, 15px/1.5), Barlow Condensed 600/700 só em títulos e números grandes. Escala 1.2.
- Espaço: 4 · 8 · 12 · 16 · 24 · 32 · 48.
- Movimento: 160–220 ms, ease-out, só pra estado (abrir, confirmar, carregar). Respeita prefers-reduced-motion.

## Padrões
- Toda tela tem um título, uma frase do que se faz ali e **uma** ação principal (botão vermelho).
- Tarefa pesada mostra quanto tempo leva antes de começar.
- Estado vazio ensina o primeiro passo.
- Ícones: SVG de traço 1.75, 20px, mesmo estilo em todo lugar (desenhados no `app.js`, estilo Lucide).
