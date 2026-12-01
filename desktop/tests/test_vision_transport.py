from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from queue import Queue
import struct
from threading import Event, Thread
import unittest
from unittest.mock import Mock, patch

from aeris.screen_context import describe_screen


PNG_HEADER = b'\x89PNG\r\n\x1a\n' + struct.pack('>I', 13) + b'IHDR' + struct.pack('>II', 1, 1)


class VisionTransportTests(unittest.TestCase):
    def test_cancelled_request_never_connects(self):
        cancel = Event()
        cancel.set()
        connection = Mock()
        with self.assertRaises(InterruptedError):
            describe_screen('local-vision', 'Teste', PNG_HEADER,
                            connection_factory=connection, cancel=cancel)
        connection.assert_not_called()

    def test_cancellation_releases_request_while_reply_is_blocked(self):
        for send_headers in (False, True):
            with self.subTest(send_headers=send_headers):
                self.exercise_waiting_connection(send_headers)

    def test_response_wait_has_an_overall_deadline(self):
        with patch('aeris.screen_context.STREAM_WAIT_SECONDS', 0.25):
            self.exercise_waiting_connection(True, cancel_request=False)

    def exercise_waiting_connection(self, send_headers, *, cancel_request=True):
        waiting, cancel, release = Event(), Event(), Event()
        outcome = Queue()

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                self.rfile.read(int(self.headers['Content-Length']))
                if send_headers:
                    self.send_response(200)
                    self.send_header('Content-Length', '120')
                    self.end_headers()
                waiting.set()
                release.wait(5)

            def log_message(self, *_):
                pass

        with ThreadingHTTPServer(('127.0.0.1', 0), Handler) as server:
            server_thread = Thread(target=server.serve_forever, daemon=True)
            server_thread.start()

            def connect(host, _port, timeout):
                self.assertEqual(host, '127.0.0.1')
                return HTTPConnection(host, server.server_port, timeout=timeout)

            def analyze():
                try:
                    outcome.put(describe_screen('local-vision', 'Teste', PNG_HEADER,
                                                connection_factory=connect, cancel=cancel))
                except Exception as error:
                    outcome.put(error)

            worker = Thread(target=analyze, daemon=True)
            worker.start()
            try:
                self.assertTrue(waiting.wait(2))
                if cancel_request:
                    cancel.set()
                self.assertIsInstance(outcome.get(timeout=2),
                                      InterruptedError if cancel_request else TimeoutError)
            finally:
                release.set()
                server.shutdown()
                worker.join(timeout=2)
                server_thread.join(timeout=2)

    def test_reads_a_complete_http_reply(self):
        payload = b'{"done":true,"message":{"role":"assistant","content":"Uma figura."}}'

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                self.rfile.read(int(self.headers['Content-Length']))
                self.send_response(200)
                self.send_header('Content-Length', str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)

            def log_message(self, *_):
                pass

        with ThreadingHTTPServer(('127.0.0.1', 0), Handler) as server:
            thread = Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                reply = describe_screen('local-vision', 'Teste', PNG_HEADER,
                                        connection_factory=lambda host, _, timeout:
                                        HTTPConnection(host, server.server_port, timeout=timeout))
                self.assertEqual(reply, 'Uma figura.')
            finally:
                server.shutdown()
                thread.join(timeout=2)
