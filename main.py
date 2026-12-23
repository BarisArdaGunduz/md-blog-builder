from __future__ import annotations

import argparse
import sys
from pathlib import Path

from generator.builder import build_site


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Markdown dosyalarından statik HTML blog sayfaları üreten CLI aracı."
    )
    parser.add_argument(
        "-i",
        "--input",
        type=Path,
        default=Path("posts"),
        help="Kaynak .md dosyalarının bulunduğu klasör (varsayılan: posts)",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=Path("dist"),
        help="Üretilen HTML dosyalarının yazılacağı klasör (varsayılan: dist)",
    )
    parser.add_argument(
        "--title",
        type=str,
        default="Teknik Notlar",
        help="Site başlığı",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        files = build_site(posts_dir=args.input, output_dir=args.output, site_title=args.title)
    except FileNotFoundError as exc:
        print(f"Hata: {exc}", file=sys.stderr)
        return 1

    print(f"{len(files)} HTML dosyası üretildi -> {args.output.resolve()}")
    for f in files:
        print(f"  - {f.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())