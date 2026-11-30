"""Explicit, text-only requests to an optional OpenAI-compatible HTTPS API."""
from dataclasses import dataclass, field
import http.client
import ipaddress
import json
import os
from pathlib import Path
import re
import socket
import ssl
import tempfile
import threading
import time
from urllib.parse import urlsplit, urlunsplit

from aeris.companion import MAX_HISTORY, MAX_MESSAGE, MAX_RESPONSE, SYSTEM, validate_message
from aeris.dpapi import WindowsDPAPI
from aeris.safe_input import bounded_read, strict_json
from aeris.setup_lifecycle import safe_private_path

MAGIC = b'AERIS-EXTERNAL-AI-1\0'
MAX_CREDENTIAL_FILE = 16 * 1024
MAX_REQUEST_BYTES = 24 * 1024
SOCKET_TIMEOUT = 15
STREAM_TIMEOUT = 90
DOMAIN_LABEL = re.compile(r'[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?')
API_PATH = re.compile(r'(?:/[a-zA-Z0-9_.~-]+)+/chat/completions|/chat/completions')
MODEL_NAME = re.compile(r'[a-zA-Z0-9][a-zA-Z0-9._:/-]{0,127}')
API_KEY = re.compile(r'[\x21-\x7e]{1,1024}')


@dataclass(frozen=True)
class ExternalProfile:
    endpoint: str
    model: str

    def __post_init__(self):
        if (not isinstance(self.endpoint, str) or len(self.endpoint) > 512
                or any(not 33 <= ord(char) <= 126 for char in self.endpoint)
                or any(char in self.endpoint for char in '\\?#@')):
            raise ValueError('Informe o endereço HTTPS completo de chat do provedor.')
        try:
            parsed = urlsplit(self.endpoint)
            port = parsed.port
        except ValueError:
            raise ValueError('Endereço do provedor inválido.') from None
        host = parsed.hostname or ''
        if (parsed.scheme != 'https' or '.' not in host or len(host) > 253
                or not all(DOMAIN_LABEL.fullmatch(part) for part in host.split('.'))
                or host.endswith(('.local', '.localhost', '.internal'))
                or parsed.netloc.endswith(':') or port == 0
                or not API_PATH.fullmatch(parsed.path)
                or any(part in {'.', '..'} for part in parsed.path.split('/'))):
            raise ValueError('Use um endereço HTTPS público que termine em /chat/completions.')
        try:
            address = ipaddress.ip_address(host)
        except ValueError:
            address = None
        if address is not None and not public_address(address):
            raise ValueError('Use um endereço HTTPS público.')
        if not isinstance(self.model, str) or not MODEL_NAME.fullmatch(self.model):
            raise ValueError('Informe um identificador de modelo válido do provedor.')
        authority = host if port in (None, 443) else f'{host}:{port}'
        object.__setattr__(self, 'endpoint', urlunsplit(('https', authority, parsed.path, '', '')))


@dataclass(frozen=True)
class ExternalConsent:
    profile: ExternalProfile
    cost_acknowledged: bool = False
    history_acknowledged: bool = False
    _lock: object = field(default_factory=threading.Lock, init=False, repr=False, compare=False)
    _used: bool = field(default=False, init=False, repr=False, compare=False)

    def consume(self, profile):
        with self._lock:
            if (self._used or self.profile != profile or self.cost_acknowledged is not True
                    or self.history_acknowledged is not True):
                raise PermissionError('Confirme este envio, os dados compartilhados e os possíveis custos.')
            object.__setattr__(self, '_used', True)


def validate_key(key):
    if not isinstance(key, str) or not API_KEY.fullmatch(key):
        raise ValueError('Informe uma chave de API válida, sem espaços ou quebras de linha.')
    return key


class ExternalCredentialStore:
    """A single atomic, user-scoped DPAPI record bound to the exact destination."""

    def __init__(self, path, backend=None):
        self.path = Path(path)
        self._backend = backend

    def _dpapi(self):
        return self._backend if self._backend is not None else WindowsDPAPI()

    def _read(self):
        try:
            raw = bounded_read(safe_private_path(self.path), MAX_CREDENTIAL_FILE)
        except FileNotFoundError:
            return None
        if not raw.startswith(MAGIC) or raw == MAGIC:
            raise ValueError('Credencial do provedor inválida.')
        data = strict_json(self._dpapi().unprotect(raw[len(MAGIC):]), MAX_CREDENTIAL_FILE)
        if type(data) is not dict or set(data) != {'endpoint', 'model', 'key'}:
            raise ValueError('Credencial do provedor inválida.')
        return ExternalProfile(data['endpoint'], data['model']), validate_key(data['key'])

    def read_profile(self):
        saved = self._read()
        return saved[0] if saved else None

    def load(self, profile):
        saved = self._read()
        return saved[1] if saved and saved[0] == profile else None

    def save(self, profile, key):
        data = json.dumps({'endpoint': profile.endpoint, 'model': profile.model,
                           'key': validate_key(key)}, ensure_ascii=True).encode()
        sealed = self._dpapi().protect(data)
        if not sealed or len(MAGIC) + len(sealed) > MAX_CREDENTIAL_FILE:
            raise ValueError('Não foi possível proteger a credencial do provedor.')
        path = safe_private_path(self.path)
        path.parent.mkdir(parents=True, exist_ok=True)
        temp = None
        try:
            with tempfile.NamedTemporaryFile(dir=path.parent, prefix='.external-ai-', delete=False) as stream:
                temp = Path(stream.name)
                stream.write(MAGIC + sealed)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temp, safe_private_path(path))
        finally:
            if temp is not None:
                temp.unlink(missing_ok=True)

    def delete(self):
        safe_private_path(self.path).unlink(missing_ok=True)


def public_address(address):
    return address.is_global and not address.is_multicast and not address.is_reserved


def _connect_public(address, timeout, source_address=None):
    # Resolve once, validate the numeric addresses, and dial those same addresses.
    # HTTPSConnection still verifies the certificate against the original hostname.
    records = socket.getaddrinfo(*address, type=socket.SOCK_STREAM, proto=socket.IPPROTO_TCP)
    if not records or any(not public_address(ipaddress.ip_address(target[0]))
                          for _, _, _, _, target in records):
        raise OSError('O provedor precisa resolver apenas para endereços públicos.')
    for family, kind, protocol, _, target in records:
        sock = socket.socket(family, kind, protocol)
        try:
            sock.settimeout(timeout)
            if source_address is not None:
                sock.bind(source_address)
            sock.connect(target)
            return sock
        except OSError:
            sock.close()
    raise OSError('Não foi possível conectar ao provedor.')


def _https_connection(host, port, *, timeout):
    conn = http.client.HTTPSConnection(host, port, timeout=timeout)
    conn._create_connection = _connect_public
    return conn


def _messages(history, text):
    if not isinstance(history, (tuple, list)) or len(history) > MAX_HISTORY or len(history) % 2:
        raise ValueError('Histórico inválido.')
    result = [{'role': 'system', 'content': SYSTEM}]
    for index, turn in enumerate(history):
        role = 'user' if index % 2 == 0 else 'assistant'
        if not isinstance(turn, (tuple, list)) or len(turn) != 2 or turn[0] != role:
            raise ValueError('Histórico inválido.')
        result.append({'role': role, 'content': validate_message(turn[1])})
    result.append({'role': 'user', 'content': validate_message(text)})
    return result


def _check_cancel(cancel):
    if cancel is not None and cancel.is_set():
        raise InterruptedError('Solicitação interrompida.')


def _choice(raw):
    try:
        payload = strict_json(raw, MAX_RESPONSE)
    except ValueError:
        raise ValueError('Resposta inválida do provedor externo.') from None
    choices = payload.get('choices') if isinstance(payload, dict) and not payload.get('error') else None
    if (not isinstance(choices, list) or len(choices) != 1 or not isinstance(choices[0], dict)
            or choices[0].get('index', 0) != 0):
        raise ValueError('Resposta inválida do provedor externo.')
    return choices[0]


def _content(message):
    if (not isinstance(message, dict) or message.get('role', 'assistant') != 'assistant'
            or message.get('tool_calls') or message.get('function_call') or message.get('refusal')):
        raise ValueError('O provedor não retornou uma resposta de texto utilizável.')
    value = message.get('content')
    if value is None:
        return ''
    if not isinstance(value, str) or '\0' in value:
        raise ValueError('Resposta inválida do provedor externo.')
    try:
        value.encode('utf-8')
    except UnicodeError:
        raise ValueError('Resposta inválida do provedor externo.') from None
    return value


def _read_result(response, cancel):
    raw = response.read(MAX_RESPONSE + 1)
    _check_cancel(cancel)
    choice = _choice(raw)
    if choice.get('finish_reason') != 'stop':
        raise ValueError('O provedor não concluiu a resposta.')
    return validate_message(_content(choice.get('message')))


def _read_sse(response, on_chunk, cancel, deadline):
    received = chars = 0
    parts = []
    data = []
    finished = False
    while True:
        _check_cancel(cancel)
        if time.monotonic() > deadline:
            raise TimeoutError('Tempo limite do provedor externo atingido.')
        raw = response.readline(MAX_RESPONSE - received + 1)
        if not raw:
            raise ValueError('O provedor encerrou o envio antes de concluir a resposta.')
        received += len(raw)
        if received > MAX_RESPONSE:
            raise ValueError('Resposta acima do limite.')
        line = raw.rstrip(b'\r\n')
        if line.startswith(b'data:'):
            data.append(line[5:].removeprefix(b' '))
        if line or not data:
            continue
        packet = b'\n'.join(data)
        data.clear()
        _check_cancel(cancel)
        if time.monotonic() > deadline:
            raise TimeoutError('Tempo limite do provedor externo atingido.')
        if packet == b'[DONE]':
            if not finished:
                raise ValueError('O provedor não concluiu a resposta.')
            return validate_message(''.join(parts))
        choice = _choice(packet)
        piece = _content(choice.get('delta'))
        finish = choice.get('finish_reason')
        if finished or finish not in (None, 'stop'):
            raise ValueError('O provedor não concluiu a resposta de texto.')
        chars += len(piece)
        if chars > MAX_MESSAGE:
            raise ValueError('Resposta acima do limite.')
        if piece:
            parts.append(piece)
            on_chunk(piece)
        finished = finish == 'stop'


def external_chat(profile, key, history, text, *, consent, on_chunk=None, cancel=None,
                  connection_factory=_https_connection):
    """Send one confirmed request, without redirects, retries or a fallback provider."""
    if not isinstance(profile, ExternalProfile) or not isinstance(consent, ExternalConsent):
        raise PermissionError('Confirme o envio ao provedor externo.')
    key = validate_key(key)
    streaming = on_chunk is not None
    request = json.dumps({'model': profile.model, 'messages': _messages(history, text),
                          'stream': streaming, 'max_completion_tokens': 512, 'store': False},
                         ensure_ascii=False).encode('utf-8')
    if len(request) > MAX_REQUEST_BYTES:
        raise ValueError('Histórico e mensagem excedem o limite da solicitação externa.')
    _check_cancel(cancel)
    consent.consume(profile)
    address = urlsplit(profile.endpoint)
    conn = connection_factory(address.hostname, address.port or 443, timeout=SOCKET_TIMEOUT)
    headers = {'Content-Type': 'application/json', 'Authorization': f'Bearer {key}',
               'Accept': 'text/event-stream' if streaming else 'application/json'}
    deadline = time.monotonic() + STREAM_TIMEOUT
    response = None
    try:
        _check_cancel(cancel)
        conn.request('POST', address.path, request, headers)
        response = conn.getresponse()
        _check_cancel(cancel)
        if response.status != 200:
            raise OSError('O provedor externo recusou a solicitação. Confira endereço, chave e modelo.')
        if streaming:
            content_type = (response.getheader('Content-Type') or '').split(';', 1)[0].strip().lower()
            if content_type != 'text/event-stream':
                raise ValueError('O provedor não retornou o fluxo de texto esperado.')
            return _read_sse(response, on_chunk, cancel, deadline)
        return _read_result(response, cancel)
    except (http.client.HTTPException, ssl.SSLError):
        raise OSError('Falha de comunicação com o provedor externo.') from None
    finally:
        try:
            if response is not None:
                response.close()
        finally:
            conn.close()
