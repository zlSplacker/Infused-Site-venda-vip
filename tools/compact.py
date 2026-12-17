"""Deixa o HTML da página VIP pequeno o bastante para o editor da CentralCart.

- Cada SVG pixelado vira um PNG minúsculo (data URI) numa classe CSS `icN`.
  Os itens encantados (brilho animado) ganham a classe `ench`, que refaz o
  brilho com CSS usando o próprio contorno do item como máscara.
- Cada `style="..."` repetido vira uma classe `xN`.

Devolve o HTML compacto e o CSS: (ícones, estilos).
"""
import base64
import io
import re

from PIL import Image

RECT = re.compile(r"M(\d+) (\d+)h(\d+)v(\d+)h-\d+z")
PATH = re.compile(r'<path fill="([^"]+)"(?: fill-opacity="([^"]+)")? d="([^"]*)"></path>')


def _hex(c: str):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


def _png(img: Image.Image) -> str:
    buf = io.BytesIO()
    img.save(buf, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def _paint(img, d, color):
    for x, y, w, h in RECT.findall(d):
        x, y, w, h = map(int, (x, y, w, h))
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                img.putpixel((xx, yy), color)


def _svg_css(svg: str, cls: str) -> tuple[str, bool]:
    w, h = re.search(r'<svg[^>]* width="(\d+)" height="(\d+)"', svg).groups()
    vw, vh = map(int, re.search(r'viewBox="0 0 (\d+) (\d+)"', svg).groups())
    base = Image.new("RGBA", (vw, vh), (0, 0, 0, 0))
    mask = None
    for fill, opacity, d in PATH.findall(svg):
        if fill.startswith("url("):
            mask = mask or Image.new("RGBA", (vw, vh), (0, 0, 0, 0))
            _paint(mask, d, (255, 255, 255, 255))
        elif opacity:
            continue  # véu roxo do encantamento: refeito no CSS (.ench::before)
        else:
            _paint(base, d, _hex(fill))
    css = f".{cls}{{width:{w}px;height:{h}px;background-image:url({_png(base)})"
    if mask is not None:
        css += f";--m:url({_png(mask)})"
    return css + "}", mask is not None


ICON_BASE_CSS = """
.ic{display:block;flex:none;background-size:100% 100%;background-repeat:no-repeat;image-rendering:pixelated}
.ench{position:relative}
.ench::before,.ench::after{content:"";position:absolute;inset:0;-webkit-mask:var(--m) 0 0/100% 100% no-repeat;mask:var(--m) 0 0/100% 100% no-repeat;pointer-events:none}
.ench::before{background:rgba(155,77,255,.22)}
.ench::after{background:repeating-linear-gradient(135deg,rgba(180,92,255,0) 0 10px,rgba(233,184,255,.85) 14px,rgba(180,92,255,0) 18px 28px);animation:ench-glint 2.4s linear infinite}
@keyframes ench-glint{from{background-position:0 0}to{background-position:19.8px 19.8px}}
""".strip()


def compact(html: str) -> tuple[str, tuple[str, str]]:
    css = [ICON_BASE_CSS]
    style_css: list[str] = []

    icons: dict[str, str] = {}

    def svg_repl(m: re.Match) -> str:
        svg = m.group(0)
        if svg not in icons:
            cls = f"ic{len(icons) + 1}"
            rule, ench = _svg_css(svg, cls)
            css.append(rule)
            icons[svg] = cls + (" ench" if ench else "")
        return f'<i aria-hidden="true" class="ic {icons[svg]}"></i>'

    html = re.sub(r"<svg.*?</svg>", svg_repl, html, flags=re.S)

    styles: dict[str, str] = {}

    def style_repl(m: re.Match) -> str:
        style = m.group(1).strip().rstrip(";")
        if style not in styles:
            styles[style] = f"x{len(styles) + 1}"
            style_css.append(f".{styles[style]}{{{style}}}")
        return f'class="{styles[style]}"'

    html = re.sub(r'style="([^"<>%]*)"', style_repl, html)

    # Junta class="a" ... class="xN" no mesmo elemento (ex.: class="tier")
    html = re.sub(r'class="([^"]+)"( [^<>]*?)class="(x\d+)"', r'class="\1 \3"\2', html)
    assert not re.search(r'<[a-z][^<>]*class="[^"]*"[^<>]*class="', html), "class duplicado"

    return html, ("\n".join(css) + "\n", "\n".join(style_css) + "\n")
