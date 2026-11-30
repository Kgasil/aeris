from types import SimpleNamespace
import tkinter as tk
import unittest
from unittest.mock import patch

from aeris.permissions import CAPABILITIES, Permissions, SEARCH_CAPTURE
from aeris.permissions_ui import PermissionsWindow


class BulkPermissionTests(unittest.TestCase):
    def setUp(self):
        root = tk.Tk()
        self.addCleanup(root.destroy)
        root.withdraw()
        self.permissions = Permissions()
        settings = SimpleNamespace(appearance=SimpleNamespace(theme='Escuro'))
        self.window = PermissionsWindow(SimpleNamespace(root=root, permissions=self.permissions,
                                                        settings=settings))

    def test_bulk_actions_require_confirmation_and_keep_other_sessions_isolated(self):
        with patch('aeris.permissions_ui.ask_confirmation', return_value=False):
            self.window.grant_all_button.invoke()
        self.assertFalse(any(self.permissions.allowed(key) for key in CAPABILITIES))
        with patch('aeris.permissions_ui.ask_confirmation', return_value=True) as confirm:
            self.window.grant_all_button.invoke()
            self.assertTrue(all(self.permissions.allowed(key) for key in CAPABILITIES))
            self.assertIn('microfone', confirm.call_args.args[3])
            self.assertFalse(Permissions().allowed(SEARCH_CAPTURE))
        with patch('aeris.permissions_ui.ask_confirmation', return_value=False):
            self.window.revoke_all_button.invoke()
        self.assertTrue(self.permissions.allowed(SEARCH_CAPTURE))
        with patch('aeris.permissions_ui.ask_confirmation', return_value=True):
            self.window.revoke_all_button.invoke()
        self.assertFalse(any(self.permissions.allowed(key) for key in CAPABILITIES))

    def test_dialog_rejects_permission_change_before_confirmation_returns(self):
        def update(*_):
            self.permissions.set(SEARCH_CAPTURE, True)
            return True
        with patch('aeris.permissions_ui.ask_confirmation', side_effect=update):
            self.window.grant_all_button.invoke()
        self.assertEqual(sum(self.permissions.allowed(key) for key in CAPABILITIES), 1)
        self.assertIn('Permissões alteradas', self.window.status.get())
