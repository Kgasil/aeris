"""M01 focused native shell verification; synthetic inputs, no network/device access."""
import subprocess
import sys
import tempfile
import tkinter as tk
import unittest
from pathlib import Path
from unittest.mock import patch
from aeris.redesign3 import RedesignHub, TOKENS, NAV_WIDTH, RAIL_WIDTH
from aeris.settings import Settings
from aeris.theme import PALETTES


class ShellEntryPointTests(unittest.TestCase):
    def test_full_redesign_self_test_through_launcher(self):
        entry = Path(__file__).resolve().parents[1] / 'main.py'
        run = subprocess.run(
            [sys.executable, str(entry), '--self-test-redesign-3'],
            capture_output=True,
            timeout=45,
            text=True,
            encoding='utf-8',
            errors='replace',
        )
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertNotIn('Exception in Tkinter callback', run.stderr)
        self.assertNotIn('invalid command name', run.stderr)


class ShellTests(unittest.TestCase):
    def setUp(self):
        self.old={k:dict(v) for k,v in PALETTES.items()}
        self.tmp=tempfile.TemporaryDirectory()
        self.root=tk.Tk()
        self.h=RedesignHub(self.root,Settings(Path(self.tmp.name)/"settings.json"))
        self.root.geometry("1200x760+10+10")
        self.root.update()
    def tearDown(self):
        self.root.destroy()
        for k,v in self.old.items(): PALETTES[k].clear(); PALETTES[k].update(v)
        self.tmp.cleanup()
    def test_registry_and_home(self):
        self.assertEqual(len(self.h.modules),50)
        self.assertEqual({m.id for m in self.h.modules},set(range(1,51)))
        self.assertEqual(self.h.view,"home")
        self.assertTrue(self.h.home.winfo_ismapped())
        self.assertEqual(len(self.h.tile_cards),6)
    def test_real_sidebar_collapse(self):
        before=self.h.home.winfo_width()
        self.h.toggle_sidebar();self.root.update()
        self.assertEqual(self.h.sidebar.winfo_width(),RAIL_WIDTH)
        self.assertGreater(self.h.home.winfo_width(),before+100)
        self.assertFalse(self.h.r3_name.winfo_ismapped())
        self.assertTrue(all(b.cget("text")=="" for b,_,_ in self.h.r3_nav.values()))
        self.h.toggle_sidebar();self.root.update()
        self.assertEqual(self.h.sidebar.winfo_width(),NAV_WIDTH)
        self.assertTrue(self.h.r3_name.winfo_ismapped())
    def test_theme_and_draft(self):
        self.h.home_input.insert("1.0","Rascunho fictício")
        self.h.toggle_theme();self.root.update()
        self.assertEqual(self.h.settings.appearance.theme,"Claro")
        self.assertEqual(self.h.home_input.get("1.0","end-1c"),"Rascunho fictício")
        self.assertEqual(self.root.cget("bg").lower(),TOKENS["Claro"]["bg"])
        self.h.toggle_theme();self.root.update()
        self.assertEqual(self.h.settings.appearance.theme,"Escuro")
    def test_draft_handoff_no_automatic_send(self):
        self.h.home_input.insert("1.0","Exemplo de pergunta")
        with patch.object(self.h.conversation,"send") as send:
            self.h.open_chat_draft();self.root.update()
            send.assert_not_called()
        self.assertEqual(self.h.view,"chat")
        self.assertEqual(self.h.conversation.input.get("1.0","end-1c"),"Exemplo de pergunta")
        self.assertEqual(self.h.home_input.get("1.0","end-1c"),"")
    def test_routes_and_resize(self):
        for route in ("chat","screen","notes","meeting","catalog","home"):
            self.h.dispatch(route);self.root.update()
            self.assertEqual(self.h.view,route)
        self.root.geometry("900x620");self.root.update()
        self.assertEqual(self.h._columns,2)
        self.h.toggle_sidebar();self.root.update()
        self.assertEqual(self.h._columns,3)
        self.assertFalse(self.h.conversation.voice.active)
        self.assertFalse(self.h.conversation.vision.active)
    def test_library_launches_real_tool_and_preserves_list_view(self):
        self.assertIsNone(self.h.library)
        self.h.dispatch("catalog"); self.root.update()
        self.assertTrue(self.h.library.winfo_ismapped())
        self.assertEqual(len(self.h.library.visible),50)
        self.assertFalse(self.h.catalog.winfo_ismapped())
        self.h.library.query.set("calculadora")
        self.h.library.open_buttons["Calculator"].invoke(); self.root.update()
        self.assertTrue(self.h.alive(self.h.calculator_window))
        self.assertIn("Calculator",self.h.recent_tools)
        self.h.library.query.set("")
        self.h.open_library_tool("Hub")
        self.assertEqual(self.h.recent_tools[0],"Hub")
        self.h.navigate("catalog")
        self.h.show_catalog_list(); self.root.update()
        self.assertTrue(self.h.catalog.winfo_ismapped())
        self.assertFalse(self.h.library.winfo_ismapped())
        self.h.focus_catalog(); self.root.update()
        self.assertTrue(self.h.library.winfo_ismapped())

    def test_tiles_use_existing_dispatch(self):
        with patch.object(self.h,"open_friendly") as open_tool:
            self.h.dispatch("tasks");open_tool.assert_called_once_with("Checklist")
        with patch.object(self.h,"open_privacy") as privacy:
            self.h.dispatch("privacy");privacy.assert_called_once()
        with patch.object(self.h,"open_permissions") as permissions:
            self.h.dispatch("permissions");permissions.assert_called_once()

if __name__=="__main__": unittest.main()
