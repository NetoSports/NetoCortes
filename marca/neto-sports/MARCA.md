# Identidade visual da NETO SPORTS (loja de camisas) · paleta nova desde 05/12/2026

Vale pra todo vídeo da loja (produto, lançamento, pronta entrega, promoção). Os vídeos do canal O CLÁSSICO 433
continuam com `marca/433` (são marcas diferentes).

Referência: a **2ª paleta** do reel @quanovaai https://www.instagram.com/reel/DgiipFGBZ4b/ (a do gabinete "VANTRO X1"),
regra 60/30/10. HEX lidos nos cartões do vídeo (`marca/paletas/cornflower-fuchsia/paleta-ref/p2a.png`, `p2b.png`, `p2c.png`).
A paleta anterior (Navy Heather / Birch Ivory / Spearmint, 30/11/2026) está inteira em `v1-menta/`: os vídeos
já feitos com ela não mudam.

| Papel | Cor | Hex | RGB | Uso |
|---|---|---|---|---|
| 60% base | Abyss Indigo | `#161A35` | 22, 26, 53 | fundos, cartões, barras de legenda (com transparência) |
| 30% apoio | Silver Lilac | `#C9C6D6` | 201, 198, 214 | texto secundário, placas, fundo claro de produto (camisa sobre lilás) |
| 10% destaque | Lime Laser | `#C8FF1F` | 200, 255, 31 | UMA coisa por tela: preço, "NOVO", "PRONTA ENTREGA", a palavra-chave, o botão/CTA |

Texto principal em off-white `#F5F4FA` sobre índigo, ou índigo sobre lilás. As cores reais das camisas e dos
escudos aparecem como são; a paleta é a moldura, não pinta o produto.

Contraste: lima sobre índigo lê muito bem; **lima sobre lilás não lê**: no fundo claro, o destaque vai numa placa
índigo (texto lima) ou numa placa lima com texto índigo.

Atenção: o Lime Laser é o **mesmo** lima da 433 (`#C8FF1F`) e quase o do 10 E FAIXA. O que separa a loja dos canais
é o índigo (azul-noite, não grafite) com o lilás prateado, o ícone N e o produto em cena.

## Fundo: nunca preto chapado
`tema.js` (objeto `TNS`) desenha, animado: `cetim` (dobras em índigo com luz lilás, padrão), `campo` (cetim + linhas
de campo apagadas), `malha` (cetim + trama de camisa: combina com produto), `lilas` (versão clara, boa pra vitrine de
produto) e `brilhoLima(x, y)` atrás do destaque. Amostras em `amostras/*_limpo_2.jpg` (servem de fundo de capa;
`folha.jpg` mostra todas). Página de teste: `index.html?tipo=...&amostra=1`.

## Logo e ícone
`logo/icone.py` redesenha em vetor o ícone oficial (o "N" de 4 lâminas) e gera, já na paleta nova:
`icone-marfim.png` (N índigo em placa lilás), `icone-navy.png` (N lilás em placa índigo com cetim), `n-*.png` (só o N)
e `logo-empilhado-*.png`. Os nomes dos arquivos ficaram os antigos pra não quebrar quem usa.

## Como usar num filme
Copie `marca/neto-sports/tema.js` pra pasta do filme, `<script src="tema.js"></script>`, `TNS.fundo(g, t, "malha")`
antes da cena, cores em `TNS.COR` (`indigo`, `lilas`, `lima`). Os nomes antigos funcionam como apelidos
(`navy/marfim/menta` e `slate/titanio` da 433): código de um filme anterior pega a paleta nova trocando só o arquivo.
Fotos de produto: recorte sem fundo sobre `lilas` ou `cetim`; camisa branca vai em placa índigo; foto pequena →
`TNS.duotone(img)`.
Legenda: barra índigo translúcida, texto off-white, palavra-chave em lima, filete lima embaixo.
Capa: fundo das amostras + camisa recortada + preço ou "PRONTA ENTREGA" em lima.
