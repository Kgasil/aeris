"""Native routing and model hub tests with no Ollama or browser calls."""
from pathlib import Path
import tempfile
import tkinter as tk
import unittest
from unittest.mock import patch

from aeris.model_catalog import ACTIVITIES
from aeris.redesign3 import RedesignHub
from aeris.settings import Settings
from aeris.theme import PALETTES


class ModelHubTests(unittest.TestCase):
    def setUp(self):
        palettes = {name: values.copy() for name, values in PALETTES.items()}
        self.addCleanup(lambda: PALETTES.update(palettes))
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        root = tk.Tk()
        root.withdraw()
        self.addCleanup(root.destroy)
        hub = RedesignHub(root, Settings(Path(self.directory.name) / 'settings.json'))
        self.conversation = hub.conversation
        self.conversation.model.set('qwen2.5:1.5b')
        self.conversation.open_model_hub()
        self.panel = self.conversation.model_hub

    def choose(self, activity, tag):
        self.panel.activity.set(ACTIVITIES[activity])
        self.panel.change_activity()
        self.panel.model.set(tag)
        self.panel.select()

    def test_vision_route_is_explicit_and_other_activities_keep_their_models(self):
        with patch('aeris.model_hub_ui.webbrowser.open') as browser:
            self.choose('vision', 'qwen2.5vl:3b')
            self.assertEqual(self.conversation.active_model('vision'), 'qwen2.5vl:3b')
            self.assertEqual(self.conversation.active_model('tasks'), 'qwen2.5:1.5b')
            self.panel.open_link('source_url')
            browser.assert_called_once_with('https://ollama.com/library/qwen2.5vl:3b')
        self.conversation.set_model_route('vision', 'qwen2.5:0.5b')
        self.assertEqual(self.conversation.active_model('vision'), 'qwen2.5vl:3b')

    def test_coding_selection_is_local_and_mode_change_discards_old_history(self):
        self.choose('coding', 'qwen2.5-coder:1.5b')
        self.conversation.history.extend((('user', 'anterior'), ('assistant', 'resposta')))
        self.panel.coding.set(True)
        self.panel.toggle_coding()
        self.assertEqual(self.conversation.history, [])
        self.assertIn('qwen2.5-coder:1.5b', self.conversation.ai_state.get())
        self.assertEqual(self.conversation.active_model('chat'), 'qwen2.5:1.5b')

    def test_action_feedback_is_visible_at_minimum_size(self):
        self.panel.window.geometry('480x580')
        self.panel.window.update()
        self.assertTrue(self.panel.status.winfo_ismapped())
        height = self.panel.window.winfo_height()
        self.assertLessEqual(self.panel.status.winfo_rooty() - self.panel.window.winfo_rooty()
                             + self.panel.status.winfo_height(), height)
