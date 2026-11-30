"""Optional local conversation and explicit Windows speech. No model-driven execution."""
import http.client
import json
import re
import os
import socket
import subprocess
import threading
import time
from pathlib import Path
from aeris.safe_input import strict_json
from aeris.ai_setup import local_port

MAX_MESSAGE=4000
MAX_HISTORY=12
MAX_RESPONSE=256*1024
MAX_HISTORY_BYTES = 8_000
MAX_STREAM_EVENTS = 4_096
STREAM_WAIT_SECONDS = 180
SYSTEM='Você é Aeris, um assistente de IA profissional e amigável. Responda em português quando apropriado. Não simule vínculo romântico ou dependência. Não afirme ter executado ações, acessado arquivos ou ter memória fora desta conversa. Não possui ferramentas. Para ações, oriente o usuário a revisar o comando no Copilot.'

def validate_message(text):
    if not isinstance(text,str) or not text.strip() or len(text)>MAX_MESSAGE or '\0' in text:
        raise ValueError('Digite de 1 a 4.000 caracteres válidos.')
    return text.strip()

def watch_stream_connection(connection, request_socket, cancel, finished, deadline):
    """Wake a blocked streaming HTTP read on cancellation or overall timeout."""
    while not finished.wait(0.05):
        if not (cancel is not None and cancel.is_set()) and time.monotonic() < deadline:
            continue
        active_socket = request_socket[0] or connection.sock
        if active_socket is not None:
            try:
                active_socket.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass

def chat(model, history, text, *, connection_factory=http.client.HTTPConnection, system=SYSTEM,
         on_chunk=None, cancel=None, keep_warm=True, on_metrics=None):
    if not isinstance(model,str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}',model) or 'cloud' in model.lower():
        raise ValueError('Informe o nome de um modelo instalado localmente, sem cloud.')
    if len(history)>MAX_HISTORY or len(history)%2: raise ValueError('Histórico inválido.')
    messages=[{'role':'system','content':system}]
    for i,(role,content) in enumerate(history):
        if role!=('user' if i%2==0 else 'assistant'): raise ValueError('Histórico inválido.')
        messages.append({'role':role,'content':validate_message(content)})
    current = validate_message(text)
    budget = MAX_HISTORY_BYTES - len(current.encode('utf-8')) - len(system.encode('utf-8'))
    history_size = sum(len(message['content'].encode('utf-8')) for message in messages[1:])
    while len(messages) > 1 and history_size > budget:
        history_size -= sum(len(message['content'].encode('utf-8')) for message in messages[1:3])
        del messages[1:3]
    messages.append({'role':'user','content':current})
    streaming=on_chunk is not None
    if cancel is not None and cancel.is_set(): raise InterruptedError('Solicitação interrompida.')
    body=json.dumps(dict(model=model,messages=messages,stream=streaming,keep_alive='2m' if streaming and keep_warm else 0,options={'num_predict':512,'num_ctx':4096}),ensure_ascii=True).encode()
    # Fixed loopback endpoint, no proxies, redirects, custom host or tool calls.
    conn=connection_factory('127.0.0.1',local_port(),timeout=STREAM_WAIT_SECONDS if streaming else 45)
    finished = threading.Event()
    deadline = time.monotonic() + STREAM_WAIT_SECONDS
    request_socket = [None]
    try:
        if streaming:
            threading.Thread(target=watch_stream_connection,
                             args=(conn, request_socket, cancel, finished, deadline), daemon=True).start()
        conn.request('POST','/api/chat',body,{'Content-Type':'application/json'})
        if streaming:
            request_socket[0] = conn.sock
        response=conn.getresponse()
        if response.status!=200: raise OSError('Servidor local não respondeu com sucesso. Confira o modelo instalado.')
        if streaming: return read_stream(response,on_chunk,cancel,on_metrics=on_metrics,deadline=deadline)
        raw=response.read(MAX_RESPONSE+1)
        if len(raw)>MAX_RESPONSE: raise ValueError('Resposta acima do limite.')
        obj=strict_json(raw, MAX_RESPONSE)
        if not isinstance(obj,dict) or obj.get('done') is not True or obj.get('error'): raise ValueError('Resposta incompleta ou inválida.')
        msg=obj.get('message')
        if not isinstance(msg,dict) or msg.get('role')!='assistant' or msg.get('tool_calls'): raise ValueError('Resposta inválida ou operação não autorizada.')
        return validate_message(msg.get('content'))
    except (OSError, ValueError, http.client.HTTPException):
        if streaming and cancel is not None and cancel.is_set():
            raise InterruptedError('Solicitação interrompida.') from None
        if streaming and time.monotonic() >= deadline:
            raise TimeoutError('Tempo limite da resposta atingido.') from None
        raise
    finally:
        finished.set()
        conn.close()

def read_stream(response,on_chunk,cancel=None,*,on_metrics=None,deadline=None):
    """Bounded Ollama NDJSON; partial text is display-only until done."""
    total=0; parts=[]; chars=0
    if deadline is None:
        deadline = time.monotonic() + STREAM_WAIT_SECONDS
    for _ in range(MAX_STREAM_EVENTS):
        if cancel is not None and cancel.is_set(): raise InterruptedError('Solicitação interrompida.')
        if time.monotonic()>deadline: raise TimeoutError('Tempo limite da resposta atingido.')
        raw=response.readline(MAX_RESPONSE-total+1)
        if not raw: raise ValueError('Resposta interrompida antes da conclusão.')
        total+=len(raw)
        if total>MAX_RESPONSE: raise ValueError('Resposta acima do limite.')
        obj=strict_json(raw,MAX_RESPONSE)
        if not isinstance(obj,dict) or obj.get('error') or type(obj.get('done')) is not bool:
            raise ValueError('Resposta inválida.')
        msg=obj.get('message')
        if not isinstance(msg,dict) or msg.get('role')!='assistant' or msg.get('tool_calls'):
            raise ValueError('Resposta inválida ou operação não autorizada.')
        piece=msg.get('content')
        if not isinstance(piece,str) or '\0' in piece:
            raise ValueError('Resposta inválida.')
        chars+=len(piece)
        if chars>MAX_MESSAGE: raise ValueError('Resposta acima do limite.')
        if cancel is not None and cancel.is_set(): raise InterruptedError('Solicitação interrompida.')
        if piece:
            parts.append(piece); on_chunk(piece)
        if obj['done']:
            result = validate_message(''.join(parts))
            if on_metrics is not None:
                on_metrics({name: obj[name] for name in
                            ('load_duration', 'eval_count', 'eval_duration', 'prompt_eval_count')
                            if type(obj.get(name)) is int and 0 <= obj[name] <= 10**12})
            return result
    raise ValueError('Resposta acima do limite de eventos.')


COMMAND_SYSTEM = ("Converta somente a solicitação explícita em português em UM comando do Aeris. "
    "Não invente informações ou escolha ações que não foram pedidas. Se faltar dado, responda INSUFICIENTE. "
    "Formatos permitidos: Lembre-me de TÍTULO em N minutos; Marque TÍTULO hoje ou amanhã às HH:MM; "
    "Adicione TAREFA à lista NOME [para hoje, amanhã ou DD/MM/AAAA] [com prioridade baixa, normal ou alta]; "
    "Inicie uma concentração de N minutos; Anote minha ideia de TÍTULO. "
    "Retorne apenas o comando, sem aspas, explicações ou Markdown. Não execute nada.")


def suggest_command(model, text, *, connection_factory=http.client.HTTPConnection):
    """A suggestion only; no history, tool execution, or access to other records."""
    from aeris.copilot import parse_command
    original = validate_message(text)
    if len(original) > 500:
        raise ValueError('Solicitação de ação: até 500 caracteres.')
    candidate = chat(model, (), original, connection_factory=connection_factory, system=COMMAND_SYSTEM)
    if candidate == 'INSUFICIENTE':
        raise ValueError('Faltam dados para preparar um comando.')
    parse_command(candidate)  # Whitelist syntax, bounds and local dates; no mutation.
    return candidate


SPEECH_SCRIPT=r'''
$ErrorActionPreference='Stop'
[Console]::OutputEncoding=[System.Text.UTF8Encoding]::new($false)
Add-Type -AssemblyName System.Speech
$p=[Console]::In.ReadToEnd() | ConvertFrom-Json
if ($p.action -eq 'listen') {
    $info=[System.Speech.Recognition.SpeechRecognitionEngine]::InstalledRecognizers() | Where-Object { $_.Culture.Name -eq 'pt-BR' } | Select-Object -First 1
    if (-not $info) { throw 'No pt-BR recognizer' }
    $r=New-Object System.Speech.Recognition.SpeechRecognitionEngine($info)
    try {
        $r.LoadGrammar((New-Object System.Speech.Recognition.DictationGrammar))
        $r.SetInputToDefaultAudioDevice()
        $r.InitialSilenceTimeout=[TimeSpan]::FromSeconds(8)
        $r.EndSilenceTimeout=[TimeSpan]::FromSeconds(1)
        $result=$r.Recognize([TimeSpan]::FromSeconds(8))
        if ($null -eq $result) { throw 'No speech' }
        ConvertTo-Json -InputObject ([string]$result.Text) -Compress
    } finally { $r.Dispose() }
} elseif ($p.action -eq 'speak') {
    $s=New-Object System.Speech.Synthesis.SpeechSynthesizer
    try {
        $voices=@($s.GetInstalledVoices() | Where-Object { $_.Enabled -and $_.VoiceInfo.Culture.Name -eq 'pt-BR' })
        $v=$voices | Where-Object { $_.VoiceInfo.Gender -eq 'Male' } | Select-Object -First 1
        if (-not $v) { $v=$voices | Select-Object -First 1 }
        if (-not $v) { throw 'No pt-BR voice' }
        $s.SelectVoice($v.VoiceInfo.Name); $s.Rate=0; $s.Volume=80
        $s.SetOutputToDefaultAudioDevice(); $s.Speak([string]$p.text)
    } finally { $s.Dispose() }
} else { throw 'Invalid action' }
'''

def speech_process():
    if os.name!='nt': raise OSError('Voz disponível somente no Windows.')
    exe=Path(os.environ.get('SystemRoot',r'C:\Windows'))/'System32'/'WindowsPowerShell'/'v1.0'/'powershell.exe'
    return subprocess.Popen([str(exe),'-NoLogo','-NoProfile','-NonInteractive','-Command',SPEECH_SCRIPT],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,encoding='utf-8',creationflags=subprocess.CREATE_NO_WINDOW)
