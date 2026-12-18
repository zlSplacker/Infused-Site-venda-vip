"""Gera dist/infused-vip-template.zip a partir de template/.

Uso: python3 tools/make_zip.py "NOME, CPF: 000.000.000-00"

O texto passado entra no lugar de [RESPONSÁVEL] na página de termos, só dentro do ZIP:
o repositório é público, então o nome e o CPF do dono nunca vão para o git.
Sem o argumento, o ZIP sai com [RESPONSÁVEL] (e o script avisa).
"""
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "template"
OUT = ROOT / "dist" / "infused-vip-template.zip"
MARK = "[RESPONSÁVEL]"


def main() -> None:
    responsavel = sys.argv[1].strip() if len(sys.argv) > 1 else ""
    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(tmp) / "template"
        shutil.copytree(TEMPLATE, copy, ignore=shutil.ignore_patterns(".*"))
        terms = copy / "pages" / "terms.html"
        text = terms.read_text(encoding="utf-8")
        if responsavel:
            assert MARK in text, "terms.html sem [RESPONSÁVEL]"
            terms.write_text(text.replace(MARK, responsavel), encoding="utf-8")
        else:
            print("aviso: sem nome/CPF, a página de termos sai com [RESPONSÁVEL]")
        OUT.parent.mkdir(exist_ok=True)
        OUT.unlink(missing_ok=True)
        with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
            for f in sorted(copy.rglob("*")):
                if f.is_file():
                    z.write(f, f.relative_to(copy).as_posix())
    print(f"ok: {OUT.relative_to(ROOT)} ({OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
