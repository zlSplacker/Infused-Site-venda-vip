"""Gera template/pages/terms.html (página /terms da loja) a partir de source/termos.txt.

Uso: python3 tools/build_terms.py

Regras do texto: a primeira linha é o título; "1. TÍTULO EM MAIÚSCULAS" vira seção;
"6.1. Rótulo: texto" vira item numerado; "- Rótulo: texto" vira item de lista; o resto é parágrafo.
O nome e o CPF do responsável ficam como [RESPONSÁVEL] (o repositório é público):
eles entram só no ZIP, por tools/make_zip.py.
"""
import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "source" / "termos.txt"
OUT = ROOT / "template" / "pages" / "terms.html"

LINKS = [
    (r"infusedcraft\.com\.br/regras\.html", "https://infusedcraft.com.br/regras.html"),
    (r"discord\.gg/uXsRmfbweR", "https://discord.gg/uXsRmfbweR"),
]


def inline(text: str) -> str:
    t = html.escape(text, quote=False)
    for pat, url in LINKS:
        t = re.sub(pat, lambda m: f'<a href="{url}" target="_blank" rel="noopener">{m.group(0)}</a>', t)
    t = re.sub(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", lambda m: f'<a href="mailto:{m.group(0)}">{m.group(0)}</a>', t)
    return t


def labeled(text: str) -> str:
    """'Rótulo: resto' -> rótulo em negrito."""
    m = re.match(r"([^:]{1,40}):\s(.*)", text)
    if not m:
        return inline(text)
    return f"<strong>{inline(m.group(1))}:</strong> {inline(m.group(2))}"


def body(lines: list[str]) -> str:
    out, ul = [], False
    for line in lines:
        line = line.strip()
        is_li = line.startswith("- ")
        if ul and not is_li:
            out.append("</ul>")
            ul = False
        if not line:
            continue
        if re.match(r"^\d+\. [A-ZÁÉÍÓÚÂÊÔÃÕÇ0-9 ()/,–-]+$", line):
            out.append(f"<h2>{inline(line)}</h2>")
        elif m := re.match(r"^(\d+\.\d+\.)\s(.*)", line):
            out.append(f'<p class="sub"><span class="num">{m.group(1)}</span> {labeled(m.group(2))}</p>')
        elif is_li:
            if not ul:
                out.append("<ul>")
                ul = True
            out.append(f"<li>{labeled(line[2:])}</li>")
        else:
            out.append(f"<p>{inline(line)}</p>")
    if ul:
        out.append("</ul>")
    return "\n".join(out)


def main() -> None:
    lines = SRC.read_text(encoding="utf-8").splitlines()
    title = lines[0].strip()
    assert "[RESPONSÁVEL]" in SRC.read_text(encoding="utf-8"), "source/termos.txt precisa ter [RESPONSÁVEL]"
    page = f"""<% layout "layouts/layout", page_title: 'Termos de uso' %>
<% comment %>
  Termos de uso da loja. Gerado por tools/build_terms.py a partir de source/termos.txt.
  O marcador do responsável é trocado pelo nome e CPF do dono só no ZIP (tools/make_zip.py).
<% endcomment %>
<style>
.infused-terms {{ background: #1e1140; border: 3px solid #3b1f6e; border-radius: 8px; padding: 32px; box-shadow: 0 6px 0 #0a0618; color: #c4b2e6; font-size: 15px; line-height: 24px; }}
.infused-terms h2 {{ margin: 28px 0 10px; font-family: 'Luckiest Guy', 'Arial Black', sans-serif; font-weight: 400; font-size: 22px; line-height: 28px; letter-spacing: 0.02em; color: #ffd83a; text-shadow: 0 3px 0 #1f0838; }}
.infused-terms h2:first-child {{ margin-top: 0; }}
.infused-terms p {{ margin: 0 0 10px; }}
.infused-terms p.sub {{ padding-left: 14px; border-left: 3px solid #3b1f6e; }}
.infused-terms .num {{ font-weight: 800; color: #f7ecff; }}
.infused-terms strong {{ color: #f7ecff; font-weight: 800; }}
.infused-terms ul {{ margin: 0 0 12px; padding-left: 20px; list-style: square; }}
.infused-terms li {{ margin-bottom: 6px; }}
.infused-terms li::marker {{ color: #7dd63c; }}
.infused-terms a {{ color: #e3a6ff; font-weight: 700; text-decoration: underline; text-underline-offset: 3px; }}
@media (max-width: 640px) {{ .infused-terms {{ padding: 20px; }} }}
</style>

<section style="max-width: 880px; margin: 0 auto; padding: 48px 24px 72px; width: 100%;">
  <div style="text-align: center; margin-bottom: 28px; display: flex; flex-direction: column; gap: 8px;">
    <span style="font-size: 13px; font-weight: 800; letter-spacing: 0.08em; color: #7beff7;">LEIA ANTES DE COMPRAR</span>
    <h1 style="margin: 0; font-family: 'Luckiest Guy', 'Arial Black', sans-serif; font-weight: 400; font-size: clamp(30px, 6vw, 46px); line-height: 1.1; color: #f7ecff; text-shadow: 0 4px 0 #1f0838;">{inline(title)}</h1>
  </div>
  <article class="infused-terms">
{body(lines[1:])}
  </article>
</section>
"""
    OUT.write_text(page, encoding="utf-8")
    print(f"ok: {OUT.relative_to(ROOT)} ({OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
