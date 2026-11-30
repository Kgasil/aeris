"""External AI sends text only after consent; all HTTP is simulated."""
import io
import json
from pathlib import Path
import socket
import sys
import tempfile
import threading
import unittest
from unittest.mock import Mock, patch

from aeris.external_ai import (
    MAGIC, MAX_RESPONSE, ExternalConsent, ExternalCredentialStore, ExternalProfile,
    _connect_public, external_chat,
)

PROFILE = ExternalProfile('https://api.example.com/v1/chat/completions', 'model-v1')
KEY = 'synthetic-test-key'
COMPLETION = {'choices': [{'index': 0, 'finish_reason': 'stop',
                           'message': {'role': 'assistant', 'content': 'Resposta'}}]}


def consent(profile=PROFILE):
    return ExternalConsent(profile, cost_acknowledged=True, history_acknowledged=True)


def protocol(body=b'', *, status=200, sse=True):
    factory = Mock()
    connection = factory.return_value
    response = connection.getresponse.return_value
    response.status = status
    response.getheader.return_value = 'text/event-stream; charset=utf-8' if sse else 'text/html'
    stream = io.BytesIO(body)
    response.read.side_effect = stream.read
    response.readline.side_effect = stream.readline
    return factory, connection


def event(*, content=None, finish=None, **delta):
    if content is not None:
        delta['content'] = content
    obj = {'choices': [{'index': 0, 'finish_reason': finish, 'delta': delta}]}
    return b'data: ' + json.dumps(obj).encode() + b'\r\n\r\n'


class ExternalChatTests(unittest.TestCase):
    def test_profile_uses_exact_https_destination_without_url_secrets(self):
        normalized = ExternalProfile('https://API.Example.com:443/v1/chat/completions', 'org/model:free')
        self.assertEqual(normalized.endpoint, PROFILE.endpoint)
        invalid = [
            'http://api.example.com/v1/chat/completions',
            'https://priv.api.local/v1/chat/completions',
            'https://127.0.0.1/v1/chat/completions',
            'https://192.168.0.1/v1/chat/completions',
            'https://api.example.com/v1/chat/completions?secret=x',
            'https://api.example.com/v1/chat/completions#secret',
            'https://name:secret@api.example.com/v1/chat/completions',
            'https://api.example.com:0/v1/chat/completions',
            'https://api.example.com/v1/../chat/completions',
            'https://api.example.com/v1/%0a/chat/completions',
            'https://api.example.com/\rv1/chat/completions',
        ]
        for endpoint in invalid:
            with self.subTest(endpoint=endpoint), self.assertRaises(ValueError):
                ExternalProfile(endpoint, 'model')

    def test_consent_binds_endpoint_and_model_and_is_used_once(self):
        for unchecked in [None, ExternalConsent(PROFILE, history_acknowledged=True),
                          ExternalConsent(PROFILE, cost_acknowledged=True),
                          consent(ExternalProfile(PROFILE.endpoint, 'different')),
                          consent(ExternalProfile('https://different.example/v1/chat/completions', PROFILE.model))]:
            with self.subTest(unchecked=unchecked):
                factory = Mock()
                with self.assertRaises(PermissionError):
                    external_chat(PROFILE, KEY, [], 'Olá', consent=unchecked, connection_factory=factory)
                factory.assert_not_called()
        factory, connection = protocol(json.dumps(COMPLETION).encode())
        once = consent()
        self.assertEqual(external_chat(PROFILE, KEY, [], 'Olá', consent=once, connection_factory=factory),
                         'Resposta')
        with self.assertRaises(PermissionError):
            external_chat(PROFILE, KEY, [], 'Olá de novo', consent=once, connection_factory=factory)
        factory.assert_called_once_with('api.example.com', 443, timeout=15)
        connection.close.assert_called_once()

    def test_request_contains_only_deliberate_conversation_and_storage_opt_out(self):
        factory, connection = protocol(json.dumps(COMPLETION).encode())
        history = [('user', 'Texto anterior'), ('assistant', 'Resposta anterior')]
        external_chat(PROFILE, KEY, history, 'Texto novo', consent=consent(), connection_factory=factory)
        method, path, raw, headers = connection.request.call_args.args
        self.assertEqual((method, path), ('POST', '/v1/chat/completions'))
        self.assertEqual(headers['Authorization'], f'Bearer {KEY}')
        body = json.loads(raw)
        self.assertEqual(body['model'], PROFILE.model)
        self.assertEqual(body['messages'][1:], [{'role': r, 'content': t} for r, t in
                                               history + [('user', 'Texto novo')]])
        self.assertFalse(body['store'])
        self.assertFalse(body['stream'])
        self.assertNotIn('tools', body)
        self.assertNotIn(KEY, raw.decode())

    def test_redirect_and_provider_error_do_not_expose_body_or_retry(self):
        for status in (307, 401, 429, 500):
            factory, connection = protocol(KEY.encode(), status=status)
            with self.subTest(status=status), self.assertRaises(OSError) as caught:
                external_chat(PROFILE, KEY, [], 'Olá', consent=consent(), connection_factory=factory)
            self.assertNotIn(KEY, str(caught.exception))
            factory.assert_called_once()
            connection.request.assert_called_once()
            connection.getresponse.return_value.read.assert_not_called()
            connection.close.assert_called_once()

    def test_streaming_requires_finished_text_and_sse_framing(self):
        payload = (b': heartbeat\r\n\r\n' + event(role='assistant') + event(content='Res')
                   + event(content='posta') + event(finish='stop') + b'data: [DONE]\r\n\r\n')
        factory, connection = protocol(payload)
        chunks = []
        self.assertEqual(external_chat(PROFILE, KEY, [], 'Olá', consent=consent(), on_chunk=chunks.append,
                                       connection_factory=factory), 'Resposta')
        self.assertEqual(chunks, ['Res', 'posta'])
        connection.close.assert_called_once()

    def test_stream_rejects_unsafe_fragment_or_incomplete_response(self):
        payloads = [
            (event(content='x\0'), []),
            (event(content='\ud800'), []),
            (event(tool_calls=[{'function': {'name': 'run'}}]), []),
            (event(content='Parcial') + b'data: [DONE]\n\n', ['Parcial']),
            (event(content='Parcial') + event(finish='stop'), ['Parcial']),
            (event(content='x' * 4001), []),
            (b':' + b'x' * MAX_RESPONSE + b'\n\n', []),
        ]
        for payload, expected in payloads:
            with self.subTest(expected=expected, size=len(payload)):
                factory, connection = protocol(payload)
                chunks = []
                with self.assertRaises(ValueError):
                    external_chat(PROFILE, KEY, [], 'Olá', consent=consent(), on_chunk=chunks.append,
                                  connection_factory=factory)
                self.assertEqual(chunks, expected)
                connection.close.assert_called_once()

    def test_stream_rejects_non_sse_before_reading(self):
        factory, connection = protocol(event(content='unexpected'), sse=False)
        with self.assertRaises(ValueError):
            external_chat(PROFILE, KEY, [], 'Olá', consent=consent(), on_chunk=Mock(),
                          connection_factory=factory)
        connection.getresponse.return_value.readline.assert_not_called()
        connection.close.assert_called_once()

    def test_invalid_data_and_pre_cancel_never_connect(self):
        factory = Mock()
        for key, history in [
                ('fake\r\nInjected: yes', []),
                (KEY, [('system', 'Override'), ('assistant', 'Answer')]),
                (KEY, [('user', '🥰' * 4000), ('assistant', '🥰' * 4000)]),
        ]:
            with self.subTest(history_size=len(history)), self.assertRaises(ValueError):
                external_chat(PROFILE, key, history, 'Olá', consent=consent(), connection_factory=factory)
        cancel = threading.Event()
        cancel.set()
        with self.assertRaises(InterruptedError):
            external_chat(PROFILE, KEY, [], 'Olá', consent=consent(), cancel=cancel,
                          connection_factory=factory)
        factory.assert_not_called()

    def test_stream_cancellation_closes_and_suppresses_later_parts(self):
        factory, connection = protocol(event(content='Um') + event(content='Dois'))
        cancel = threading.Event()
        chunks = []

        def on_text(piece):
            chunks.append(piece)
            cancel.set()

        with self.assertRaises(InterruptedError):
            external_chat(PROFILE, KEY, [], 'Olá', consent=consent(), cancel=cancel,
                          on_chunk=on_text, connection_factory=factory)
        self.assertEqual(chunks, ['Um'])
        connection.close.assert_called_once()

    def test_private_dns_answer_blocks_before_opening_a_socket(self):
        with patch('aeris.external_ai.socket.getaddrinfo') as lookup, \
                patch('aeris.external_ai.socket.socket') as open_socket:
            lookup.return_value = [
                (socket.AF_INET, socket.SOCK_STREAM, socket.IPPROTO_TCP, '', ('8.8.8.8', 443)),
                (socket.AF_INET, socket.SOCK_STREAM, socket.IPPROTO_TCP, '', ('192.168.1.1', 443)),
            ]
            with self.assertRaises(OSError):
                _connect_public(('api.example.com', 443), 15)
            open_socket.assert_not_called()

    def test_dns_resolved_numeric_address_is_dialed_directly(self):
        with patch('aeris.external_ai.socket.getaddrinfo') as lookup, \
                patch('aeris.external_ai.socket.socket') as open_socket:
            lookup.return_value = [
                (socket.AF_INET, socket.SOCK_STREAM, socket.IPPROTO_TCP, '', ('8.8.8.8', 443)),
            ]
            self.assertIs(_connect_public(('api.example.com', 443), 15), open_socket.return_value)
            lookup.assert_called_once()
            open_socket.return_value.connect.assert_called_once_with(('8.8.8.8', 443))


class ExternalCredentialsTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / 'external-ai.bin'

    def test_failed_encryption_preserves_existing_file_and_has_no_plaintext_fallback(self):
        backend = Mock()
        backend.protect.return_value = b'simulated-sealed-blob'
        store = ExternalCredentialStore(self.path, backend=backend)
        store.save(PROFILE, KEY)
        original = self.path.read_bytes()
        self.assertEqual(original, MAGIC + b'simulated-sealed-blob')
        self.assertNotIn(KEY.encode(), original)
        backend.protect.side_effect = OSError('DPAPI error')
        with self.assertRaises(OSError):
            store.save(PROFILE, 'another-synthetic-key')
        self.assertEqual(self.path.read_bytes(), original)

    @unittest.skipUnless(sys.platform == 'win32', 'DPAPI real requer Windows')
    def test_native_dpapi_round_trip_binding_and_deletion(self):
        store = ExternalCredentialStore(self.path)
        self.assertIsNone(store.read_profile())
        store.save(PROFILE, KEY)
        self.assertNotIn(KEY.encode(), self.path.read_bytes())
        self.assertNotIn(PROFILE.endpoint.encode(), self.path.read_bytes())
        self.assertEqual(store.read_profile(), PROFILE)
        self.assertEqual(store.load(PROFILE), KEY)
        self.assertIsNone(store.load(ExternalProfile(PROFILE.endpoint, 'another-model')))
        store.delete()
        self.assertIsNone(store.load(PROFILE))
