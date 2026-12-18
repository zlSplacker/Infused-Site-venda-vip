# Template CentralCart do InfusedCraft

Template da loja CentralCart (https://infusedcraft.centralcart.ai) com o design da página VIP do site.

- `source/vip.html`: página VIP original do site (no site, `vip.html` agora só redireciona para a loja).

- `template/`: arquivos do template (base SOURCE exportada da CentralCart + design do InfusedCraft).
- `tools/build_index.py`: gera `template/pages/index.html` a partir do `vip.html` do site.
- `tools/compact.py`: transforma os SVGs em PNGs minúsculos e os estilos inline em classes, para o `index.html` caber no editor da CentralCart (o arquivo original tinha 179 KB e era recusado na importação).

## O que mudou em relação à base

| Arquivo | Mudança |
| - | - |
| `pages/index.html` | Página inicial = página VIP do site (cargos, comparação, como ativar, desban, doação) + lista de categorias. |
| `components/navbar.html` | Cabeçalho do site (links para infusedcraft.com.br, Discord), com Entrar e Carrinho da CentralCart. |
| `components/footer.html` | Rodapé do site. |
| `layouts/layout.html` | Cores roxo/dourado do site e fontes Luckiest Guy + Nunito em todas as páginas. |
| `styles/core.css` | Fundo com grade pixelada, estilos dos botões/cards e, no fim, os ícones da página VIP (gerados). |

## Como os produtos são ligados

A página procura os produtos pelo nome (sem diferenciar maiúsculas):

| Card | O nome do produto precisa ter |
| - | - |
| ELITE | `elite` |
| LENDÁRIO | `lend` (Lendário ou Lendario) |
| SUPREMO | `supremo` |

O preço mostrado vem do produto. O botão "COMPRAR" esvazia o carrinho, coloca só aquele VIP e leva direto para o checkout.
O desban não é vendido na loja: o card dele leva para o Discord, onde a staff vende à mão.
Se o produto não existir, aparece o preço antigo e o botão leva para a busca.

## Gerar o ZIP para importar

```bash
python3 tools/build_index.py source/vip.html   # só se a página VIP mudar
cd template && zip -qr ../dist/infused-vip-template.zip . -x '.*'
```

Na CentralCart: Configurações → Template → Importar (ou ⋮ → Importar no template).
