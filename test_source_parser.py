import unittest
from source_parser import parse_sources

class SourceParserTests(unittest.TestCase):
    def test_types_and_duplicates(self):
        data = "# approved sources\nxtream,https://example.invalid,DEMO\nm3u,https://example.invalid/list.m3u\nstalker,https://example.invalid/portal,STB\nm3u,https://example.invalid/list.m3u\n"
        self.assertEqual([s.kind for s in parse_sources(data)], ["xtream", "m3u", "stalker"])

    def test_reject_inline_credentials(self):
        for value in ("xtream,https://u:p@example.invalid,DEMO", "m3u,https://example.invalid/list?password=x", "stalker,https://example.invalid"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                parse_sources(value)

    def test_reject_unknown_type(self):
        with self.assertRaises(ValueError):
            parse_sources("other,https://example.invalid")
