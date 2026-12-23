from __future__ import annotations

import html
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Tuple


@dataclass
class Post:
    slug: str
    title: str
    date: str
    tags: List[str] = field(default_factory=list)
    summary: str = ""
    raw_markdown: str = ""
    html_body: str = ""


def parse_frontmatter(content: str) -> Tuple[Dict[str, str], str]:
    normalized = content.replace("\r\n", "\n")
    if not normalized.startswith("---\n"):
        return {}, normalized

    end_idx = normalized.find("\n---\n", 4)
    if end_idx == -1:
        return {}, normalized

    fm_block = normalized[4:end_idx]
    body = normalized[end_idx + 5 :]

    meta: Dict[str, str] = {}
    for line in fm_block.splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        meta[key.strip().lower()] = value.strip().strip('"').strip("'")

    return meta, body


def parse_tags(raw_tags: str) -> List[str]:
    if not raw_tags:
        return []
    cleaned = raw_tags.strip().strip("[]")
    return [t.strip().strip('"').strip("'") for t in cleaned.split(",") if t.strip()]


def _format_inline(text: str) -> str:
    escaped = html.escape(text, quote=False)
    # Satır içi kod: `kod`
    escaped = re.sub(r"`([^`]+)`", r"<code>\1</code>", escaped)
    # Kalın: **metin**
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    # İtalik: *metin*
    escaped = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", escaped)
    # Link: [başlık](https://...) — güvenli şema kontrolü
    def _replace_link(match: re.Match[str]) -> str:
        label = match.group(1)
        url = html.unescape(match.group(2)).strip()
        if url.startswith(("http://", "https://", "/", "#")):
            safe_url = html.escape(url, quote=True)
            return f'<a href="{safe_url}">{label}</a>'
        return match.group(0)

    escaped = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", _replace_link, escaped)
    return escaped


def markdown_to_html(md_text: str) -> str:
    lines = md_text.replace("\r\n", "\n").splitlines()
    out: List[str] = []
    in_code_block = False
    code_lines: List[str] = []
    in_list = False
    paragraph_lines: List[str] = []

    def flush_paragraph() -> None:
        nonlocal paragraph_lines
        if paragraph_lines:
            joined = " ".join(line.strip() for line in paragraph_lines)
            out.append(f"<p>{_format_inline(joined)}</p>")
            paragraph_lines = []

    def close_list() -> None:
        nonlocal in_list
        if in_list:
            out.append("</ul>")
            in_list = False

    for line in lines:
        stripped = line.strip()

        if stripped.startswith("```"):
            flush_paragraph()
            close_list()
            if not in_code_block:
                in_code_block = True
                code_lines = []
            else:
                code_html = html.escape("\n".join(code_lines))
                out.append(f"<pre><code>{code_html}</code></pre>")
                in_code_block = False
            continue

        if in_code_block:
            code_lines.append(line)
            continue

        if not stripped:
            flush_paragraph()
            close_list()
            continue

        heading_match = re.match(r"^(#{1,6})\s+(.+)$", stripped)
        if heading_match:
            flush_paragraph()
            close_list()
            level = len(heading_match.group(1))
            content = _format_inline(heading_match.group(2).strip())
            out.append(f"<h{level}>{content}</h{level}>")
            continue

        if stripped.startswith(("- ", "* ")):
            flush_paragraph()
            if not in_list:
                out.append("<ul>")
                in_list = True
            item_html = _format_inline(stripped[2:].strip())
            out.append(f"  <li>{item_html}</li>")
            continue

        close_list()
        paragraph_lines.append(line)

    if in_code_block:
        code_html = html.escape("\n".join(code_lines))
        out.append(f"<pre><code>{code_html}</code></pre>")

    flush_paragraph()
    close_list()
    return "\n".join(out)


def load_post(md_path: Path) -> Post:
    raw = md_path.read_text(encoding="utf-8")
    meta, body = parse_frontmatter(raw)
    title = meta.get("title") or md_path.stem.replace("-", " ").title()
    date = meta.get("date", "Tarih belirtilmedi")
    tags = parse_tags(meta.get("tags", ""))
    html_body = markdown_to_html(body)

    summary = meta.get("summary", "").strip()
    if not summary:
        plain_lines = [
            ln.strip()
            for ln in body.splitlines()
            if ln.strip() and not ln.strip().startswith(("#", "```", "- ", "* "))
        ]
        summary = plain_lines[0][:160] if plain_lines else ""

    return Post(
        slug=md_path.stem,
        title=title,
        date=date,
        tags=tags,
        summary=summary,
        raw_markdown=body,
        html_body=html_body,
    )