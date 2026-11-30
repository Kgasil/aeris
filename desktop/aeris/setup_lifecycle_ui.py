"""Native setup and component control for Redesign 3.0. Explicit opt-in only."""
import queue
import threading
import tkinter as tk
from tkinter import ttk,messagebox
from aeris.setup_lifecycle import (LOCALES,SetupProgress,Inventory,probe_speech,
    prepare_speech,removal_plan,remove_private_models,open_windows_apps)
from aeris.local_worker import worker_for
from aeris.theme import wind_mark,apply_tree
from aeris.ai_setup import reset_endpoint

class LifecycleWindow:
    def __init__(self,hub):
        self.hub=hub
        self.inventory=Inventory(hub.settings.path)
        self.window=w=tk.Toplevel(hub.root)
        w.title("Aeris · Preparar e gerenciar")
        w.transient(hub.root);w.geometry("660x650");w.minsize(580,610)
        w.protocol("WM_DELETE_WINDOW",self.close)
        self.busy=False;self.cancel=None;self.events=queue.Queue();self.results=queue.Queue()
        self.tracker=None
        shell=ttk.Frame(w,padding=18);shell.pack(fill="both",expand=True)
        wind_mark(shell,hub.settings.appearance.theme,size=42,surface="air").pack()
        ttk.Label(shell,text="Prepare seu Aeris",style="Experience.Title.TLabel",anchor="center").pack(fill="x")
        ttk.Label(shell,text="Escolha somente os recursos que precisa. As ferramentas sem IA continuam disponíveis.",wraplength=570,justify="center",anchor="center",style="Experience.Muted.TLabel").pack(fill="x",pady=(3,12))
        ai=ttk.Frame(shell,padding=12,style="Experience.Card.TFrame");ai.pack(fill="x",pady=4)
        ttk.Label(ai,text="Inteligência artificial local · opcional",style="Experience.Detail.TLabel").pack(anchor="w")
        ttk.Label(ai,text="O Ollama executa a IA no seu computador. Internet é necessária para baixar os componentes. Não exige assinatura do Aeris.",wraplength=550,style="Experience.Card.TLabel",justify="left").pack(fill="x",pady=5)
        self.ai=ttk.Button(ai,text="Escolher modelo e preparar IA",style="Experience.Primary.TButton",command=self.open_ai);self.ai.pack(anchor="w")
        voice=ttk.Frame(shell,padding=12,style="Experience.Card.TFrame");voice.pack(fill="x",pady=4)
        ttk.Label(voice,text="Fala e leitura em voz alta",style="Experience.Detail.TLabel").pack(anchor="w")
        ttk.Label(voice,text="Consulta e instala recursos oficiais do Windows quando oferecidos. Pode abrir uma autorização administrativa. Não grava áudio.",style="Experience.Card.TLabel",wraplength=550).pack(fill="x",pady=5)
        self.locale=tk.StringVar(w,"pt-BR")
        row=ttk.Frame(voice,style="Experience.Card.TFrame");row.pack(fill="x")
        self.select=ttk.Combobox(row,textvariable=self.locale,values=tuple(LOCALES),state="readonly",width=9);self.select.pack(side="left",padx=(0,6))
        self.diagnose=ttk.Button(row,text="Diagnosticar",command=self.diagnostic);self.diagnose.pack(side="left",padx=3)
        self.install=ttk.Button(row,text="Instalar fala",command=self.install_voice,style="Experience.Primary.TButton");self.install.pack(side="left",padx=3)
        self.lang_hint=tk.StringVar(w,"Português (Brasil)")
        self.select.bind("<<ComboboxSelected>>",lambda _:self.lang_hint.set(LOCALES[self.locale.get()]))
        ttk.Label(voice,textvariable=self.lang_hint,style="Experience.Card.TLabel").pack(anchor="w",pady=(3,0))
        self.status=tk.StringVar(w,"Pronto. Nenhuma instalação iniciada.")
        ttk.Label(shell,textvariable=self.status,wraplength=570,justify="left",style="Experience.Muted.TLabel").pack(fill="x",pady=(10,4))
        self.bar=ttk.Progressbar(shell,mode="determinate",maximum=3,value=0,style="Experience.Horizontal.TProgressbar");self.bar.pack(fill="x",pady=(0,8))
        self.stop=ttk.Button(shell,text="Cancelar próximas etapas",command=self.request_cancel,state="disabled",style="Experience.Stop.TButton");self.stop.pack(anchor="e")
        bottom=ttk.Frame(shell);bottom.pack(side="bottom",fill="x",pady=(8,0))
        self.manage=ttk.Button(bottom,text="Componentes e desinstalação",command=self.show_removal);self.manage.pack(side="left")
        ttk.Button(bottom,text="Fechar",command=self.close).pack(side="right")
        apply_tree(w,hub.settings.appearance.theme)
    def available(self):
        return self.hub.conversation.idle() and not worker_for(self.hub).busy and not self.busy
    def close(self):
        if self.busy:
            self.request_cancel();return
        self.window.destroy()
    def open_ai(self):
        if not self.available():
            self.status.set("Outra atividade está em execução.");return
        self.window.destroy()
        self.hub.navigate("chat")
        self.hub.conversation.configure_ai()
    def diagnostic(self):
        def work():
            rows=probe_speech()
            return " · ".join(f"{k}: reconhecimento {'sim' if r else 'não'}, voz {'sim' if v else 'não'}" for k,(r,v) in rows.items())
        self.start(lambda c,p:work(),("check",))
    def install_voice(self):
        locale=self.locale.get()
        if locale not in LOCALES:return
        if not messagebox.askyesno("Instalar recurso oficial?",f"Autorizar os componentes de fala do Windows para {LOCALES[locale]}? Pode usar Windows Update, exigir UAC ou reinicialização. Não altera idioma de exibição nem configura captura de áudio.",parent=self.window):return
        self.start(lambda c,p:prepare_speech(locale,c,p,self.inventory),("check","install","verify"))
    def start(self,action,phases):
        if not self.available():
            self.status.set("Conclua a atividade atual antes de iniciar.");return
        cancel=threading.Event();events=queue.Queue();results=queue.Queue()
        self.cancel=cancel;self.events=events;self.results=results
        self.tracker=SetupProgress(phases=phases)
        self.tracker.event(phases[0],"Iniciando verificação…")
        def work():
            try:return True,action(cancel,events.put)
            except (OSError,ValueError,RuntimeError,PermissionError) as exc:return False,str(exc)[:500]
            except Exception:return False,"Operação não concluída. Tente diagnosticar novamente."
        if not worker_for(self.hub).start(work,results.put):return
        self.busy=True;self.bar.configure(maximum=len(phases),value=0)
        for b in (self.ai,self.diagnose,self.install,self.manage,self.select):b.configure(state="disabled")
        self.stop.configure(state="normal")
        self.poll()
    def request_cancel(self):
        if self.cancel:self.cancel.set()
        self.status.set("Cancelamento solicitado. Aguardando a etapa atual terminar; Windows pode continuar a manutenção.")
    def poll(self):
        try:
            while True:self.bar.configure(value=self.tracker.event(*self.events.get_nowait()))
        except queue.Empty:pass
        if not self.cancel.is_set():self.status.set(self.tracker.label())
        try:ok,msg=self.results.get_nowait()
        except queue.Empty:self.window.after(200,self.poll);return
        self.busy=False
        if ok and not self.cancel.is_set():
            self.tracker.finish();self.bar.configure(value=len(self.tracker.phases))
        self.status.set(("Concluído. " if ok and not self.cancel.is_set() else "Verifique o resultado. ")+msg)
        for b in (self.ai,self.diagnose,self.install,self.manage):b.configure(state="normal")
        self.select.configure(state="readonly");self.stop.configure(state="disabled")
    def show_removal(self):
        if not self.available():self.status.set("Conclua a atividade atual antes de remover componentes.");return
        try:plan=removal_plan(self.inventory)
        except (OSError,ValueError):self.status.set("Inventário inválido. Remoção automática bloqueada.");return
        w=tk.Toplevel(self.window);w.title("Aeris · Componentes e desinstalação");w.transient(self.window);w.geometry("580x450")
        box=ttk.Frame(w,padding=16);box.pack(fill="both",expand=True)
        ttk.Label(box,text="Gerenciar componentes",style="Experience.Title.TLabel").pack()
        for name,detail in plan:
            ttk.Label(box,text=name,font=("Segoe UI",10,"bold")).pack(anchor="w",pady=(8,0))
            ttk.Label(box,text=detail,wraplength=520,justify="left").pack(fill="x")
        buttons=ttk.Frame(box);buttons.pack(side="bottom",fill="x",pady=8)
        def cleanup():
            if not self.available():return
            if not messagebox.askyesno("Remover modelos locais?","Excluir apenas o armazenamento exclusivo registrado do Aeris? Modelos precisarão ser baixados novamente. Dados pessoais e componentes compartilhados serão preservados.",parent=w):return
            self.hub.conversation.ai_runtime.close();reset_endpoint()
            try:remove_private_models(self.hub.settings.path,self.inventory,confirmed=True)
            except (OSError,ValueError) as exc:messagebox.showerror("Remoção não concluída",str(exc),parent=w);return
            self.hub.conversation.model.set("")
            self.hub.conversation.ready_state.set("Modelos locais removidos. Prepare a IA novamente.")
            w.destroy();self.status.set("Modelos exclusivos removidos.")
        def uninstall():
            try:open_windows_apps()
            except OSError as exc:messagebox.showerror("Aeris",str(exc),parent=w)
        ttk.Button(buttons,text="Remover modelos exclusivos",command=cleanup,style="Experience.Stop.TButton").pack(side="left")
        ttk.Button(buttons,text="Desinstalar Aeris no Windows",command=uninstall).pack(side="right")
        apply_tree(w,self.hub.settings.appearance.theme)
        w.grab_set()
