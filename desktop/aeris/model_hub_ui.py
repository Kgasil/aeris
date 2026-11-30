"""Local model catalog and routing controls for the Desktop assistant."""
import tkinter as tk
from tkinter import ttk, messagebox
import webbrowser

from aeris.model_catalog import ACTIVITIES, MODEL_BY_TAG, inspect_hardware, recommend_model

DEFAULT = 'Usar o modelo principal'


class ModelHubWindow:
    def __init__(self, conversation):
        self.conversation = conversation
        self.window = window = tk.Toplevel(conversation.window)
        window.title('Aeris · Modelos de IA')
        window.geometry('520x605')
        window.minsize(480, 580)
        frame = ttk.Frame(window, padding=16)
        frame.pack(fill='both', expand=True)
        self.status = ttk.Label(frame, textvariable=conversation.ready_state, wraplength=440,
                                justify='left')
        self.status.pack(side='bottom', fill='x', pady=(6, 0))
        ttk.Label(frame, text='Modelos de IA', style='Experience.Subtitle.TLabel',
                  anchor='center').pack(fill='x')
        ttk.Label(frame, text='Ollama é opcional. Os modelos abaixo executam no computador após o download.',
                  wraplength=440).pack(anchor='w', pady=(5, 12))
        self.activity = tk.StringVar(window, ACTIVITIES['chat'])
        self.model = tk.StringVar(window)
        self.hardware = inspect_hardware(conversation.ai_runtime.models)
        self.info = tk.StringVar(window)
        ttk.Label(frame, text='Atividade').pack(anchor='w')
        activity = ttk.Combobox(frame, textvariable=self.activity, state='readonly',
                                values=tuple(ACTIVITIES.values()))
        activity.pack(fill='x')
        activity.bind('<<ComboboxSelected>>', self.change_activity)
        ttk.Label(frame, text='Modelo').pack(anchor='w', pady=(8, 0))
        self.combo = ttk.Combobox(frame, textvariable=self.model, state='readonly')
        self.combo.pack(fill='x')
        self.combo.bind('<<ComboboxSelected>>', self.describe)
        ttk.Label(frame, textvariable=self.info, wraplength=440, justify='left').pack(fill='x', pady=8)
        sources = ttk.Frame(frame)
        sources.pack(fill='x')
        self.source = ttk.Button(sources, text='Ficha oficial', command=lambda: self.open_link('source_url'))
        self.license = ttk.Button(sources, text='Licença', command=lambda: self.open_link('license_url'))
        self.source.pack(side='left')
        self.license.pack(side='left', padx=6)
        self.warm = tk.BooleanVar(window, conversation.keep_model_warm)
        ttk.Checkbutton(frame, text='Manter modelo em memória por até 2 min após a conversa',
                        variable=self.warm, command=self.set_warm).pack(anchor='w', pady=(0, 8))
        self.coding = tk.BooleanVar(window, conversation.coding_mode)
        ttk.Checkbutton(frame, text='Usar modo programação na conversa',
                        variable=self.coding, command=self.toggle_coding).pack(anchor='w', pady=(0, 8))
        buttons = ttk.Frame(frame)
        buttons.pack(fill='x')
        actions = (
            ('Baixar e testar', self.download), ('Usar nesta atividade', self.select),
            ('Aquecer com teste curto', self.warm_up), ('Ver instalados', conversation.detect_models),
            ('Medir desempenho', self.measure), ('Remover modelo', self.remove),
        )
        for index, (label, command) in enumerate(actions):
            buttons.columnconfigure(index % 2, weight=1)
            ttk.Button(buttons, text=label, command=command).grid(
                row=index // 2, column=index % 2, sticky='ew', padx=2, pady=2)
        self.change_activity()
        activity.focus_set()

    def activity_id(self):
        return next(key for key, label in ACTIVITIES.items() if label == self.activity.get())

    def change_activity(self, _=None):
        activity = self.activity_id()
        choices = tuple(tag for tag, spec in MODEL_BY_TAG.items() if activity in spec.activities)
        self.combo.configure(values=(DEFAULT, *choices))
        self.model.set(self.conversation.model_routes.get(activity, DEFAULT))
        self.describe()

    def describe(self, _=None):
        def gib(size):
            return f'{size / 2**30:.1f} GiB' if size is not None else 'indisponível'
        spec = MODEL_BY_TAG.get(self.model.get())
        recommended = recommend_model(self.activity_id(), self.hardware.ram_bytes,
                                      self.hardware.free_disk_bytes)
        recommendation = recommended.tag if recommended else 'sem indicação para a capacidade detectada'
        detail = (
            f'RAM: {gib(self.hardware.ram_bytes)}  ·  Espaço livre: {gib(self.hardware.free_disk_bytes)}\n'
            f'Recomendação estimada: {recommendation}.'
        )
        if spec:
            detail += (f'\n{spec.name} · {spec.license_name} · Download aproximado: '
                       f'{spec.download_bytes / 1e9:.1f} GB · RAM sugerida: {spec.minimum_ram_gib} GiB.')
            if spec.minimum_ollama:
                detail += f' Ollama {spec.minimum_ollama} ou superior.'
        self.info.set(detail)
        state = 'normal' if spec else 'disabled'
        self.source.configure(state=state)
        self.license.configure(state=state)

    def open_link(self, field):
        spec = MODEL_BY_TAG.get(self.model.get())
        if spec:
            webbrowser.open(getattr(spec, field))

    def set_warm(self):
        self.conversation.keep_model_warm = self.warm.get()

    def toggle_coding(self):
        if not self.conversation.set_coding_mode(self.coding.get()):
            self.coding.set(self.conversation.coding_mode)

    def selected_tag(self):
        tag = self.model.get()
        if tag not in MODEL_BY_TAG:
            self.conversation.ready_state.set('Escolha um modelo do catálogo.')
            return None
        return tag

    def select(self):
        tag = self.model.get()
        self.conversation.set_model_route(self.activity_id(), None if tag == DEFAULT else tag)

    def download(self):
        tag = self.selected_tag()
        if not tag or not self.conversation.idle():
            return
        spec = MODEL_BY_TAG[tag]
        if messagebox.askyesno('Baixar modelo',
                               f'Autoriza preparar o Ollama, baixar {tag} '
                               f'(~{spec.download_bytes / 1e9:.1f} GB) do registro oficial e testar '
                               'com texto fictício? Após o teste, ele será o modelo principal. '
                               'O Ollama será instalado se necessário.',
                               parent=self.window):
            self.conversation.install_catalog_model(tag)

    def measure(self):
        tag = self.selected_tag()
        if tag:
            self.conversation.measure_catalog_model(tag)

    def warm_up(self):
        tag = self.selected_tag()
        if tag:
            self.conversation.measure_catalog_model(tag, warmup_only=True)

    def remove(self):
        tag = self.selected_tag()
        if not tag or not self.conversation.idle():
            return
        if messagebox.askyesno('Remover modelo',
                               f'Remover {tag} do armazenamento exclusivo do Aeris? '
                               'Uma cópia compartilhada do Ollama não será removida.', parent=self.window):
            self.conversation.remove_catalog_model(tag)
