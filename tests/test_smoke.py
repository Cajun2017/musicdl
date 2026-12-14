"""Offline smoke tests for musicdl.

These tests intentionally avoid network access: they only verify that the
package imports, its metadata is well formed, the default music sources are
registered, and the CLI entry point responds to --help / --version.
"""

import re
import unittest

from click.testing import CliRunner

import musicdl
from musicdl.modules import MusicClientBuilder, SongInfo
from musicdl.musicdl import DEFAULT_MUSIC_SOURCES, MusicClientCMD


class PackageMetadataTest(unittest.TestCase):
    def test_title_and_version(self):
        self.assertEqual(musicdl.__title__, "musicdl")
        self.assertRegex(musicdl.__version__, re.compile(r"^\d+\.\d+\.\d+$"))

    def test_default_sources_are_registered(self):
        registered = MusicClientBuilder.REGISTERED_MODULES
        self.assertTrue(DEFAULT_MUSIC_SOURCES)
        for source in DEFAULT_MUSIC_SOURCES:
            self.assertIn(source, registered)

    def test_song_info_defaults(self):
        song = SongInfo(song_name="Example", singers="Example Artist")
        self.assertEqual(song.song_name, "Example")
        self.assertEqual(song.singers, "Example Artist")
        self.assertEqual(song.raw_data, {})
        self.assertEqual(song.protocol, "HTTP")


class CliTest(unittest.TestCase):
    def setUp(self):
        self.runner = CliRunner()

    def test_cli_help(self):
        result = self.runner.invoke(MusicClientCMD, ["--help"])
        self.assertEqual(result.exit_code, 0, result.output)
        self.assertIn("--keyword", result.output)
        self.assertIn("--music-sources", result.output)

    def test_cli_version(self):
        result = self.runner.invoke(MusicClientCMD, ["--version"])
        self.assertEqual(result.exit_code, 0, result.output)
        self.assertIn(musicdl.__version__, result.output)


if __name__ == "__main__":
    unittest.main()
