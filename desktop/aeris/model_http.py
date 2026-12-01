"""Interruptible reads for the local Ollama transport."""
from http.client import HTTPConnection
import io
import select
from time import monotonic


class _ModelReadSocket:
    """Give HTTPResponse a buffered reader with a cancellable raw read."""

    def __init__(self, sock, cancel, deadline):
        self.sock = sock
        self.cancel = cancel
        self.deadline = deadline

    def makefile(self, mode):
        self.sock.setblocking(False)
        stream = self.sock.makefile(mode, buffering=0)
        return io.BufferedReader(_ModelReader(self.sock, stream, self.cancel, self.deadline))


class _ModelReader(io.RawIOBase):
    def __init__(self, sock, stream, cancel, deadline):
        super().__init__()
        self.sock = sock
        self.stream = stream
        self.cancel = cancel
        self.deadline = deadline

    def readable(self):
        return True

    def readinto(self, buffer):
        if not buffer:
            return 0
        while True:
            if self.cancel is not None and self.cancel.is_set():
                raise InterruptedError('Solicitação interrompida.')
            remaining = self.deadline - monotonic()
            if remaining <= 0:
                raise TimeoutError('Tempo limite da resposta atingido.')
            readable, _, _ = select.select([self.sock], [], [], min(0.05, remaining))
            if readable:
                size = self.stream.readinto(buffer)
                if size is not None:
                    return size

    def close(self):
        try:
            self.stream.close()
        finally:
            super().close()


def make_response_interruptible(connection, cancel, deadline):
    """Keep http.client parsing and use polling only while reading the reply."""
    if not isinstance(connection, HTTPConnection):
        return
    response_class = connection.response_class

    def response(sock, *args, **kwargs):
        return response_class(_ModelReadSocket(sock, cancel, deadline), *args, **kwargs)

    connection.response_class = response
