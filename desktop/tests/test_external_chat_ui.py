"""Exercise the native external-chat UI without accessing a provider."""
from pathlib import Path
import tempfile
import threading
import time
import tkinter as tk
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from aeris.external_ai import ExternalProfile
from aeris.external_chat_ui import ExternalChatWindow
from aeris.local_worker import worker_for
from aeris.permissions import COMPANION_CHAT, COMPANION_EXTERNAL, Permissions
from aeris.settings import Settings

ENDPOINT = 'https://api.example.com/v1/chat/completions'
MODEL = 'synthetic-model'
KEY = 'fake-test-key'
QUESTION = 'Uma pergunta separada da conversa local.'


class ExternalChatUITests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = tk.Tk()
        self.root.geometry('700x600+8+8')
        callback_errors = []
        self.root.report_callback_exception = lambda _kind, error, _trace: callback_errors.append(error)

        def destroy_root():
            self.root.destroy()
            self.assertEqual(callback_errors, [])

        self.addCleanup(destroy_root)
        permissions = Permissions(self.permissions_changed)
        self.hub = SimpleNamespace(root=self.root, permissions=permissions,
                                   settings=Settings(Path(directory.name) / 'settings.json'))
        self.conversation = SimpleNamespace(
            hub=self.hub, history=[('user', 'Histórico local privado')],
            authorize=Mock(side_effect=lambda capability, _: permissions.allowed(capability)),
        )
        self.ui = None
        self.open_window()
        self.hub.permissions.set(COMPANION_EXTERNAL, True)

    def permissions_changed(self):
        if self.ui is not None:
            self.ui.permissions_changed()

    def open_window(self):
        self.ui = ExternalChatWindow(self.conversation)
        self.ui.endpoint.set(ENDPOINT)
        self.ui.model.set(MODEL)
        self.ui.key.set(KEY)
        self.ui.editor.insert('1.0', QUESTION)
        self.root.update()
        return self.ui

    def spin(self, condition):
        deadline = time.monotonic() + 3
        while not condition() and time.monotonic() < deadline:
            self.root.update()
            time.sleep(.01)
        self.assertTrue(condition())

    def text(self, widget):
        return widget.get('1.0', 'end-1c')

    def test_local_permission_alone_cannot_send_to_external_provider(self):
        self.hub.permissions.set(COMPANION_EXTERNAL, False)
        self.hub.permissions.set(COMPANION_CHAT, True)
        self.ui.key.set(KEY)
        self.ui.editor.insert('1.0', QUESTION)
        with patch('aeris.external_chat_ui.ask_confirmation') as confirm, \
                patch('aeris.external_chat_ui.external_chat') as send:
            self.ui.send()
        self.conversation.authorize.assert_called_once()
        self.assertEqual(self.conversation.authorize.call_args.args[0], COMPANION_EXTERNAL)
        confirm.assert_not_called()
        send.assert_not_called()

    def test_dismissal_preserves_draft_and_never_sends(self):
        with patch('aeris.external_chat_ui.ask_confirmation', return_value=False) as confirm, \
                patch('aeris.external_chat_ui.external_chat') as send:
            self.ui.send()
        disclosure = confirm.call_args.args[3]
        for item in (ENDPOINT, MODEL, 'cobrar', 'reter', 'pergunta atual'):
            self.assertIn(item, disclosure)
        self.assertNotIn(KEY, disclosure)
        self.assertEqual(self.text(self.ui.editor), QUESTION)
        self.assertEqual(self.conversation.history, [('user', 'Histórico local privado')])
        send.assert_not_called()

    def test_confirmed_send_keeps_history_empty_and_uses_only_typed_text(self):
        def reply(profile, key, history, text, *, consent, cancel, on_chunk):
            self.assertEqual((profile, key, history, text),
                             (ExternalProfile(ENDPOINT, MODEL), KEY, (), QUESTION))
            consent.consume(profile)
            on_chunk('Res')
            return 'Resposta externa'
        with patch('aeris.external_chat_ui.ask_confirmation', return_value=True), \
                patch('aeris.external_chat_ui.external_chat', side_effect=reply) as send:
            self.ui.send()
            self.spin(lambda: self.ui.request is None)
        send.assert_called_once()
        self.assertEqual(self.text(self.ui.output), 'Resposta externa')
        self.assertEqual(self.text(self.ui.editor), '')
        self.assertEqual(self.conversation.history, [('user', 'Histórico local privado')])

    def test_revision_change_during_confirmation_prevents_send(self):
        def revise(*_args):
            self.hub.permissions.set(COMPANION_CHAT, True)
            return True
        with patch('aeris.external_chat_ui.ask_confirmation', side_effect=revise), \
                patch('aeris.external_chat_ui.external_chat') as send:
            self.ui.send()
        send.assert_not_called()
        self.assertIn('permissões mudaram', self.ui.status.get())

    def test_revocation_cancels_and_discards_partial_text_and_session_key(self):
        release = threading.Event()
        self.addCleanup(release.set)
        def fake(_profile, _key, _history, _text, *, consent, cancel, on_chunk):
            on_chunk('Parcial')
            release.wait(2)
            on_chunk('Tardio')
            return 'Não exibir'
        with patch('aeris.external_chat_ui.ask_confirmation', return_value=True), \
                patch('aeris.external_chat_ui.external_chat', side_effect=fake):
            self.ui.send()
            self.spin(lambda: self.text(self.ui.output) == 'Parcial')
            request = self.ui.request
            self.hub.permissions.set(COMPANION_EXTERNAL, False)
            self.assertTrue(request.cancelled.is_set())
            self.assertEqual(self.ui.key.get(), '')
            self.assertEqual(self.text(self.ui.editor), '')
            self.assertEqual(self.text(self.ui.output), '')
            release.set()
            self.spin(lambda: self.ui.request is None)
        self.assertEqual(self.text(self.ui.output), '')

    def test_close_clears_credentials_and_worker_blocks_new_window_until_exit(self):
        release = threading.Event()
        entered = threading.Event()
        self.addCleanup(release.set)
        def fake(_profile, _key, _history, _text, **_kwargs):
            entered.set()
            release.wait(2)
            return 'Não exibir'
        with patch('aeris.external_chat_ui.ask_confirmation', return_value=True), \
                patch('aeris.external_chat_ui.external_chat', side_effect=fake) as send:
            self.ui.send()
            self.spin(entered.is_set)
            closed = self.ui
            request = closed.request
            closed.close()
            self.assertTrue(request.cancelled.is_set())
            self.assertEqual(closed.key.get(), '')
            self.assertEqual(closed.endpoint.get(), '')
            self.open_window()
            self.ui.send()
            self.assertIsNone(self.ui.request)
            self.assertIn('em andamento', self.ui.status.get())
            release.set()
            self.spin(lambda: not worker_for(self.hub).busy)
        send.assert_called_once()

    def test_persistent_key_is_loaded_only_for_exact_destination_after_consent(self):
        self.ui.key.set('')
        self.ui.store = Mock()
        self.ui.store.load.return_value = KEY
        with patch('aeris.external_chat_ui.ask_confirmation', return_value=False):
            self.ui.send()
        self.ui.store.load.assert_not_called()
        with patch('aeris.external_chat_ui.ask_confirmation', return_value=True), \
                patch('aeris.external_chat_ui.external_chat', return_value='Resposta'):
            self.ui.send()
            self.spin(lambda: self.ui.request is None)
        self.ui.store.load.assert_called_once_with(ExternalProfile(ENDPOINT, MODEL))

    def test_compact_window_keeps_buttons_and_multiline_status_visible(self):
        window = self.ui.window
        min_width, min_height = window.minsize()
        window.geometry(f'{min_width}x{min_height}+8+8')
        self.ui.status.set('Texto descartado no Aeris. O provedor pode já ter recebido a pergunta. '
                           'Revise destino e custos antes de enviar novamente.')
        self.root.update()
        for widget in (self.ui.output, self.ui.send_button, self.ui.cancel_button, self.ui.status_label):
            self.assertTrue(widget.winfo_ismapped())
        self.assertGreaterEqual(self.ui.status_label.winfo_height(), self.ui.status_label.winfo_reqheight())

    def test_redesign_route_opens_once_and_forwards_permission_revocation(self):
        from aeris.redesign3 import RedesignHub
        from aeris.theme import PALETTES
        original_palettes = {name: palette.copy() for name, palette in PALETTES.items()}

        def restore_palettes():
            for name, original in original_palettes.items():
                PALETTES[name].clear()
                PALETTES[name].update(original)

        self.addCleanup(restore_palettes)
        self.ui.close()
        hub = RedesignHub(self.root, self.hub.settings)
        hub.navigate('chat')
        conversation = hub.conversation
        conversation.open_external_chat()
        ui = conversation.external_window
        conversation.open_external_chat()
        self.assertIs(conversation.external_window, ui)
        hub.permissions.set(COMPANION_EXTERNAL, True)
        ui.key.set(KEY)
        ui.editor.insert('1.0', QUESTION)
        hub.permissions.set(COMPANION_EXTERNAL, False)
        self.assertEqual(ui.key.get(), '')
        self.assertEqual(self.text(ui.editor), '')
        conversation.clear_workspace()
        self.assertTrue(ui.closed)
        self.assertIsNone(conversation.external_window)
