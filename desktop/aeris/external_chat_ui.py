"""A separate, text-only external chat window. Network work stays off the UI thread."""
from dataclasses import dataclass, field
import queue
import threading
import tkinter as tk
from tkinter import ttk

from aeris.companion import validate_message
from aeris.consent_ui import ask_confirmation
from aeris.external_ai import (
    ExternalConsent, ExternalCredentialStore, ExternalProfile, external_chat, validate_key,
)
from aeris.local_worker import worker_for
from aeris.permissions import COMPANION_EXTERNAL
from aeris.theme import apply_tree


@dataclass
class _Request:
    permissions: object
    revision: int
    cancelled: threading.Event = field(default_factory=threading.Event)
    events: queue.SimpleQueue = field(default_factory=queue.SimpleQueue)


class ExternalChatWindow:
    def __init__(self, conversation):
        self.conversation = conversation
        self.hub = conversation.hub
        self.store = ExternalCredentialStore(self.hub.settings.path.parent / 'external-ai.bin')
        self.request = None
        self.timer = None
        self.closed = False
        self.confirming = False
        self.had_permission = self.hub.permissions.allowed(COMPANION_EXTERNAL)
        self.window = window = tk.Toplevel(self.hub.root)
        window.title('Aeris · Chat externo')
        window.transient(self.hub.root)
        window.minsize(500, 535)
        window.geometry('560x570')
        window.protocol('WM_DELETE_WINDOW', self.close)
        window.bind('<Destroy>', self._destroyed, add='+')

        self.endpoint = tk.StringVar(window)
        self.model = tk.StringVar(window)
        self.key = tk.StringVar(window)
        self.status = tk.StringVar(window, 'Informe o endereço, o modelo e a chave de API.')
        frame = ttk.Frame(window, padding=16)
        frame.pack(fill='both', expand=True)
        ttk.Label(frame, text='Chat com provedor externo', style='Experience.Subtitle.TLabel',
                  anchor='center').pack(fill='x')
        ttk.Label(frame, text='Cada envio usa apenas a pergunta atual. O provedor pode cobrar '
                              'pelo uso e reter o conteúdo conforme sua política.',
                  wraplength=455, justify='left').pack(fill='x', pady=(4, 10))

        form = ttk.Frame(frame)
        form.pack(fill='x')
        form.columnconfigure(1, weight=1)
        self.entries = []
        for row, (label, variable) in enumerate((
                ('Endereço HTTPS', self.endpoint), ('Modelo', self.model), ('Chave de API', self.key))):
            ttk.Label(form, text=label).grid(row=row, column=0, sticky='w', pady=2, padx=(0, 8))
            entry = ttk.Entry(form, textvariable=variable, show='•' if variable is self.key else '')
            entry.grid(row=row, column=1, sticky='ew', pady=2)
            self.entries.append(entry)
        credentials = ttk.Frame(frame)
        credentials.pack(fill='x', pady=(5, 8))
        self.save_button = ttk.Button(credentials, text='Guardar chave neste Windows',
                                      command=self.save_key)
        self.save_button.pack(side='left')
        self.delete_button = ttk.Button(credentials, text='Remover chave guardada',
                                        command=self.delete_key)
        self.delete_button.pack(side='left', padx=(6, 0))

        ttk.Label(frame, text='Sua pergunta').pack(anchor='w')
        self.editor = tk.Text(frame, height=3, width=1, wrap='word', undo=False,
                              font=('Segoe UI', 11))
        self.editor.pack(fill='x', pady=(2, 8))
        ttk.Label(frame, text='Resposta').pack(anchor='w')
        output_panel = ttk.Frame(frame)
        output_panel.pack(fill='both', expand=True, pady=(2, 6))
        self.output = tk.Text(output_panel, height=5, width=1, wrap='word', state='disabled',
                              font=('Segoe UI', 11), takefocus=True)
        scroll = ttk.Scrollbar(output_panel, command=self.output.yview)
        self.output.configure(yscrollcommand=scroll.set)
        scroll.pack(side='right', fill='y')
        self.output.pack(side='left', fill='both', expand=True)
        for field in (self.editor, self.output):
            field.bind('<Tab>', lambda event: self._focus(event.widget.tk_focusNext()))
            field.bind('<Shift-Tab>', lambda event: self._focus(event.widget.tk_focusPrev()))
            field.bind('<ISO_Left_Tab>', lambda event: self._focus(event.widget.tk_focusPrev()))

        actions = ttk.Frame(frame)
        actions.pack(side='bottom', fill='x', pady=(1, 3), before=output_panel)
        self.send_button = ttk.Button(actions, text='Revisar e enviar', command=self.send,
                                      style='Aeris.Primary.TButton')
        self.send_button.pack(side='left')
        self.cancel_button = ttk.Button(actions, text='Cancelar e descartar', command=self.cancel,
                                        state='disabled')
        self.cancel_button.pack(side='left', padx=(6, 0))
        self.status_label = ttk.Label(frame, textvariable=self.status, wraplength=455, justify='left')
        self.status_label.pack(side='bottom', fill='x', before=actions)
        apply_tree(window, self.hub.settings.appearance.theme)
        self.restore_profile()
        self.entries[0].focus_set()

    @staticmethod
    def _focus(widget):
        widget.focus_set()
        return 'break'

    def restore_profile(self):
        try:
            profile = self.store.read_profile()
        except (OSError, ValueError):
            self.status.set('Não foi possível ler a chave guardada. Use uma chave nesta sessão.')
            return
        if profile is not None:
            self.endpoint.set(profile.endpoint)
            self.model.set(profile.model)
            self.status.set('Chave guardada para este endereço e modelo. Confirme cada envio.')

    def save_key(self):
        if self.request is not None or self.confirming:
            return
        try:
            profile = ExternalProfile(self.endpoint.get(), self.model.get())
            self.store.save(profile, self.key.get())
        except ValueError as exc:
            self.status.set(str(exc))
            return
        except OSError:
            self.status.set('O Windows não conseguiu proteger a chave. Ela pode ser usada nesta sessão.')
            return
        self.key.set('')
        self.status.set('Chave guardada com proteção da sua conta do Windows.')

    def delete_key(self):
        if self.request is not None or self.confirming:
            return
        self.confirming = True
        try:
            approved = ask_confirmation(
                self.window, self.hub.settings.appearance.theme, 'Remover chave deste Windows?',
                'O Aeris apagará a cópia guardada neste computador. A revogação da chave é feita '
                'na conta do provedor.')
        finally:
            self.confirming = False
        if self.closed or not approved:
            return
        try:
            self.store.delete()
        except (OSError, ValueError):
            self.status.set('Não foi possível remover a chave guardada.')
            return
        self.key.set('')
        self.status.set('Chave removida deste computador.')

    def send(self):
        if self.closed or self.request is not None or self.confirming:
            return
        worker = worker_for(self.hub)
        if worker.busy:
            self.status.set('Há uma operação de IA em andamento. Aguarde ou cancele no painel de origem.')
            return
        try:
            profile = ExternalProfile(self.endpoint.get(), self.model.get())
            text = validate_message(self.editor.get('1.0', 'end-1c'))
        except ValueError as exc:
            self.status.set(str(exc))
            return
        self.confirming = True
        try:
            if not self.conversation.authorize(
                    COMPANION_EXTERNAL, 'Autorize o chat externo nesta sessão. Cada envio terá confirmação própria.'):
                return
            if self.closed:
                return
            permissions = self.hub.permissions
            revision = permissions.revision
            typed_key = self.key.get()
            approved = ask_confirmation(
                self.window, self.hub.settings.appearance.theme, 'Enviar pergunta ao provedor?',
                f'Endereço: {profile.endpoint}\nModelo: {profile.model}\n\n'
                'O Aeris enviará a pergunta atual e usará a chave para autenticar. '
                'O provedor pode cobrar pelo uso e reter os dados conforme sua política. '
                'O cancelamento no Aeris pode ocorrer depois que o provedor recebeu a pergunta.')
        finally:
            self.confirming = False
        if self.closed or not approved:
            return
        if (permissions is not self.hub.permissions or permissions.revision != revision
                or not permissions.allowed(COMPANION_EXTERNAL)):
            self.status.set('As permissões mudaram. Revise o envio novamente.')
            return
        try:
            key = validate_key(typed_key or self.store.load(profile))
        except ValueError as exc:
            self.status.set(str(exc))
            return
        except OSError:
            self.status.set('Não foi possível ler a chave guardada. Digite uma chave para esta sessão.')
            return
        request = _Request(permissions, revision)
        consent = ExternalConsent(profile, cost_acknowledged=True, history_acknowledged=True)

        def run():
            try:
                if request.cancelled.is_set() or not self._valid(request):
                    return False, ''
                answer = external_chat(
                    profile, key, (), text, consent=consent, cancel=request.cancelled,
                    on_chunk=lambda chunk: request.events.put(('chunk', chunk)),
                )
                return True, answer
            except Exception:
                return False, ''

        try:
            started = worker.start(run, lambda result: request.events.put(('done', result)))
        except RuntimeError:
            self.status.set('Não foi possível iniciar o envio. Revise e tente novamente.')
            return
        if not started:
            self.status.set('Há uma operação de IA em andamento. Aguarde e revise o envio.')
            return
        self.request = request
        self._replace_output('')
        self._set_running(True)
        self.status.set('Aguardando resposta do provedor…')
        self.timer = self.window.after(40, self._poll)

    def _valid(self, request):
        return (self.hub.permissions is request.permissions
                and request.permissions.revision == request.revision
                and request.permissions.allowed(COMPANION_EXTERNAL))

    def _set_running(self, running):
        state = 'disabled' if running else 'normal'
        for widget in (*self.entries, self.editor, self.save_button, self.delete_button, self.send_button):
            widget.configure(state=state)
        self.cancel_button.configure(state='normal' if running else 'disabled')

    def _replace_output(self, text):
        self.output.configure(state='normal')
        self.output.delete('1.0', 'end')
        if text:
            self.output.insert('end', text)
        self.output.configure(state='disabled')

    def _append_output(self, text):
        self.output.configure(state='normal')
        self.output.insert('end', text)
        self.output.see('end')
        self.output.configure(state='disabled')

    def _clear_question(self):
        self.editor.configure(state='normal')
        self.editor.delete('1.0', 'end')
        if self.request is not None:
            self.editor.configure(state='disabled')

    def _poll(self):
        self.timer = None
        request = self.request
        if self.closed or request is None:
            return
        if not request.cancelled.is_set() and not self._valid(request):
            self.permissions_changed()
        try:
            while True:
                event, value = request.events.get_nowait()
                if event == 'done':
                    self._finish(request, value)
                    return
                if not request.cancelled.is_set() and self._valid(request):
                    self._append_output(value)
        except queue.Empty:
            self.timer = self.window.after(40, self._poll)

    def _finish(self, request, result):
        self.request = None
        self._set_running(False)
        if request.cancelled.is_set() or not self._valid(request):
            return
        success, answer = result
        self._replace_output(answer if success else '')
        if success:
            self._clear_question()
            self.status.set('Resposta recebida do provedor externo.')
        else:
            self.status.set('Resposta interrompida. Confira endereço, chave, modelo e conexão.')

    def cancel(self):
        if self.request is None or self.request.cancelled.is_set():
            return
        self.request.cancelled.set()
        self._clear_question()
        self._replace_output('')
        self.cancel_button.configure(state='disabled')
        self.status.set('Texto descartado no Aeris. O provedor pode já ter recebido a pergunta.')

    def permissions_changed(self):
        if self.closed:
            return
        granted = self.hub.permissions.allowed(COMPANION_EXTERNAL)
        if not granted and (self.had_permission or self.request is not None):
            self.cancel()
            self._clear_question()
            self._replace_output('')
            self.key.set('')
            self.status.set('Permissão revogada. Os textos e a chave da sessão foram descartados.')
        elif self.request is not None and not self._valid(self.request):
            self.cancel()
            self.status.set('As permissões mudaram. O envio foi interrompido no Aeris.')
        self.had_permission = granted

    def close(self):
        if not self.closed:
            self._clear_question()
            self._replace_output('')
            self.window.destroy()

    def _destroyed(self, event):
        if event.widget is not self.window or self.closed:
            return
        self.closed = True
        if self.request is not None:
            self.request.cancelled.set()
            self.request = None
        if self.timer is not None:
            self.window.after_cancel(self.timer)
            self.timer = None
        for variable in (self.endpoint, self.model, self.key, self.status):
            variable.set('')
