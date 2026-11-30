import unittest
from datetime import datetime
from types import SimpleNamespace
from tempfile import TemporaryDirectory
from pathlib import Path
import json
import tkinter as tk
from unittest.mock import patch
from aeris.copilot import CHECKLIST_EXAMPLE, CopilotSession, EXAMPLES, is_checklist_command, parse_command
from aeris.permissions import Permissions, COPILOT_RUN
from aeris.reminder import ReminderStore
from aeris.checklist import ChecklistStore
from aeris.focus import FocusTimer
from aeris.settings import Settings, Appearance

class CopilotTests(unittest.TestCase):
    def setUp(self):
        self.now=datetime(2026,11,25,10,0).timestamp()
        self.enabled={'Copilot','Reminder','Ideas','Checklist','Focus'}
        self.h=SimpleNamespace(permissions=Permissions(),enabled=lambda name:name in self.enabled,reminder_store=ReminderStore(lambda:self.now),checklist_store=ChecklistStore(),ideas_store=None,focus_timer=FocusTimer(),alive=lambda x:False,reminder_window=None,checklist_window=None,ideas_window=None,privacy_window=None,schedule_reminders=lambda:None)
        self.h.checklist_store.create('Estudos'); self.h.permissions.set(COPILOT_RUN,True)
        self.s=CopilotSession(self.h)
        self.clock=patch('aeris.copilot.time',lambda:self.now);self.clock.start();self.addCleanup(self.clock.stop)
    def test_examples(self):
        self.assertEqual([parse_command(t,self.now).tool for t in EXAMPLES],['Reminder','Reminder','Checklist','Focus','Ideas','Reminder','Reminder','Focus'])
        self.assertEqual(parse_command(EXAMPLES[1],self.now).args[1],datetime(2026,11,26,14,0).timestamp())
        self.assertEqual(parse_command(EXAMPLES[2],self.now).args,('Estudos','estudar Python'))
    def test_reject_invalid(self):
        for t in ['execute powershell','marque reunião hoje às 09:00','marque reunião amanhã às 25:00','inicie uma concentração de 121 minutos','lembre-me de teste em 0 minutos','anote minha ideia de '+ 'a'*161,'\x00','anote minha ideia de a\u202eb']:
            with self.subTest(t=t),self.assertRaises(ValueError): parse_command(t,self.now)
    def test_preview_single_use(self):
        p=self.s.prepare(EXAMPLES[0]);self.assertFalse(self.h.reminder_store.list());self.now+=10;self.s.confirm()
        self.assertEqual(self.h.reminder_store.list()[0].due,p.args[1]);self.assertTrue(self.h.reminder_store.list()[0].alert)
        with self.assertRaises(ValueError): self.s.confirm()
        self.assertEqual(len(self.h.reminder_store.list()),1)
    def test_permission_and_disable(self):
        self.s.prepare(EXAMPLES[4]);self.h.permissions.set(COPILOT_RUN,False)
        with self.assertRaises(PermissionError):self.s.confirm()
        self.assertIsNone(self.h.ideas_store);self.h.permissions.set(COPILOT_RUN,True)
        self.s.prepare(EXAMPLES[4]);self.enabled.remove('Ideas')
        with self.assertRaises(ValueError):self.s.confirm()
        self.assertIsNone(self.h.ideas_store)
    def test_expired_and_cancelled(self):
        self.s.prepare('Lembre-me de teste em 1 minuto');self.now+=60
        with self.assertRaises(ValueError):self.s.confirm()
        self.s.prepare(EXAMPLES[4]);self.s.cancel()
        with self.assertRaises(ValueError):self.s.confirm()
        self.assertFalse(self.h.reminder_store.list());self.assertIsNone(self.h.ideas_store)
    def test_real_records_and_missing_list(self):
        self.s.prepare(EXAMPLES[2]);self.s.confirm();self.assertEqual(self.h.checklist_store.tasks('Estudos')[0].title,'estudar Python')
        self.s.prepare(EXAMPLES[4]);self.s.confirm();self.assertEqual(self.h.ideas_store.list()[0].title,'automatizar relatórios')
        self.s.prepare(EXAMPLES[2]);self.h.checklist_store.delete_list('Estudos')
        with self.assertRaises(ValueError):self.s.confirm()
        self.assertFalse(self.h.checklist_store.names())

    def test_checklist_preview_freezes_relative_date_and_creates_only_a_task(self):
        proposal = self.s.prepare('Adicione revisar apostila à lista Estudos para amanhã com prioridade alta')
        self.assertEqual(proposal.args, ('Estudos', 'revisar apostila', 'Alta', '2026-11-26'))
        self.assertIn('Prioridade: Alta', proposal.preview)
        self.assertIn('Prazo: 26/11/2026', proposal.preview)
        self.assertEqual(self.h.checklist_store.tasks('Estudos'), ())
        self.now = datetime(2026,11,26,0,5).timestamp()
        self.assertIn('revisar apostila', self.s.confirm())
        (task,) = self.h.checklist_store.tasks('Estudos')
        self.assertEqual((task.title, task.priority, task.due), ('revisar apostila', 'Alta', '2026-11-26'))
        self.assertFalse(self.h.reminder_store.list())

    def test_checklist_local_grammar_accepts_supported_dates_and_rejects_invalid_details(self):
        for clause, priority, due in (
            ('para hoje', 'Normal', '2026-11-25'),
            ('para amanha', 'Normal', '2026-11-26'),
            ('para 29/02/2028', 'Normal', '2028-02-29'),
            ('com prioridade baixa', 'Baixa', ''),
            ('com prioridade normal', 'Normal', ''),
        ):
            with self.subTest(clause=clause):
                text = f'Adicione tarefa à lista Estudos {clause}'
                self.assertTrue(is_checklist_command(text))
                self.assertEqual(parse_command(text, self.now).args, ('Estudos', 'tarefa', priority, due))
        for text in ('Adicione tarefa à lista Estudos para 29/02/2027',
                     'Adicione tarefa à lista Estudos para 20281126',
                     'Adicione tarefa à lista Estudos com prioridade urgente',
                     'Adicione tarefa à lista'):
            with self.subTest(text=text):
                self.assertTrue(is_checklist_command(text))
                with self.assertRaises(ValueError):
                    self.s.prepare(text)
        self.assertFalse(is_checklist_command('Explique o que é uma lista'))
        self.assertFalse(self.h.checklist_store.list())

    def test_checklist_exact_existing_names_and_quoted_disambiguation(self):
        store = self.h.checklist_store
        store.delete_list('Estudos')
        store.create('Estudos para amanhã')
        text = 'Adicione tarefa à lista Estudos para amanhã'
        self.assertEqual(self.s.prepare(text).args, ('Estudos para amanhã', 'tarefa'))
        store.create('Estudos')
        with self.assertRaisesRegex(ValueError, 'mais de uma lista'):
            self.s.prepare(text)
        with self.assertRaisesRegex(ValueError, 'mais de uma lista'):
            self.s.prepare(text + ' com prioridade alta')
        parsed = self.s.prepare('Adicione tarefa à lista "Estudos" para amanhã')
        self.assertEqual(parsed.args, ('Estudos', 'tarefa', 'Normal', '2026-11-26'))
        exact = self.s.prepare('Adicione tarefa à lista "Estudos para amanhã" com prioridade alta')
        self.assertEqual(exact.args, ('Estudos para amanhã', 'tarefa', 'Alta', ''))
        store.create('Guia à lista de referências')
        quoted = self.s.prepare('Adicione tarefa à lista "Guia à lista de referências"')
        self.assertEqual(quoted.args, ('Guia à lista de referências', 'tarefa'))

    def test_undo_reverts_only_latest_fresh_checklist_task_once(self):
        for title in ('Primeira', 'Segunda'):
            self.s.prepare(f'Adicione {title} à lista Estudos')
            self.s.confirm()
        self.assertTrue(self.s.can_undo)
        self.assertIn('Segunda', self.s.undo_last_task())
        self.assertEqual([t.title for t in self.h.checklist_store.list()], ['Primeira'])
        self.assertFalse(self.s.can_undo)
        with self.assertRaises(ValueError):
            self.s.undo_last_task()
        self.assertEqual([t.title for t in self.h.checklist_store.list()], ['Primeira'])

    def test_undo_rejects_edited_task_replaced_store_and_changed_permissions(self):
        def create():
            self.s.prepare(EXAMPLES[2])
            self.s.confirm()
            return self.h.checklist_store.tasks('Estudos')[-1]

        task = create()
        self.h.checklist_store.edit('Estudos', task.id, task.title, task.priority)
        with self.assertRaises(ValueError):
            self.s.undo_last_task()
        self.assertEqual(len(self.h.checklist_store.list()), 1)
        task = create()
        replacement = ChecklistStore()
        replacement.create('Estudos')
        replacement.add('Estudos', 'Primeira')
        replacement.add('Estudos', task.title)
        self.h.checklist_store = replacement
        self.assertFalse(self.s.can_undo)
        with self.assertRaises(ValueError):
            self.s.undo_last_task()
        self.assertEqual(len(replacement.list()), 2)
        create()
        self.h.permissions.set(COPILOT_RUN, False)
        self.h.permissions.set(COPILOT_RUN, True)
        with self.assertRaises(ValueError):
            self.s.undo_last_task()
        self.assertEqual(len(replacement.list()), 3)

    def test_confirm_rejects_revoked_and_regranted_permission(self):
        self.s.prepare(EXAMPLES[2])
        self.h.permissions.set(COPILOT_RUN, False)
        self.h.permissions.set(COPILOT_RUN, True)
        with self.assertRaisesRegex(ValueError, 'permissões mudaram'):
            self.s.confirm()
        self.assertFalse(self.h.checklist_store.list())

    def test_copilot_window_confirms_and_undoes_only_after_explicit_choice(self):
        from aeris.copilot_ui import CopilotWindow

        try:
            root = tk.Tk()
        except tk.TclError as exc:
            self.skipTest(f'Interface Tk indisponível no ambiente: {exc}')
        root.withdraw()
        self.addCleanup(root.destroy)
        self.h.root = root
        self.h.open_permissions = lambda: None
        self.h.checklist_store.create('Trabalho')
        window = CopilotWindow(self.h)
        window.command.set(CHECKLIST_EXAMPLE)
        window.prepare()
        self.assertIn('26/11/2026', window.preview.get())
        self.assertFalse(self.h.checklist_store.list())
        window.confirm_button.invoke()
        self.assertTrue(self.h.checklist_store.list())
        self.assertEqual(str(window.undo_button['state']), 'normal')
        window.undo_button.invoke()
        self.assertFalse(self.h.checklist_store.list())
        self.assertEqual(str(window.undo_button['state']), 'disabled')
    def test_focus_conflict_and_invalidated_preview(self):
        self.s.prepare(EXAMPLES[3]);self.h.focus_timer.start()
        with self.assertRaises(ValueError):self.s.confirm()
        self.assertEqual(self.h.focus_timer.state,'running');self.s.prepare(EXAMPLES[4])
        with self.assertRaises(ValueError):self.s.prepare('não reconhecido')
        with self.assertRaises(ValueError):self.s.confirm()
    def test_migration(self):
        with TemporaryDirectory() as d:
            p=Path(d)/'settings.json';s=Settings(p);s.set_module('Decision',True)
            data=json.loads(p.read_text());data['schema']=44;data.pop('copilot_enabled');p.write_text(json.dumps(data));s=Settings(p)
            self.assertTrue(s.decision_enabled);self.assertFalse(s.copilot_enabled);self.assertFalse(s.warning)
            s.set_module('Copilot',True);s.set_appearance(Appearance(favorites=('Copilot',)));s=Settings(p)
            self.assertTrue(s.copilot_enabled);self.assertEqual(s.appearance.favorites,('Copilot',))
