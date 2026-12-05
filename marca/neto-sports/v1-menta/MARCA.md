# Identidade visual da NETO SPORTS (loja de camisas) · padrão desde 30/11/2026

Vale pra todo vídeo da loja (produto, lançamento, pronta entrega, promoção). Os vídeos do canal O CLÁSSICO 433
continuam com `marca/433` (são marcas diferentes).

Referência: a 1ª paleta do reel @quanovaai (https://www.instagram.com/reel/DgGSHmyC_h1/), regra 60/30/10.

| Papel | Cor | Hex | Uso |
|---|---|---|---|
| 60% base | Navy Heather | `#2A3346` | fundos, cartões, barras de legenda (com transparência) |
| 30% apoio | Birch Ivory | `#E9E2D3` | texto secundário, placas, fundo claro de produto (camisa sobre marfim) |
| 10% destaque | Spearmint Neon | `#1FE6A0` | UMA coisa por tela: preço, "NOVO", "PRONTA ENTREGA", a palavra-chave, o botão/CTA |

Texto principal em off-white `#F7F4EE` sobre navy, ou navy sobre marfim. As cores reais das camisas e dos
escudos aparecem como são; a paleta é a moldura, não pinta o produto.

## Fundo: nunca preto chapado
`tema.js` (objeto `TNS`) desenha, animado: `cetim` (dobras em navy, padrão), `campo` (cetim + linhas de campo
apagadas), `malha` (cetim + trama de camisa: combina com produto), `marfim` (versão clara, boa pra vitrine de
produto) e `brilhoMenta(x, y)` atrás do destaque. Amostras em `marca/neto-sports/amostras/*_limpo_2.jpg`
(servem de fundo de capa). Página de teste: `marca/neto-sports/index.html?tipo=...&amostra=1`.

## Como usar num filme
Copie `marca/neto-sports/tema.js` pra pasta do filme, `<script src="tema.js"></script>`, `TNS.fundo(g, t, "malha")`
antes da cena, cores em `TNS.COR` (`navy`, `marfim`, `menta`). Código copiado de um filme da 433 funciona trocando
só o arquivo e `T433` por `TNS` (os nomes `slate/titanio/lima` são apelidos das cores da loja).
Fotos de produto: recorte sem fundo (rembg) sobre `marfim` ou `cetim`; foto pequena → `TNS.duotone(img)`.
Legenda: barra navy translúcida, texto off-white, palavra-chave em menta, filete menta embaixo.
Capa: fundo das amostras + camisa recortada + preço ou "PRONTA ENTREGA" em menta.
