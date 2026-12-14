"""Offline tests for the local desktop panel helpers."""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "panel"))

import app as panel_app


class PanelLibraryTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.folder = Path(self.tmp.name)
        (self.folder / "song-one.mp3").write_bytes(b"fake-audio")
        (self.folder / "song-two.flac").write_bytes(b"fake-audio")
        (self.folder / "notes.txt").write_text("not audio", encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_list_library_only_audio(self):
        tracks = panel_app.list_library([self.folder])
        self.assertEqual([t["name"] for t in tracks], ["song-one.mp3", "song-two.flac"])

    def test_list_library_missing_folder(self):
        self.assertEqual(panel_app.list_library([self.folder / "missing"]), [])

    def test_resolve_media_file(self):
        found = panel_app.resolve_media_file([self.folder], "song-one.mp3")
        self.assertEqual(found, self.folder / "song-one.mp3")

    def test_resolve_media_blocks_traversal_and_non_audio(self):
        self.assertIsNone(panel_app.resolve_media_file([self.folder], "../notes.txt"))
        self.assertIsNone(panel_app.resolve_media_file([self.folder], "notes.txt"))
        self.assertIsNone(panel_app.resolve_media_file([self.folder], "missing.mp3"))


if __name__ == "__main__":
    unittest.main()
