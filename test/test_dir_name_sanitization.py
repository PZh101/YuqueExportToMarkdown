import json
import os
import tempfile
import unittest
from pathlib import Path

from lake.lake_handle import remove_invalid_characters
from lake.lake_setup import GlobalContext, create_tree_dir


class TestDirectoryNameSanitization(unittest.TestCase):
    def test_remove_invalid_characters_strips_trailing_spaces_and_dots_per_segment(self):
        self.assertEqual(
            remove_invalid_characters("C:\\export\\目录 \\子目录 .\\文档 .md"),
            "C:\\export\\目录\\子目录\\文档 .md",
        )
        self.assertEqual(
            remove_invalid_characters("/tmp/my book /chapter 1 /note"),
            "/tmp/my book/chapter 1/note",
        )
        self.assertEqual(
            remove_invalid_characters("C:\\dir:bad\\a<b>c\\name "),
            "C:\\dirbad\\abc\\name",
        )

    def test_create_tree_dir_with_spaces_and_slashes_in_titles(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            meta_dir = Path(tmpdir) / "meta"
            out_dir = Path(tmpdir) / "output dir"
            meta_dir.mkdir()
            out_dir.mkdir()

            doc_data = {"doc": {"body_draft_asl": "<p>hello</p>"}}
            (meta_dir / "doc1.json").write_text(json.dumps(doc_data), encoding="utf-8")

            ctx = GlobalContext()
            ctx.root_path = str(meta_dir)
            ctx.parent_id_and_child = {}
            ctx.id_and_book = {}
            ctx.root_books = []
            ctx.file_count = 0
            ctx.all_file_count = 0
            ctx.failure_image_download_list = []
            ctx.file_total = 1
            ctx.total = 1
            ctx.download_image = False

            book = {
                "uuid": "u1",
                "title": " 带空格/斜杠的目录 ",
                "url": "doc1",
            }
            parent_path = os.path.join(str(out_dir), " 父目录 ")
            create_tree_dir(ctx, parent_path, book)

            expected_dir = out_dir / "父目录"
            expected_md = expected_dir / "带空格_斜杠的目录.md"
            self.assertTrue(expected_dir.is_dir(), f"Expected sanitized dir {expected_dir}")
            self.assertTrue(expected_md.is_file(), f"Expected sanitized md {expected_md}")
            self.assertIn("hello", expected_md.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
