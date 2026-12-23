from __future__ import annotations

import html
from pathlib import Path
from typing import List

from generator.parser import Post, load_post


BASE_CSS = """
body { font-family: system-ui, -apple-system, sans-serif; max-width: 780px; margin: 40px auto; padding: 0 18px; line-height: 1.65; color: #1f2937; }
header.site-header { border-bottom: 1px solid #e5e7eb; padding-bottom: 16px; margin-bottom: 28px; }
header.site-header a { text-decoration: none; color: #111827; font-weight: 700; font-size: 1.25rem; }
article.post-card { border: 1px solid #e5e7eb; border-radius: 8px; padding: 16px 20px; margin-bottom: 16px; }
.meta { color: #6b7280; font-size: 0.9rem; margin-bottom: 8px; }
.tag { display: inline-block; background: #f3f4f6; color: #374151; padding: 2px 8px; border-radius: 999px; font-size: 0.8rem; margin-right: 6px; }
pre { background: #111827; color: #f9fafb; padding: 14px; border-radius: 8px; overflow-x: auto; }
code { background: #f3f4f6; padding: 2px 5px; border-radius: 4px; font-size: 0.92em; }
pre code { background: none; padding: 0; color: inherit; }
""".strip()


def _wrap_page(title: str, site_title: str, body_html: str, back_link: bool = False) -> str:
    safe_title = html.escape(title)
    safe_site = html.escape(site_title)
    nav_back = '<p><a href="index.html">← Tüm Yazılar</a></p>' if back_link else ""
    return f"""<!DOCTYPE html>
<html lang="tr">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{safe_title} | {safe_site}</title>
  <style>{BASE_CSS}</style>
</head>
<body>
  <header class="site-header">
    <a href="index.html">{safe_site}</a>
  </header>
  {nav_back}
  <main>
{body_html}
  </main>
</body>
</html>
"""


def build_site(posts_dir: Path, output_dir: Path, site_title: str = "Teknik Notlar") -> List[Path]:
    if not posts_dir.exists() or not posts_dir.is_dir():
        raise FileNotFoundError(f"Yazı klasörü bulunamadı: {posts_dir}")

    md_files = sorted(posts_dir.glob("*.md"))
    posts: List[Post] = [load_post(p) for p in md_files]
    posts.sort(key=lambda p: p.date, reverse=True)

    output_dir.mkdir(parents=True, exist_ok=True)
    generated: List[Path] = []

    for post in posts:
        tags_html = "".join(f'<span class="tag">{html.escape(t)}</span>' for t in post.tags)
        article_html = f"""  <article>
    <h1>{html.escape(post.title)}</h1>
    <div class="meta">{html.escape(post.date)} {tags_html}</div>
    {post.html_body}
  </article>"""
        post_path = output_dir / f"{post.slug}.html"
        post_path.write_text(
            _wrap_page(post.title, site_title, article_html, back_link=True),
            encoding="utf-8",
        )
        generated.append(post_path)

    cards: List[str] = []
    for post in posts:
        tags_html = "".join(f'<span class="tag">{html.escape(t)}</span>' for t in post.tags)
        summary_html = f"<p>{html.escape(post.summary)}</p>" if post.summary else ""
        cards.append(
            f"""  <article class="post-card">
    <h2><a href="{html.escape(post.slug)}.html">{html.escape(post.title)}</a></h2>
    <div class="meta">{html.escape(post.date)} {tags_html}</div>
    {summary_html}
  </article>"""
        )

    index_body = "\n".join(cards) if cards else "<p>Henüz yayınlanmış yazı yok.</p>"
    index_path = output_dir / "index.html"
    index_path.write_text(
        _wrap_page("Ana Sayfa", site_title, index_body, back_link=False),
        encoding="utf-8",
    )
    generated.append(index_path)
    return generated

def render_markdown_file(
    md_path: Path,
    output_dir: Path = Path("dist"),
    site_title: str = "Teknik Notlar",
) -> Path:
    if not md_path.exists() or not md_path.is_file():
        raise FileNotFoundError(f"Markdown dosyası bulunamadı: {md_path}")

    post = load_post(md_path)
    output_dir.mkdir(parents=True, exist_ok=True)

    tags_html = "".join(f'<span class="tag">{html.escape(t)}</span>' for t in post.tags)
    article_html = f"""  <article>
    <h1>{html.escape(post.title)}</h1>
    <div class="meta">{html.escape(post.date)} {tags_html}</div>
    {post.html_body}
  </article>"""

    out_file = output_dir / f"{post.slug}.html"
    out_file.write_text(
        _wrap_page(post.title, site_title, article_html, back_link=False),
        encoding="utf-8",
    )
    return out_file