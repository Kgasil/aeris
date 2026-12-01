"""Coverage and localization contract for Desktop tool guides."""
from dataclasses import fields
import unittest

from aeris.registry import load_catalog
from aeris.tool_guides import GUIDES, Guide
from aeris.tool_guides_next import NEXT_TOOL_GUIDES


class ToolGuidesNextTests(unittest.TestCase):
    def test_guides_cover_m06_and_m07_catalog_entries(self):
        categories = {'Communication', 'Intelligence', 'Learning', 'Business', 'Files', 'Security'}
        expected = {module.name for module in load_catalog() if module.category in categories}
        self.assertEqual(len(expected), 30)
        self.assertEqual(set(NEXT_TOOL_GUIDES), expected)
        self.assertTrue(NEXT_TOOL_GUIDES.keys().isdisjoint(GUIDES))

    def test_each_guide_has_all_sections_as_readable_text(self):
        for name, guide in NEXT_TOOL_GUIDES.items():
            with self.subTest(tool=name):
                self.assertIsInstance(guide, Guide)
                for field in fields(Guide):
                    value = getattr(guide, field.name)
                    self.assertTrue(value.strip())
                    self.assertTrue(value.isprintable())

    def test_library_has_detailed_guides_for_every_registered_tool(self):
        from aeris.tool_library_ui import GUIDE_LABELS, GUIDES_BY_LANGUAGE

        expected = {module.name for module in load_catalog()}
        self.assertEqual(set(GUIDES_BY_LANGUAGE), {'Português (Brasil)', 'English', 'Español'})
        self.assertEqual(GUIDE_LABELS.keys(), GUIDES_BY_LANGUAGE.keys())
        for language, guides in GUIDES_BY_LANGUAGE.items():
            self.assertEqual(set(guides), expected, language)
            for name, guide in guides.items():
                with self.subTest(language=language, tool=name):
                    self.assertIsInstance(guide, Guide)
                    for field in fields(guide):
                        text = getattr(guide, field.name)
                        self.assertTrue(text.strip() and text.isprintable())
                        self.assertEqual(len({getattr(group[name], field.name) for group in GUIDES_BY_LANGUAGE.values()}), 3)
