"""M01 focused native shell verification; synthetic inputs, no network/device access."""
import subprocess
import sys
import tempfile
import tkinter as tk
import unittest
from pathlib import Path
from tkinter import ttk
from unittest.mock import patch
from aeris.redesign3 import HOME_EDITOR_WIDTH, RedesignHub, TOKENS, NAV_WIDTH, RAIL_WIDTH, shell_layout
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

    def test_layout_breakpoints_follow_the_approved_shell(self):
        self.assertEqual(shell_layout(901,False),(238,3,34,30))
        self.assertEqual(shell_layout(901,True),(74,3,34,30))
        self.assertEqual(shell_layout(900,False),(74,2,20,24))
        self.assertEqual(shell_layout(581,True),(74,2,20,24))
        self.assertEqual(shell_layout(580,False),(54,1,12,18))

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
        self.assertFalse(self.h.r3_name.winfo_manager())
        self.assertTrue(all(b.cget("text")=="" for b,_,_ in self.h.r3_nav.values()))
        self.h.toggle_sidebar();self.root.update()
        self.assertEqual(self.h.sidebar.winfo_width(),NAV_WIDTH)
        self.assertTrue(self.h.r3_name.winfo_ismapped())
        self.assertTrue(self.h.r3_name.winfo_manager())
    def test_theme_and_draft(self):
        self.h.home_input.insert("1.0","Rascunho fictício")
        self.h.toggle_theme();self.root.update()
        self.assertEqual(self.h.settings.appearance.theme,"Claro")
        self.assertEqual(self.h.home_input.get("1.0","end-1c"),"Rascunho fictício")
        self.assertEqual(self.root.cget("bg").lower(),TOKENS["Claro"]["bg"])
        self.assertEqual(self.h.home_composer.itemcget(self.h.home_composer.shape,"fill"),TOKENS["Claro"]["surface"])
        self.h.toggle_theme();self.root.update()
        self.assertEqual(self.h.settings.appearance.theme,"Escuro")
    def test_appearance_theme_samples_keep_selection_unapplied_until_save(self):
        self.h.open_appearance()
        appearance = self.h.appearance_window
        appearance.window.geometry('450x420')
        self.root.update()
        dark, light = (appearance.theme_previews[name] for name in ('Escuro', 'Claro'))
        self.assertLess(dark.winfo_rootx(), light.winfo_rootx())
        for name, sample in appearance.theme_previews.items():
            self.assertGreater(sample.winfo_width(), 60)
            self.assertEqual(sample.cget('background').lower(), TOKENS[name]['bg'])
            for role in ('sidebar', 'surface', 'accent'):
                self.assertEqual(sample.itemcget(role, 'fill').lower(), TOKENS[name][role])
        appearance.theme_controls['Claro'].invoke()
        self.root.update()
        self.assertEqual(appearance.theme.get(), 'Claro')
        self.assertEqual(self.h.settings.appearance.theme, 'Escuro')
        self.assertEqual(self.root.cget('bg').lower(), TOKENS['Escuro']['bg'])
        appearance.save()
        self.root.update()
        self.assertEqual(Settings(self.h.settings.path).appearance.theme, 'Claro')
        self.assertEqual(self.root.cget('bg').lower(), TOKENS['Claro']['bg'])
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
        self.assertEqual(self.h.sidebar.winfo_width(),RAIL_WIDTH)
        self.assertFalse(self.h.sidebar_compact)
        self.assertTrue(all(not group.winfo_manager() for group,_ in self.h.r3_groups))
        self.h.toggle_sidebar();self.root.update()
        self.assertEqual(self.h._columns,2)
        self.root.geometry("1200x760");self.root.update()
        self.assertEqual(self.h._columns,3)
        self.assertEqual(self.h.sidebar.winfo_width(),NAV_WIDTH)
        self.assertTrue(all(group.winfo_manager() for group,_ in self.h.r3_groups))
        self.assertFalse(self.h.conversation.voice.active)
        self.assertFalse(self.h.conversation.vision.active)

    def test_approved_sidebar_order_and_keyboard_reveal(self):
        self.assertEqual(
            [label for _, label, _ in self.h.r3_nav.values()],
            ["Início", "Conversar", "Tela e voz", "Anotações", "Reuniões", "Tarefas",
             "Ferramentas", "Modelos de IA", "Voz e áudio", "Privacidade", "Configurações",
             "Central de ajuda", "Feedback"],
        )
        self.assertEqual([group.cget("text") for group, _ in self.h.r3_groups],
                         ["ESPAÇO DE TRABALHO", "PREFERÊNCIAS"])
        self.root.geometry("1100x570")
        self.root.update()
        canvas = self.h.r3_nav_canvas
        feedback = self.h.r3_nav["feedback"][0]
        footer_y = self.h.r3_toggle.winfo_rooty()
        self.assertLess(canvas.yview()[1], 1)
        self.assertTrue(self.h.r3_nav_scrollbar.winfo_ismapped())
        feedback.event_generate("<FocusIn>")
        self.root.update()
        self.assertEqual(self.h.rail_hint.get(), "Feedback")
        self.assertGreater(canvas.yview()[0], 0)
        self.assertGreaterEqual(feedback.winfo_rooty(), canvas.winfo_rooty())
        self.assertLessEqual(feedback.winfo_rooty()+feedback.winfo_height(),
                             canvas.winfo_rooty()+canvas.winfo_height())
        self.assertEqual(self.h.r3_toggle.winfo_rooty(), footer_y)
        feedback.event_generate("<MouseWheel>", delta=120)
        self.root.update()
        self.assertLess(canvas.yview()[1], 1)

    def test_help_opens_existing_guides_and_feedback_stays_local(self):
        self.h.r3_nav["help"][0].invoke()
        self.root.update()
        self.assertEqual(self.h.view, "help")
        self.assertTrue(self.h.help_view.winfo_ismapped())
        guides = next(widget for widget in self.h.help_view.winfo_children()
                      if isinstance(widget, ttk.Button)
                      and widget.cget("text") == "Tutoriais das 50 ferramentas")
        guides.invoke()
        self.root.update()
        self.assertEqual(self.h.view, "catalog")
        self.assertFalse(self.h.help_view.winfo_ismapped())
        self.assertEqual(len(self.h.library.visible), 50)
        with patch("aeris.feedback_ui.webbrowser.open") as browser:
            self.h.r3_nav["feedback"][0].invoke()
            self.root.update()
            window = self.h.feedback_window.window
            self.h.r3_nav["feedback"][0].invoke()
            self.assertIs(self.h.feedback_window.window, window)
            self.assertEqual(self.h.view, "catalog")
            self.h.open_appearance()
            self.assertIs(self.h.appearance_window.feedback, self.h.feedback_window)
            self.h.appearance_window.open_feedback()
            browser.assert_not_called()
        window.destroy()
        self.assertIsNone(self.h.feedback_window)

    def test_home_editor_and_section_share_the_centered_width(self):
        self.root.geometry("1250x760");self.root.update()
        composer, section = self.h.home_composer, self.h.home_section
        self.assertEqual(composer.winfo_x(),section.winfo_x())
        self.assertEqual(composer.winfo_width(),section.winfo_width())
        self.assertLessEqual(composer.winfo_width(),HOME_EDITOR_WIDTH)
        self.assertLessEqual(abs(2*composer.winfo_x()+composer.winfo_width()-self.h.home_canvas.winfo_width()),2)
        self.assertEqual(self.h.hero_badge.winfo_width(),58)
        first, second = self.h.tile_cards[:2]
        self.assertEqual(second.winfo_x()-first.winfo_x()-first.winfo_width(),14)
        self.assertGreaterEqual(first.winfo_height(),140)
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
        with patch.object(self.h.conversation,"show_voice_settings") as audio:
            self.h.dispatch("audio");audio.assert_called_once()
        with patch.object(self.h.conversation,"open_model_hub") as models:
            self.h.r3_nav["models"][0].invoke();models.assert_called_once()

if __name__=="__main__": unittest.main()
