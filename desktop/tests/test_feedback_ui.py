import tkinter as tk
import unittest
from unittest.mock import patch

from aeris.feedback_ui import FeedbackWindow, ISSUES_URL, prepare_feedback


class FeedbackContentTests(unittest.TestCase):
    def test_report_contains_only_chosen_scope_and_entered_text(self):
        self.assertEqual(prepare_feedback('Desktop', '  Relato de exemplo  '),
                         'Área: Desktop\n\nRelato de exemplo')
        for area, text in (('Outro', 'ok'), ('Desktop', ''), ('Desktop', 'x' * 1601),
                           ('Desktop', 'a\0b')):
            with self.subTest(area=area, text=text[:10]), self.assertRaises(ValueError):
                prepare_feedback(area, text)


class FeedbackWindowTests(unittest.TestCase):
    def test_edit_invalidates_review_and_open_never_embeds_the_draft(self):
        root = tk.Tk()
        self.addCleanup(root.destroy)
        root.withdraw()
        window = FeedbackWindow(root, 'Escuro')
        window.editor.insert('1.0', 'Rascunho fictício privado')
        window.edited()
        with patch('aeris.feedback_ui.webbrowser.open', return_value=True) as opened, \
             patch('aeris.feedback_ui.ask_confirmation', return_value=False) as confirm:
            window.open_issue()
            window.review()
            window.open_issue()
            opened.assert_not_called()
            confirm.return_value = True
            window.editor.insert('end', ' alterado')
            window.open_issue()
            opened.assert_not_called()
            window.review()
            window.open_issue()
            opened.assert_called_once_with(ISSUES_URL)
        window.window.destroy()
        self.assertIsNone(window.reviewed)
