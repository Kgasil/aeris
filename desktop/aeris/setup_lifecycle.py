"""M02: truthful setup progress and conservative component inventory.

No secrets, executable paths or commands are accepted from inventory data.
Windows features and Ollama are shared even when requested by Aeris.
"""
from dataclasses import dataclass, field
import base64
import json
import os
from pathlib import Path
import subprocess
import tempfile
import time
import threading
import shutil
import stat
from aeris.safe_input import bounded_read, strict_json

LOCALES = {"pt-BR":"Português (Brasil)", "en-US":"Inglês (EUA)", "es-ES":"Espanhol (Espanha)"}
PHASES = ("check", "install", "start", "download", "test")
KEYS = frozenset(("ollama","private-models",*(f"speech:{l}" for l in LOCALES)))
STATES = frozenset(("preexisting","requested","confirmed","incomplete","exclusive","removed","unknown"))

@dataclass
class SetupProgress:
    phases: tuple = PHASES
    completed: int = 0
    current: str = ""
    detail: str = ""
    started: float = field(default_factory=time.monotonic)
    def event(self, stage, detail, done=None, total=None):
        if stage not in self.phases: raise ValueError("Etapa desconhecida")
        index=self.phases.index(stage)
        self.completed=max(self.completed,index)
        self.current=stage
        self.detail=detail
        if type(done) is int and type(total) is int and 0<=done<=total and total>0:
            self.detail+=f" · {done/1048576:.1f}/{total/1048576:.1f} MiB ({done/total:.0%} da camada atual)"
        return self.completed
    def finish(self):
        self.completed=len(self.phases)
    def label(self):
        elapsed=max(0,int(time.monotonic()-self.started))
        return f"{self.completed}/{len(self.phases)} etapas superadas · {elapsed//60:02d}:{elapsed%60:02d} · {self.detail}"

class Inventory:
    def __init__(self, settings_path):
        self.path=Path(settings_path).parent/"setup-inventory.json"
    def read(self):
        try: data=strict_json(bounded_read(self.path,16384),16384)
        except FileNotFoundError: return {}
        if not isinstance(data,dict) or data.get("schema")!=1 or not isinstance(data.get("components"),dict):
            raise ValueError("Inventário inválido; remoção bloqueada.")
        rows=data["components"]
        if any(k not in KEYS or type(v) is not str or v not in STATES or (v=="exclusive" and k!="private-models") for k,v in rows.items()):
            raise ValueError("Inventário inválido; remoção bloqueada.")
        return rows
    def record(self,key,state):
        if key not in KEYS or state not in STATES: raise ValueError("Componente inválido.")
        rows=self.read()
        # Never infer exclusivity from a shared package or from an attempted install.
        if state=="exclusive" and key!="private-models": raise ValueError("Componente compartilhado.")
        rows[key]=state
        self.path.parent.mkdir(parents=True,exist_ok=True)
        tmp=None
        try:
            with tempfile.NamedTemporaryFile(mode="w",encoding="utf-8",dir=self.path.parent,delete=False) as f:
                tmp=Path(f.name);json.dump({"schema":1,"components":rows},f);f.flush();os.fsync(f.fileno())
            os.replace(tmp,self.path)
        finally:
            if tmp: tmp.unlink(missing_ok=True)

def speech_script(locale):
    if locale not in LOCALES: raise ValueError("Idioma não permitido.")
    # Fixed official capabilities, never a user-controlled command or download URL.
    return r"""
$ErrorActionPreference='Stop'
try {
  $caps=@(Get-WindowsCapability -Online)
  $names=@('Language.Basic~~~LOCALE~0.0.1.0','Language.TextToSpeech~~~LOCALE~0.0.1.0','Language.Speech~~~LOCALE~0.0.1.0')
  foreach($name in $names) {
    if(-not ($caps | Where-Object Name -eq $name)) {exit 12}
  }
  foreach($name in $names) {
    $c=Get-WindowsCapability -Online -Name $name
    if($c.State -ne 'Installed') {
      $result=Add-WindowsCapability -Online -Name $name
      if($result.RestartNeeded) {exit 13}
      if((Get-WindowsCapability -Online -Name $name).State -ne 'Installed') {exit 14}
    }
  }
  exit 0
} catch {exit 15}
""".replace("LOCALE",locale)

def powershell():
    if os.name!="nt": raise OSError("Recursos de fala disponíveis somente no Windows.")
    root=os.environ.get("SystemRoot")
    if not root: raise OSError("Pasta do Windows indisponível.")
    exe=Path(root)/"System32"/"WindowsPowerShell"/"v1.0"/"powershell.exe"
    if not exe.is_file(): raise OSError("PowerShell do Windows indisponível.")
    return str(exe)

def probe_speech(*, run=subprocess.run):
    exe=powershell()
    script=r"""
$ErrorActionPreference='Stop'
[Console]::OutputEncoding=[System.Text.UTF8Encoding]::new($false)
Add-Type -AssemblyName System.Speech
$rec=@([System.Speech.Recognition.SpeechRecognitionEngine]::InstalledRecognizers() | ForEach-Object {$_.Culture.Name})
$s=New-Object System.Speech.Synthesis.SpeechSynthesizer
try {
 $tts=@($s.GetInstalledVoices() | Where-Object Enabled | ForEach-Object {$_.VoiceInfo.Culture.Name})
 @{recognizers=$rec;voices=$tts}|ConvertTo-Json -Compress
} finally {$s.Dispose()}
"""
    result=run([exe,"-NoProfile","-NonInteractive","-Command",script],capture_output=True,timeout=30,encoding="utf-8",errors="strict",creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
    if result.returncode!=0: raise OSError("Não foi possível consultar os mecanismos de fala.")
    data=strict_json(result.stdout.encode("utf-8"),16384)
    if not isinstance(data,dict) or any(not isinstance(data.get(k),list) or any(type(x) is not str for x in data[k]) for k in ("recognizers","voices")):
        raise ValueError("Resposta de diagnóstico inválida.")
    return {locale: (locale in data["recognizers"],locale in data["voices"]) for locale in LOCALES}

def install_speech(locale,cancel,*,run=subprocess.run):
    """UAC remains visible; wait for Windows servicing rather than kill DISM."""
    script=speech_script(locale)
    if cancel.is_set(): raise InterruptedError("Cancelado antes da instalação.")
    exe=powershell()
    encoded=base64.b64encode(script.encode("utf-16-le")).decode("ascii")
    # Both executable and payload are fixed. No elevated file created in a writable directory.
    launcher="$ErrorActionPreference='Stop'; try {$p=Start-Process -FilePath (Join-Path $env:SystemRoot 'System32\\WindowsPowerShell\\v1.0\\powershell.exe') -ArgumentList '-NoProfile','-NonInteractive','-EncodedCommand','"+encoded+"' -Verb RunAs -Wait -PassThru; exit $p.ExitCode} catch {exit 16}"
    result=run([exe,"-NoProfile","-NonInteractive","-Command",launcher],stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
    # Even if cancellation was requested, inspect what Windows actually did.
    return result.returncode

def prepare_speech(locale,cancel,progress,inventory,*,probe=probe_speech,install=install_speech):
    if locale not in LOCALES: raise ValueError("Idioma não permitido.")
    key="speech:"+locale
    if cancel.is_set(): raise InterruptedError("Cancelado.")
    progress(("check","Consultando reconhecedor e voz do Windows…",None,None))
    before=probe()[locale]
    if all(before):
        if inventory.read().get(key) not in ("confirmed","preexisting"): inventory.record(key,"preexisting")
        return "Já disponível no Windows; não foi instalado novamente."
    if cancel.is_set(): raise InterruptedError("Cancelado.")
    inventory.record(key,"requested")
    progress(("install","Windows Update/UAC · percentual não informado. Cancelar impede novas etapas, não interrompe a manutenção do Windows.",None,None))
    try:
        rc=install(locale,cancel)
        progress(("verify","Verificando os mecanismos disponíveis após a solicitação…",None,None))
        after=probe()[locale]
        if rc==0 and all(after):
            inventory.record(key,"confirmed")
            if cancel.is_set(): return "Cancelamento solicitado; Windows concluiu a instalação. Recursos compartilhados preservados."
            return "Reconhecedor e voz encontrados. Teste o áudio no Marco 04."
        inventory.record(key,"incomplete")
        messages={12:"Recurso não oferecido por esta edição/idioma.",13:"Windows solicitou reinicialização. Reinicie e diagnostique novamente.",14:"Recurso não confirmado pelo Windows.",15:"Windows Update ou política impediu a instalação.",16:"UAC cancelado ou sem autorização."}
        raise OSError(messages.get(rc,"O pacote não disponibilizou o reconhecedor System.Speech necessário. Use texto ou tente novamente."))
    except Exception:
        inventory.record(key,"incomplete")
        raise

def removal_plan(inventory):
    """Inventory is informational, never an authorization to delete a path."""
    rows=inventory.read()
    return [
        ("Aeris","Remover pelo desinstalador oficial registrado no Windows."),
        ("Ollama", "Preservar: componente compartilhável; estado "+rows.get("ollama","unknown")),
        ("Modelos locais", "Preservar até confirmação individual e verificação de propriedade; estado "+rows.get("private-models","unknown")),
        ("Recursos de fala", "Preservar: recursos compartilhados do Windows."),
        ("Dados pessoais", "Preservar por padrão; exportar antes de excluir."),
    ]

def open_windows_apps():
    if os.name!="nt": raise OSError("Desinstalação pelo Windows indisponível.")
    os.startfile("ms-settings:appsfeatures")

def safe_private_path(path):
    """Reject symlinks, junctions and other reparse points, including ancestors."""
    path=Path(path).absolute()
    for p in (path,*path.parents):
        try: info=p.lstat()
        except FileNotFoundError: continue
        if stat.S_ISLNK(info.st_mode) or getattr(info,"st_file_attributes",0)&0x400:
            raise ValueError("Pasta redirecionada; operação bloqueada.")
    return path

def validate_private_model_tree(models):
    """Fail closed on redirected, unreadable or nonregular entries before deletion."""
    models = safe_private_path(models)
    if not models.is_dir():
        raise ValueError("Armazenamento inválido.")

    def reject_unreadable(error):
        raise error

    for base, dirs, files in os.walk(models, followlinks=False, onerror=reject_unreadable):
        for name in dirs + files:
            info = (Path(base) / name).lstat()
            if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
                raise ValueError("Redirecionamento encontrado; remoção bloqueada.")
            if not (stat.S_ISREG(info.st_mode) or stat.S_ISDIR(info.st_mode)):
                raise ValueError("Entrada não regular; remoção bloqueada.")
    return models

def remove_private_models(settings_path, inventory, *, confirmed=False):
    """Only the dedicated store, not the parent, OS packages or personal files."""
    if not confirmed: raise PermissionError("Confirme a remoção dos modelos.")
    if inventory.read().get("private-models")!="exclusive":
        raise ValueError("Propriedade exclusiva não registrada. Preserve os modelos.")
    root=safe_private_path(Path(settings_path).parent/"local-ai")
    models=safe_private_path(root/"models")
    choice=safe_private_path(root/"choice.json")
    if models.exists():
        shutil.rmtree(validate_private_model_tree(models))
    if choice.is_file(): choice.unlink()
    inventory.record("private-models","removed")
