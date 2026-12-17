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
  Os produtos são encontrados pelo nome: um produto com "Elite", "Lendário"/"Lendario",
  "Supremo" ou "Desban" no nome vira o botão de compra do card correspondente.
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
  <% elsif n contains 'desban' or n contains 'unban' %>
    <% unless pkg_desban %><% assign pkg_desban = p %><% endunless %>
  <% endif %>
<% endfor %>

"""

FOOTER = """
<% if categories.size > 0 %>
<section id="loja" style="max-width: 1120px; margin: 0 auto; padding: 0 24px 72px; display: flex; flex-direction: column; gap: 20px;">
<div style="display: flex; flex-direction: column; gap: 6px;"><span style="font-size: 13px; font-weight: 800; letter-spacing: 0.08em; color: #7beff7;">TUDO DA LOJA</span><h2 style="margin: 0; font-family: 'Luckiest Guy', 'Arial Black', sans-serif; font-weight: 400; font-size: 40px; line-height: 44px;">CATEGORIAS</h2></div>
<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 16px;">
<% for category in categories %>
<a class="tier" href="/category/<%= category.slug %>" style="background: #1e1140; border: 3px solid #3b1f6e; border-radius: 8px; padding: 20px; display: flex; align-items: center; gap: 14px; text-decoration: none; box-shadow: 0 6px 0 #0a0618;">
<% if category.image %><img src="<%= category.image %>" alt="" loading="lazy" style="width: 56px; height: 56px; object-fit: cover; border-radius: 4px; flex: none;"><% endif %>
<span style="font-family: 'Luckiest Guy', 'Arial Black', sans-serif; font-size: 22px; line-height: 26px; color: #f7ecff;"><%= category.name %></span>
</a>
<% endfor %>
</div>
</section>
<% endif %>
</div>
"""


def buy_button(match: re.Match) -> str:
    cls, label = match.group(1), match.group(2)
    tier = label.replace("COMPRAR ", "").strip()
    var, _ = TIERS[tier]
    return (
        f'<% if {var} %>'
        f'<button type="button" class="{cls} buy-btn" onclick="addToCart({{ packageId: <%= {var}.id %>, openDrawer: true }})" style="width: 100%; border: 0; cursor: pointer;">{label}</button>'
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

    # Botões "COMPRAR X" -> carrinho da CentralCart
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

    # Desban: preço e link para a página do produto (que tem a verificação)
    old_price = "R$ 300 <span"
    assert body.count(old_price) == 1
    body = body.replace(
        old_price,
        "<% if pkg_desban %><%= pkg_desban.pricing.price | format_price %><% else %>R$ 300<% endif %> <span",
    )
    old_link = '<a href="#" class="'
    assert body.count(old_link) == 1
    body = body.replace(
        old_link,
        '<a href="<% if pkg_desban %>/package/<%= pkg_desban.slug %><% else %>/search?q=desban<% endif %>" class="',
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
