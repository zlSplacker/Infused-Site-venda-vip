"""Gera template/pages/index.html (template CentralCart) a partir do vip.html do site.

Uso: python3 tools/build_index.py CAMINHO/vip.html

Pega o hero e o <main> da página VIP, mantém o design e troca preços e botões
fixos por dados dos produtos da CentralCart. Os SVGs e estilos inline viram
classes CSS (tools/compact.py), para o arquivo caber no editor da CentralCart:
os ícones vão para o fim de styles/core.css e os estilos ficam num <style> no
próprio index.html.
"""
import re
import sys
from pathlib import Path

from compact import compact

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "template" / "pages" / "index.html"
CORE_CSS = ROOT / "template" / "styles" / "core.css"
ICONS_MARK = "/* ===== Ícones da página VIP (gerado por tools/build_index.py) ===== */"

# Cargo -> (variável Liquid, texto que precisa aparecer no nome do produto, preço de reserva)
TIERS = {
    "ELITE": ("pkg_elite", "R$ 18,99"),
    "SUPREMO": ("pkg_supremo", "R$ 34,99"),
    "LENDÁRIO": ("pkg_lendario", "R$ 26,90"),
}

HEADER = """<% layout "layouts/layout", page_title: 'VIP' %>
<% comment %>
  Página VIP do InfusedCraft. Gerada por tools/build_index.py a partir do vip.html do site.
  Os produtos são encontrados pelo nome: um produto com "Elite", "Lendário"/"Lendario"
  ou "Supremo" no nome vira o botão de compra do card correspondente.
  O desban não é vendido na loja: o card manda para o Discord.
<% endcomment %>
<% load "packages", limit: 100 %>
<% for p in packages.data %>
  <% assign n = p.name | downcase %>
  <% if n contains 'supremo' %>
    <% unless pkg_supremo %><% assign pkg_supremo = p %><% endunless %>
  <% elsif n contains 'lend' %>
    <% unless pkg_lendario %><% assign pkg_lendario = p %><% endunless %>
  <% elsif n contains 'elite' %>
    <% unless pkg_elite %><% assign pkg_elite = p %><% endunless %>
  <% endif %>
<% endfor %>

"""

FOOTER = """
</div>
"""


def buy_button(match: re.Match) -> str:
    cls, label = match.group(1), match.group(2)
    tier = label.replace("COMPRAR ", "").strip()
    var, _ = TIERS[tier]
    return (
        f'<% if {var} %>'
        f'<button type="button" class="{cls} buy-btn" onclick="Cart.clear(); addToCart({{ packageId: <%= {var}.id %> }}); location.href = \'/checkout\';" style="width: 100%; border: 0; cursor: pointer;">{label}</button>'
        f'<% else %>'
        f'<a class="{cls} buy-btn" href="/search?q={tier.lower()}">{label}</a>'
        f'<% endif %>'
    )


def main(src: Path) -> None:
    html = src.read_text(encoding="utf-8")
    if "<%" in html:
        raise SystemExit("vip.html já contém '<%', o que quebraria o Liquid.")

    hero = re.search(r"<section style=\"padding: 32px 24px 48px;.*?</section>", html, re.S).group(0)
    main_html = re.search(r"<main .*?</main>", html, re.S).group(0)
    body, css = compact(hero + "\n\n" + main_html)

    # Botões "COMPRAR X" -> esvazia o carrinho, põe só esse VIP e vai direto para o checkout
    body, n = re.subn(r'<a href="#comprar" class="([^"]*)">(COMPRAR [^<]+)</a>', buy_button, body)
    assert n == 3, n

    # Preços fixos -> preço do produto (com o valor antigo de reserva)
    for tier, (var, price) in TIERS.items():
        old = f'">{price}</span>'
        assert body.count(old) == 1, (tier, body.count(old))
        body = body.replace(
            old,
            f'"><% if {var} %><%= {var}.pricing.price | format_price %><% else %>{price}<% endif %></span>',
        )

    icons_css, styles_css = css
    OUT.write_text(
        HEADER + "<style>\n" + styles_css + "</style>\n\n<div class=\"infused-vip\">\n" + body + "\n" + FOOTER,
        encoding="utf-8",
    )
    core = CORE_CSS.read_text(encoding="utf-8").split("\n" + ICONS_MARK)[0].rstrip("\n")
    CORE_CSS.write_text(core + "\n\n" + ICONS_MARK + "\n" + icons_css, encoding="utf-8")
    for f in (OUT, CORE_CSS):
        print(f"ok: {f.relative_to(ROOT)} ({f.stat().st_size} bytes)")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
