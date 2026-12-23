import tempfile
import unittest
from pathlib import Path

from generator.builder import build_site


class TestBlogBuilder(unittest.TestCase):
    def test_builds_post_and_index(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            posts_dir = tmp_path / "posts"
            out_dir = tmp_path / "dist"
            posts_dir.mkdir()

            (posts_dir / "ornek.md").write_text(
                "---\ntitle: Örnek Yazı\ndate: 2026-12-14\ntags: python, cli\n---\n\n**Kalın** metin.\n",
                encoding="utf-8",
            )

            build_site(posts_dir=posts_dir, output_dir=out_dir, site_title="Test Blog")

            index_html = (out_dir / "index.html").read_text(encoding="utf-8")
            post_html = (out_dir / "ornek.html").read_text(encoding="utf-8")

            self.assertIn("Örnek Yazı", index_html)
            self.assertIn("ornek.html", index_html)
            self.assertIn("<strong>Kalın</strong> metin.", post_html)


if __name__ == "__main__":
    unittest.main()