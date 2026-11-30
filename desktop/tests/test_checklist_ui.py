import tkinter as tk
import unittest
from types import SimpleNamespace

from aeris.checklist import ChecklistStore
from aeris.checklist_ui import ChecklistWindow


class ChecklistDueDateUITests(unittest.TestCase):
    def setUp(self):
        try:
            root = tk.Tk()
        except tk.TclError as exc:
            self.skipTest(f'Interface Tk indisponível no ambiente: {exc}')
        root.withdraw()
        self.addCleanup(root.destroy)
        store = ChecklistStore()
        hub = SimpleNamespace(root=root, checklist_store=store, privacy_window=None,
                              alive=lambda window: False)
        self.ui = ChecklistWindow(hub)
        self.ui.list_name.set('Projeto')
        self.ui.create()

    def test_date_entry_render_edit_and_clear(self):
        ui = self.ui
        ui.title.set('Protocolo')
        ui.due.set('29/02/2028')
        ui.add()
        (task,) = ui.store.tasks('Projeto')
        self.assertEqual(task.due, '2028-02-29')
        self.assertEqual(ui.tree.set(str(task.id), 'due'), '29/02/2028')
        self.assertEqual(ui.due.get(), '')
        ui.tree.selection_set(str(task.id))
        ui.select_task()
        self.assertEqual(ui.due.get(), '29/02/2028')
        ui.due.set('29/02/2027')
        ui.edit()
        self.assertIn('Prazo inválido', ui.status.get())
        self.assertEqual(ui.store.tasks('Projeto'), (task,))
        ui.due.set('')
        ui.edit()
        self.assertEqual(ui.store.tasks('Projeto')[0].due, '')
        self.assertEqual(ui.tree.set(str(task.id), 'due'), '—')
