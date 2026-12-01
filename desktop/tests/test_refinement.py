import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from dataclasses import asdict, replace
from unittest.mock import Mock
from aeris.appearance_ui import AppearanceWindow
from aeris.experience import ExperienceHub
from aeris.settings import Appearance, Settings
from aeris.hub import Hub
from types import SimpleNamespace

class RefinementTests(unittest.TestCase):
    def test_roundtrip_schema12(self):
        with TemporaryDirectory() as d:
            p=Path(d)/'settings.json'; s=Settings(p)
            prefs=Appearance(theme='Escuro',favorites=('Search','Capture'),favorites_only=True)
            s.set_appearance(prefs); s.set_capture(True)
            self.assertEqual(Settings(p).appearance,prefs)
            self.assertEqual(json.loads(p.read_text())['schema'],49)
            self.assertTrue(Settings(p).capture_enabled)
    def test_migrate_schema5(self):
        with TemporaryDirectory() as d:
            p=Path(d)/'settings.json'; a=asdict(Appearance(icon_size=44))
            for key in ('theme','favorites','favorites_only'): a.pop(key)
            p.write_text(json.dumps(dict(schema=5,capture_enabled=True,snippets_enabled=False,search_enabled=True,appearance=a)))
            s=Settings(p); self.assertFalse(s.warning); self.assertTrue(s.capture_enabled and s.search_enabled)
            self.assertEqual(s.appearance,Appearance(icon_size=44))
    def test_invalid_preferences(self):
        for kw in ({'theme':'?','favorites':()},{'favorites':('Capture','Capture')},{'favorites':('Inexistente',)},{'favorites':'Search'},{'favorites_only':1}):
            with self.subTest(kw=kw),self.assertRaises(ValueError): Appearance(**kw)
    def test_favorites_filter_does_not_activate(self):
        fake=SimpleNamespace(settings=SimpleNamespace(appearance=Appearance(favorites=('Search','Snippets'),favorites_only=True)),enabled=lambda n:False,workspace_store=None,active_tools=lambda:[('Capture',None),('Search',None)])
        self.assertEqual(Hub.quick_tools(fake),[('Search',None)])
        fake.settings.appearance=Appearance(favorites=('Search',))
        self.assertEqual(Hub.quick_tools(fake),[('Search',None),('Capture',None)])

    def test_appearance_save_preserves_changes_made_in_other_views(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / 'settings.json'
            settings = Settings(path)
            settings.set_capture(True)
            original = Appearance(favorites=('Ideas', 'Vault'))
            settings.set_appearance(original)
            draft = replace(original, opacity=90, favorites=('Ideas', 'Focus'))

            appearance = AppearanceWindow.__new__(AppearanceWindow)
            appearance.initial = original
            appearance.hub = SimpleNamespace(settings=settings, apply_appearance=Mock())
            appearance.window = Mock()
            appearance.values = Mock(return_value=draft)

            settings.set_appearance(replace(original, theme='Claro'))
            library = SimpleNamespace(settings=settings, workspace_changed=Mock(), refresh=Mock())
            ExperienceHub.toggle_favorite(library, 'Calculator')
            appearance.save()

            reloaded = Settings(path)
            self.assertEqual(reloaded.appearance, replace(
                draft, theme='Claro', favorites=('Ideas', 'Calculator', 'Focus')
            ))
            self.assertTrue(reloaded.capture_enabled)
            appearance.hub.apply_appearance.assert_called_once_with()
            appearance.window.destroy.assert_called_once_with()
