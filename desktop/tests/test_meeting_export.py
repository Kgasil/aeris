import os
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from aeris.meeting import Action, MeetingStore, minutes
from aeris.meeting_export import MAX_EXPORT_BYTES, _publish, export_reviewed_minutes
from aeris.meeting_ui import MeetingWindow
from aeris.permissions import MEETING_COPY, Permissions


class MeetingExportTests(unittest.TestCase):
    def setUp(self):
        temporary=TemporaryDirectory(dir=Path(__file__).resolve().parent)
        self.addCleanup(temporary.cleanup)
        self.folder=Path(temporary.name)
        self.target=self.folder/'ata.txt'
        self.store=MeetingStore()
        self.item=self.store.add('Reunião fictícia','2026-11-30','Patrícia','Pauta fictícia','Decisão simulada',
                                 (Action('Revisar exemplo','João','2026-12-02'),))

    def export(self,*,current=lambda:True,choose=None,confirm=lambda _:True):
        return export_reviewed_minutes(self.item,is_current=current,choose_path=choose or (lambda:self.target),confirm=confirm)

    def test_exact_reviewed_utf8_and_no_leftover_file(self):
        confirm=Mock(return_value=True)
        self.assertEqual(self.export(confirm=confirm),self.target)
        confirm.assert_called_once_with(self.target)
        self.assertEqual(self.target.read_bytes(),minutes(self.item).encode('utf-8'))
        self.assertEqual(tuple(self.folder.iterdir()),(self.target,))

    def test_decline_either_dialog_writes_nothing(self):
        unused=Mock()
        self.assertIsNone(self.export(choose=lambda:'',confirm=unused))
        unused.assert_not_called()
        self.assertIsNone(self.export(confirm=lambda _:False))
        self.assertEqual(tuple(self.folder.iterdir()),())

    def test_existing_file_and_destination_created_after_confirmation_are_preserved(self):
        self.target.write_bytes(b'existente')
        with self.assertRaises(FileExistsError): self.export()
        self.assertEqual(self.target.read_bytes(),b'existente')
        self.target.unlink()

        def colliding_confirmation(path):
            path.write_bytes(b'concorrente')
            return True

        with self.assertRaises(FileExistsError): self.export(confirm=colliding_confirmation)
        self.assertEqual(self.target.read_bytes(),b'concorrente')
        self.assertEqual(tuple(self.folder.iterdir()),(self.target,))

    def test_current_preview_required_after_each_dialog(self):
        for states in ((False,),(True,False),(True,True,False)):
            with self.subTest(states=states),self.assertRaisesRegex(ValueError,'prévia mudou'):
                self.export(current=Mock(side_effect=states))
        self.assertEqual(tuple(self.folder.iterdir()),())

    def test_rejects_wrong_extension_relative_and_overlarge_render(self):
        for path in (self.folder/'ata.md',Path('ata.txt'),self.folder/'..'/'ata.txt'):
            with self.subTest(path=path),self.assertRaises(ValueError):
                self.export(choose=lambda:path)
        with patch('aeris.meeting_export.minutes',return_value='á'*(MAX_EXPORT_BYTES//2+1)):
            choose=Mock()
            with self.assertRaisesRegex(ValueError,'limite'): self.export(choose=choose)
            choose.assert_not_called()
        self.assertEqual(tuple(self.folder.iterdir()),())

    def test_publishing_failure_cleans_temporary_file(self):
        writer=Mock(side_effect=PermissionError('teste'))
        with patch('aeris.meeting_export._publish',writer),self.assertRaises(PermissionError):
            self.export()
        writer.assert_called_once()
        self.assertEqual(tuple(self.folder.iterdir()),())

    def test_system_publish_is_exclusive_even_after_the_last_path_check(self):
        def race(temporary,path):
            path.write_bytes(b'criado durante a publicacao')
            _publish(temporary,path)

        with patch('aeris.meeting_export._publish',side_effect=race),self.assertRaises(FileExistsError):
            self.export()
        self.assertEqual(self.target.read_bytes(),b'criado durante a publicacao')
        self.assertEqual(tuple(self.folder.iterdir()),(self.target,))

    @unittest.skipUnless(os.name=='nt','Validação de nome Windows')
    def test_reserved_names_and_alternate_data_streams_are_rejected(self):
        for filename in ('NUL.txt','CON.txt','ata:conteudo.txt'):
            with self.subTest(filename=filename),self.assertRaises(ValueError):
                self.export(choose=lambda:self.folder/filename)
        self.assertEqual(tuple(self.folder.iterdir()),())

    def test_does_not_write_through_link_at_the_destination(self):
        original=self.folder/'original.txt'
        original.write_bytes(b'preservado')
        try: self.target.symlink_to(original)
        except OSError as exc: self.skipTest(f'Link simbólico indisponível: {exc.winerror if hasattr(exc,"winerror") else exc.errno}')
        with self.assertRaises(FileExistsError): self.export()
        self.assertEqual(original.read_bytes(),b'preservado')

    def test_editor_requires_its_still_current_preview_before_export(self):
        editor=self.make_editor()
        with patch('aeris.meeting_ui.filedialog.asksaveasfilename',return_value=str(self.target)) as chooser, \
             patch('aeris.meeting_ui.messagebox.askyesno',return_value=True) as confirm:
            editor.export_minutes(self.item,Mock())
            chooser.assert_not_called(); confirm.assert_not_called()
            editor.export_minutes(self.item,editor.preview_window)
            chooser.assert_called_once()
            confirm.assert_called_once()
            self.assertIn('texto sem proteção',confirm.call_args.args[1])
        self.assertEqual(self.target.read_bytes(),minutes(self.item).encode('utf-8'))

    def make_editor(self):
        editor = MeetingWindow.__new__(MeetingWindow)
        editor.window = Mock()
        editor.preview_window = Mock()
        editor.dirty = Mock(return_value=False)
        editor.store = self.store
        editor.selected_id = self.item.id
        editor.status = Mock()
        permissions = Permissions()
        permissions.set(MEETING_COPY, True)
        editor.hub = SimpleNamespace(meeting_store=self.store, permissions=permissions, root=Mock())
        return editor

    def test_copy_writes_exact_reviewed_minutes(self):
        editor = self.make_editor()
        with patch('aeris.meeting_ui.messagebox.askyesno', return_value=True):
            editor.copy(self.item)
        editor.hub.root.clipboard_clear.assert_called_once_with()
        editor.hub.root.clipboard_append.assert_called_once_with(minutes(self.item))

    def test_copy_cancels_when_confirmation_context_changes(self):
        def replace_preview(editor):
            editor.preview_window = Mock()

        def restore_permission(editor):
            editor.hub.permissions.set(MEETING_COPY, False)
            editor.hub.permissions.set(MEETING_COPY, True)

        def replace_store(editor):
            editor.hub.meeting_store = MeetingStore()

        def delete_record(editor):
            editor.store.delete(self.item.id)

        for change in (replace_preview, restore_permission, replace_store, delete_record):
            with self.subTest(change=change.__name__):
                editor = self.make_editor()

                def confirm(*_args, **_kwargs):
                    change(editor)
                    return True

                with patch('aeris.meeting_ui.messagebox.askyesno', side_effect=confirm):
                    editor.copy(self.item)
                editor.hub.root.clipboard_clear.assert_not_called()
                editor.hub.root.clipboard_append.assert_not_called()

    def test_copy_from_an_earlier_preview_does_not_request_confirmation(self):
        editor = self.make_editor()
        with patch('aeris.meeting_ui.messagebox.askyesno') as confirm:
            editor.copy(self.item, Mock())
        confirm.assert_not_called()
        editor.hub.root.clipboard_clear.assert_not_called()
