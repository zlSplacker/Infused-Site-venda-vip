# Template CentralCart do InfusedCraft

Template da loja CentralCart com o design da página VIP do site (`vip.html` do repositório Infused-Site).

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
| DESBAN | `desban` ou `unban` |

O preço mostrado vem do produto. O botão "COMPRAR" coloca o produto no carrinho; o desban abre a página do produto.
Se o produto não existir, aparece o preço antigo e o botão leva para a busca.

## Gerar o ZIP para importar

```bash
python3 tools/build_index.py ../Infused-Site/vip.html   # só se o vip.html do site mudar
cd template && zip -qr ../dist/infused-vip-template.zip . -x '.*'
```

Na CentralCart: Configurações → Template → Importar (ou ⋮ → Importar no template).
