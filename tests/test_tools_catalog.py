import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOME = (ROOT / "index.html").read_text(encoding="utf-8")
CATALOG_PATH = ROOT / "tools-accessories" / "index.html"


class ToolsAccessoriesCatalogTests(unittest.TestCase):
    def test_homepage_links_to_top_level_catalog(self):
        self.assertRegex(HOME, r'href="tools-accessories/"')

    def test_catalog_has_searchable_entries_with_four_facts(self):
        html = CATALOG_PATH.read_text(encoding="utf-8")
        cards = re.findall(r'(<article\b[^>]*class="catalog-card"[^>]*>.*?</article>)', html, re.S)
        self.assertGreaterEqual(len(cards), 8)
        for index, card in enumerate(cards, 1):
            with self.subTest(card=index):
                for label in ("What", "Maintainer", "Works", "Access"):
                    self.assertRegex(card, rf"<dt>{label}</dt>")
                self.assertRegex(card, r'href="#ref-\d{2}"')

    def test_customization_filter_has_skins_mod_and_desktop_plugins(self):
        html = CATALOG_PATH.read_text(encoding="utf-8")
        cards = re.findall(r'(<article\b[^>]*class="catalog-card"[^>]*>.*?</article>)', html, re.S)
        customization = [
            card for card in cards
            if re.search(r'data-category="[^"]*\bcustomization\b[^"]*"', card)
        ]
        self.assertEqual(len(customization), 3)
        joined = " ".join(customization)
        for title in ("Skins &amp; Themes", "Hermes Mod", "Desktop UI plugins"):
            self.assertIn(title, joined)
        for card in customization:
            for label in ("What", "Maintainer", "Works", "Access"):
                self.assertRegex(card, rf"<dt>{label}</dt>")
        self.assertIn('data-filter="customization"', html)
        for ref in ("#ref-12", "#ref-13", "#ref-14"):
            self.assertIn(f'href="{ref}"', joined)

    def test_skin_comparison_is_labeled_as_an_illustrative_schematic(self):
        html = CATALOG_PATH.read_text(encoding="utf-8")
        self.assertIn('class="skin-comparison"', html)
        self.assertIn('class="skin-panel skin-default"', html)
        self.assertIn('class="skin-panel skin-ares"', html)
        self.assertIn("not app screenshots", html.lower())
        css = (ROOT / "tools-accessories" / "catalog.css").read_text(encoding="utf-8")
        self.assertRegex(css, r"\.skin-comparison figcaption\{[^}]*font-size:12px")
        self.assertRegex(css, r"\.skin-name\{[^}]*font:700 12px/1\.3 var\(--mono\)")
        self.assertRegex(css, r"\.skin-name\{[^}]*min-height:2\.6em")
        self.assertRegex(css, r"\.skin-footnote\{[^}]*font:12px/1\.4 var\(--mono\)")

    def test_catalog_exposes_search_and_filter_controls(self):
        html = CATALOG_PATH.read_text(encoding="utf-8")
        self.assertRegex(html, r'<input[^>]+id="toolSearch"[^>]+type="search"')
        self.assertIn('data-filter="all"', html)
        self.assertIn('data-filter="plugins"', html)
        self.assertIn('aria-live="polite"', html)
        self.assertIn("function filterCatalog", html)

    def test_catalog_citations_resolve_and_ids_are_unique(self):
        html = CATALOG_PATH.read_text(encoding="utf-8")
        ids = re.findall(r'\bid="([^"]+)"', html)
        self.assertEqual(len(ids), len(set(ids)))
        ref_ids = set(re.findall(r'\bid="(ref-\d{2})"', html))
        cited = set(re.findall(r'href="#(ref-\d{2})"', html))
        self.assertEqual({f"ref-{number:02d}" for number in range(1, 15)}, ref_ids)
        self.assertTrue(cited)
        self.assertLessEqual(cited, ref_ids)

    def test_catalog_local_routes_and_assets_exist(self):
        html = CATALOG_PATH.read_text(encoding="utf-8")
        local_paths = re.findall(r'href="((?!https?://|#)[^"]+)"', html)
        for route in local_paths:
            with self.subTest(route=route):
                target = (CATALOG_PATH.parent / route.split("#", 1)[0]).resolve()
                if route.endswith("/"):
                    target = target / "index.html"
                self.assertTrue(target.is_file(), f"missing local target: {route}")

    def test_mobile_header_keeps_cheatsheets_and_marketplace_shortcuts(self):
        css = (CATALOG_PATH.parent / "catalog.css").read_text(encoding="utf-8")
        self.assertIn(".catalog-nav>a:nth-child(2){display:inline-flex", css)
        self.assertIn("grid-template-columns:repeat(2,minmax(0,1fr))", css)
        self.assertRegex(css, r"\.catalog-nav>a:nth-child\(2\)\{[^}]*min-height:44px")

    def test_catalog_is_discovery_not_an_installer(self):
        html = CATALOG_PATH.read_text(encoding="utf-8").lower()
        self.assertIn("discovery catalog", html)
        self.assertIn("not an installer", html)


if __name__ == "__main__":
    unittest.main()
