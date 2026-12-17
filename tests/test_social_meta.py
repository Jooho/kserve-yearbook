import unittest
from pathlib import Path

from collector.social_meta import public_base_url, stamp_social_meta


class SocialMetaTests(unittest.TestCase):
    def test_pages_urls(self):
        self.assertEqual(public_base_url("Jooho/kserve-yearbook"),
                         "https://jooho.github.io/kserve-yearbook/")
        self.assertEqual(public_base_url("kserve/yearbook"),
                         "https://kserve.github.io/yearbook/")
        self.assertEqual(public_base_url("kserve/kserve.github.io"),
                         "https://kserve.github.io/")
        self.assertEqual(public_base_url("kserve/yearbook", "https://yearbook.example.com"),
                         "https://yearbook.example.com/")

    def test_deployed_metadata(self):
        source = Path("site/index.html").read_text(encoding="utf-8")
        result = stamp_social_meta(source, "kserve/yearbook")
        image = "https://kserve.github.io/yearbook/assets/yearbook-social.jpg"
        self.assertIn(f'property="og:image" content="{image}"', result)
        self.assertIn(f'name="twitter:image" content="{image}"', result)
        self.assertNotIn("__YEARBOOK_BASE_URL__", result)
        self.assertTrue(Path("site/assets/yearbook-social.jpg").is_file())
