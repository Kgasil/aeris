from pathlib import Path
import tempfile
import tkinter as tk
from tkinter import ttk
import unittest
from unittest.mock import patch

from aeris.meeting import minutes
from aeris.redesign3 import RedesignHub
from aeris.settings import Settings


def descendants(window):
    for child in window.winfo_children():
        yield child
        yield from descendants(child)


class MeetingExportWindowTests(unittest.TestCase):
    def test_saved_meeting_preview_exports_only_after_confirmation(self):
        with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent) as directory:
            root = tk.Tk()
            try:
                hub = RedesignHub(root, Settings(Path(directory) / 'settings.json'))
                hub.toggle_tool('Meeting')
                hub.open_tool('Meeting')
                record = hub.meeting_store.add('Reunião fictícia', '2026-11-30', '', '',
                                               'Revisar a decisão de exemplo.', ())
                editor = hub.meeting_window
                editor.set_editor(record)
                editor.preview()
                root.update()
                export = next(widget for widget in descendants(editor.preview_window)
                              if isinstance(widget, ttk.Button) and 'Exportar ata' in widget.cget('text'))
                destination = Path(directory) / 'ata fictícia.txt'
                with patch('aeris.meeting_ui.filedialog.asksaveasfilename', return_value=str(destination)), \
                     patch('aeris.meeting_ui.messagebox.askyesno', side_effect=(False, True)) as consent:
                    export.invoke()
                    self.assertFalse(destination.exists())
                    export.invoke()
                    self.assertEqual(destination.read_text(encoding='utf-8'), minutes(record))
                    self.assertIn('texto sem proteção', consent.call_args.args[1])
            finally:
                root.destroy()
