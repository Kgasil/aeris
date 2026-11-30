"""Consent-based Windows AI setup. No shell, cloud, public listener or device access.

Downloads use Windows Package Manager's official manifest/hash validation and
Ollama's own model registry. A private model store and a separate loopback
listener avoid changing or stopping another Ollama installation.
"""
import http.client
import json
import re
import os
from pathlib import Path
import shutil
import socket
import subprocess
import tempfile
import threading
import time

from aeris.safe_input import bounded_read, strict_json
from aeris.model_catalog import MODEL_BY_TAG
from aeris.setup_lifecycle import Inventory, safe_private_path, validate_private_model_tree

MODELS = {tag: spec.minimum_disk_gib for tag, spec in MODEL_BY_TAG.items()}
DEFAULT_PORT = 11434
MANAGED_PORT = 11435
_port = DEFAULT_PORT


def local_port():
    return _port


def select_managed():
    global _port
    _port = MANAGED_PORT


def reset_endpoint():
    global _port
    _port = DEFAULT_PORT


def load_choice(path):
    try:
        data = strict_json(bounded_read(Path(path), 1024), 1024)
        model = data.get('model') if isinstance(data, dict) else None
        return model if isinstance(model, str) and model in MODELS else None
    except (OSError, ValueError, TypeError):
        return None


def save_choice(path, model):
    if model not in MODELS:
        raise ValueError('Modelo não permitido.')
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = None
    try:
        with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=path.parent, delete=False) as f:
            tmp = Path(f.name)
            json.dump({'model': model}, f)
        os.replace(tmp, path)
    finally:
        if tmp is not None:
            tmp.unlink(missing_ok=True)


def check_cancel(cancel):
    if cancel.is_set():
        raise InterruptedError('Configuração cancelada. Você pode tentar novamente.')


def wait_command(argv, env, cancel, seconds):
    check_cancel(cancel)
    p = subprocess.Popen([str(a) for a in argv], env=env, stdin=subprocess.DEVNULL,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                         creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    deadline = time.monotonic() + seconds
    try:
        while p.poll() is None:
            check_cancel(cancel)
            if time.monotonic() >= deadline:
                raise TimeoutError('Tempo limite da instalação ou download atingido.')
            cancel.wait(.25)
        if p.returncode != 0:
            raise OSError('O instalador ou download retornou erro. Confira a conexão e os alertas do Windows.')
    finally:
        if p.poll() is None:
            p.terminate()
            try:
                p.wait(timeout=5)
            except subprocess.TimeoutExpired:
                p.kill()
                p.wait(timeout=5)


def pull_model(model,cancel,progress,*,connection_factory=http.client.HTTPConnection):
    """Read official local pull events. Percent refers to a single reported layer."""
    if model not in MODELS: raise ValueError('Modelo não permitido.')
    check_cancel(cancel)
    conn=connection_factory('127.0.0.1',MANAGED_PORT,timeout=30)
    deadline=time.monotonic()+7200
    last=0.0
    try:
        conn.request('POST','/api/pull',json.dumps({'model':model,'stream':True,'insecure':False}).encode(),{'Content-Type':'application/json'})
        response=conn.getresponse()
        if response.status!=200: raise OSError('Ollama não iniciou o download.')
        while True:
            check_cancel(cancel)
            if time.monotonic()>deadline: raise TimeoutError('Tempo limite do download atingido.')
            raw=response.readline(16385)
            if not raw: raise OSError('Download interrompido antes da confirmação.')
            event=strict_json(raw,16384)
            if not isinstance(event,dict) or event.get('error') or not isinstance(event.get('status'),str):
                raise OSError('Ollama reportou falha no download.')
            check_cancel(cancel)
            status=event['status']
            if status=='success':
                progress(('download','Modelo baixado e confirmado pelo Ollama.',None,None)); return
            digest=event.get('digest')
            total=event.get('total'); completed=event.get('completed',0)
            measured=(isinstance(digest,str) and re.fullmatch(r'sha256:[0-9a-f]{64}',digest)
                      and type(total) is int and type(completed) is int and 0<total<=2**50 and 0<=completed<=total)
            now=time.monotonic()
            if now-last>=.2 or measured and completed==total:
                if measured:
                    progress(('download','Baixando camada '+digest[7:19],completed,total))
                else:
                    progress(('download','Preparando ou verificando arquivos do modelo…',None,None))
                last=now
    finally:
        conn.close()


def installed_executable(local_appdata):
    # Do not launch an arbitrary PATH executable or download a script.
    exe = Path(local_appdata) / 'Programs' / 'Ollama' / 'ollama.exe'
    return exe if exe.is_file() else None


def runtime_env(model_dir):
    env = {k:v for k,v in os.environ.items() if not k.upper().startswith('OLLAMA_')}
    env.update(OLLAMA_NO_CLOUD='1', OLLAMA_HOST='127.0.0.1:11435',
               OLLAMA_MODELS=str(model_dir), OLLAMA_NUM_PARALLEL='1',
               OLLAMA_MAX_LOADED_MODELS='1')
    return env


class ManagedRuntime:
    def __init__(self, settings_path):
        self.inventory = Inventory(settings_path)
        self.root = Path(settings_path).parent / 'local-ai'
        self.choice = self.root / 'choice.json'
        self.models = self.root / 'models'
        self.process = None
        self.lock = threading.Lock()

    def _available_port(self):
        with socket.socket() as sock:
            sock.bind(('127.0.0.1', MANAGED_PORT))

    def _server_version(self):
        conn = http.client.HTTPConnection('127.0.0.1', MANAGED_PORT, timeout=2)
        try:
            conn.request('GET','/api/version')
            reply = conn.getresponse()
            obj = strict_json(reply.read(1025),1024)
            if reply.status == 200 and isinstance(obj, dict):
                version = obj.get('version')
                if isinstance(version, str) and re.fullmatch(r'\d{1,3}\.\d{1,3}\.\d{1,3}(?:[-+][A-Za-z0-9.-]+)?', version):
                    return version
        except (OSError, ValueError, http.client.HTTPException):
            return None
        finally:
            conn.close()

    def close(self):
        with self.lock:
            p, self.process = self.process, None
            if p is not None and p.poll() is None:
                p.terminate()
                try:
                    p.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    p.kill()
                    p.wait(timeout=3)

    def remove_model(self, model, *, connection_factory=http.client.HTTPConnection):
        """Remove a known model only on the Aeris-owned server and model store."""
        if model not in MODELS or self.inventory.read().get('private-models') != 'exclusive':
            raise ValueError('O Aeris não confirmou a propriedade deste modelo.')
        with self.lock:
            if self.process is None or self.process.poll() is not None or local_port() != MANAGED_PORT:
                raise OSError('Inicie a IA gerenciada pelo Aeris para remover um modelo.')
            validate_private_model_tree(self.models)
            safe_private_path(self.choice)
            connection = connection_factory('127.0.0.1', MANAGED_PORT, timeout=10)
            try:
                body = json.dumps({'model': model}).encode()
                connection.request('DELETE', '/api/delete', body, {'Content-Type': 'application/json'})
                if connection.getresponse().status != 200:
                    raise OSError('O Ollama não confirmou a remoção do modelo.')
            finally:
                connection.close()
        if load_choice(self.choice) == model:
            self.choice.unlink(missing_ok=True)

    def prepare(self, model, cancel, progress, *, download):
        if os.name != 'nt':
            raise OSError('A configuração integrada está disponível no Windows.')
        if model not in MODELS:
            raise ValueError('Modelo não permitido.')
        local = os.environ.get('LOCALAPPDATA')
        if not local:
            raise OSError('Pasta local do Windows indisponível.')
        check_cancel(cancel)
        progress(('check','Verificando instalação e espaço disponível…',None,None))
        safe_private_path(self.root)
        safe_private_path(self.models)
        new_store=not self.root.exists()
        self.models.mkdir(parents=True, exist_ok=True)
        if new_store: self.inventory.record('private-models','exclusive')
        env = runtime_env(self.models)
        exe = installed_executable(local)
        if exe is not None and 'ollama' not in self.inventory.read():
            self.inventory.record('ollama','preexisting')
        if exe is None:
            if not download:
                raise OSError('Ollama não encontrado. Clique Preparar IA para reinstalar.')
            winget = Path(local)/'Microsoft'/'WindowsApps'/'winget.exe'
            if not winget.is_file():
                raise OSError('Windows Package Manager indisponível. Abra a fonte oficial do Ollama ou instale o App Installer pela Microsoft Store.')
            progress(('install','Instalando Ollama pelo WinGet · percentual não informado.',None,None))
            self.inventory.record('ollama','requested')
            wait_command([winget,'install','--id','Ollama.Ollama','--exact','--source','winget',
                          '--scope','user','--silent','--disable-interactivity',
                          '--accept-source-agreements','--accept-package-agreements'],
                         env,cancel,1800)
            exe = installed_executable(local)
            if exe is None:
                self.inventory.record('ollama','incomplete')
                raise OSError('Instalação não localizada. Confira o Ollama e tente novamente.')
            self.inventory.record('ollama','confirmed')
        check_cancel(cancel)
        select_managed()  # Fail closed on the managed endpoint, never fall back to the other server.
        try:
            progress(('start','Iniciando servidor de IA local, sem nuvem…',None,None))
            with self.lock:
                check_cancel(cancel)
                if self.process is None or self.process.poll() is not None:
                    self._available_port()  # Never reuse a listener owned by another process.
                    self.process = subprocess.Popen([str(exe),'serve'],env=env,
                        stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,
                        creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
                p = self.process
            deadline = time.monotonic()+45
            version = self._server_version()
            while version is None:
                check_cancel(cancel)
                if p.poll() is not None or time.monotonic() >= deadline:
                    raise OSError('O servidor local não iniciou. Confira o Ollama e tente novamente.')
                cancel.wait(.5)
                version = self._server_version()
            if p.poll() is not None:
                raise OSError('O servidor local terminou inesperadamente.')
            minimum = MODEL_BY_TAG[model].minimum_ollama
            if minimum is not None:
                current = tuple(int(part) for part in re.match(r'\d+\.\d+\.\d+', version)[0].split('.'))
                required = tuple(int(part) for part in minimum.split('.'))
                if current < required:
                    raise OSError(f'Atualize o Ollama. {model} exige a versão {minimum} ou superior.')
            from aeris.screen_context import installed_models
            if model not in installed_models():
                if not download:
                    raise OSError('Modelo ausente. Clique Preparar IA para baixá-lo.')
                if shutil.disk_usage(self.models).free < MODELS[model]*1024**3:
                    raise OSError('Espaço insuficiente. Libere espaço ou escolha um modelo menor.')
                progress(('download','Solicitando modelo ao Ollama…',None,None))
                pull_model(model,cancel,progress)
            check_cancel(cancel)
            if model not in installed_models() or p.poll() is not None:
                raise OSError('O modelo local não foi confirmado.')
            if download:
                from aeris.ready import test_model_response, TEST_PROMPT
                from aeris.companion import chat
                progress(('test','Testando: '+TEST_PROMPT,None,None))
                started=time.monotonic()
                answer=test_model_response(model,chat_fn=lambda m,h,t:chat(m,h,t,on_chunk=lambda _:None,cancel=cancel))
                progress(('test',f'Resposta em {time.monotonic()-started:.1f}s: '+answer[:240],None,None))
                check_cancel(cancel)
                save_choice(self.choice,model)
            return model
        except BaseException:
            self.close()
            raise
