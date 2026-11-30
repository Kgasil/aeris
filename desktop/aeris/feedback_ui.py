"""A local draft and a separately confirmed handoff to the public issue tracker."""
import tkinter as tk
from tkinter import ttk
import webbrowser

from aeris.consent_ui import ask_confirmation
from aeris.theme import apply_tree


ISSUES_URL = 'https://github.com/Kgasil/aeris/issues/new'
SECURITY_URL = 'https://github.com/Kgasil/aeris/blob/main/SECURITY.md'
AREAS = ('Desktop', 'Instalação', 'IA e voz', 'Privacidade', 'Acessibilidade', 'Site')


def prepare_feedback(area, text):
    if area not in AREAS or not isinstance(text, str) or not text.strip() or len(text) > 1600 or '\0' in text:
        raise ValueError('Escolha uma área e escreva até 1.600 caracteres válidos.')
    return f'Área: {area}\n\n{text.strip()}'


class FeedbackWindow:
    def __init__(self, parent, theme):
        self.window = window = tk.Toplevel(parent)
        self.theme = theme
        self.reviewed = None
        window.title('Aeris · Ajuda e feedback')
        window.transient(parent)
        window.geometry('560x610')
        window.minsize(490, 580)
        window.bind('<Escape>', lambda _: window.destroy())
        window.bind('<Destroy>', self.destroyed, add='+')
        frame = ttk.Frame(window, padding=16)
        frame.pack(fill='both', expand=True)
        ttk.Label(frame, text='Ajuda e feedback', style='Experience.Subtitle.TLabel',
                  anchor='center').pack(fill='x')
        ttk.Label(frame, text='Descreva o problema, os passos e o que você esperava. '
                  'Issues no GitHub são públicas. Remova dados pessoais, chaves e registros privados.',
                  wraplength=445, justify='left').pack(fill='x', pady=(8, 12))
        self.area = tk.StringVar(window, AREAS[0])
        ttk.Label(frame, text='Área').pack(anchor='w')
        area = ttk.Combobox(frame, state='readonly', values=AREAS, textvariable=self.area)
        area.pack(fill='x', pady=(2, 8))
        area.bind('<<ComboboxSelected>>', self.invalidate)
        ttk.Label(frame, text='Relato para revisar').pack(anchor='w')
        self.editor = tk.Text(frame, width=1, height=5, wrap='word', font=('Segoe UI', 11))
        self.editor.pack(fill='x', pady=(2, 8))
        self.editor.bind('<<Modified>>', self.edited)
        self.review_button = ttk.Button(frame, text='Revisar relato', command=self.review)
        self.review_button.pack(anchor='w')
        footer = ttk.Frame(frame)
        footer.pack(side='bottom', fill='x', pady=(8, 0))
        self.status = tk.StringVar(window, 'O rascunho fica nesta janela.')
        ttk.Label(footer, textvariable=self.status, wraplength=440).pack(fill='x', pady=(0, 6))
        self.open_button = ttk.Button(footer, text='Abrir issue pública',
                                      command=self.open_issue, state='disabled')
        self.open_button.pack(side='left')
        ttk.Button(footer, text='Política de segurança',
                   command=lambda:self.open_site(SECURITY_URL)).pack(side='left', padx=6)
        ttk.Button(footer, text='Fechar', command=window.destroy).pack(side='right')
        ttk.Label(frame, text='Prévia do relato').pack(anchor='w', pady=(8, 0))
        self.preview = tk.Text(frame, width=1, height=3, wrap='word', state='disabled',
                               font=('Segoe UI', 11), takefocus=True)
        self.preview.pack(fill='both', expand=True)
        for widget in (self.editor, self.preview):
            widget.bind('<Tab>', lambda event:self.move_focus(event.widget.tk_focusNext()))
            widget.bind('<Shift-Tab>', lambda event:self.move_focus(event.widget.tk_focusPrev()))
        apply_tree(window, theme)
        self.editor.focus_set()

    @staticmethod
    def move_focus(widget):
        widget.focus_set()
        return 'break'

    def edited(self, _=None):
        if self.editor.edit_modified():
            self.editor.edit_modified(False)
            self.invalidate()

    def show_preview(self, text):
        self.preview.configure(state='normal')
        self.preview.delete('1.0', 'end')
        self.preview.insert('1.0', text)
        self.preview.configure(state='disabled')

    def invalidate(self, _=None):
        self.reviewed = None
        self.open_button.configure(state='disabled')
        self.show_preview('')
        self.status.set('Revise o relato antes de abrir a issue.')

    def current_form(self):
        return self.area.get(), self.editor.get('1.0', 'end-1c')

    def review(self):
        current = self.current_form()
        try:
            report = prepare_feedback(*current)
        except ValueError as exc:
            self.invalidate()
            self.status.set(str(exc))
            return
        self.reviewed = current
        self.show_preview(report)
        self.open_button.configure(state='normal')
        self.status.set('Confira a prévia. Se quiser, selecione o texto e copie manualmente.')
        self.preview.focus_set()

    def open_issue(self):
        reviewed = self.reviewed
        if reviewed is None or reviewed != self.current_form():
            self.invalidate()
            return
        if not ask_confirmation(self.window, self.theme, 'Abrir issue pública?',
                                'O navegador abrirá o GitHub. Qualquer texto que você publicar lá ficará público. O rascunho fica aqui.'):
            return
        if self.window.winfo_exists() and self.reviewed == reviewed and self.current_form() == reviewed:
            self.open_site(ISSUES_URL)

    def open_site(self, address):
        try:
            opened = webbrowser.open(address)
        except OSError:
            opened = False
        if not opened:
            self.status.set('Não foi possível abrir o navegador.')

    def destroyed(self, event):
        if event.widget is self.window:
            self.reviewed = None
