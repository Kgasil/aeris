"""Always-accessible privacy center; no monitoring or telemetry."""
import tkinter as tk
from tkinter import ttk, messagebox
from aeris.permissions_ui import review_bulk_permissions
from aeris.privacy import inventory, mask_text

class PrivacyWindow:
    def __init__(self, hub):
        self.hub=hub
        self.window=tk.Toplevel(hub.root)
        self.window.title('Aeris · Privacidade')
        self.window.geometry('780x650'); self.window.minsize(560,500)
        self.window.bind('<Escape>',lambda _:self.window.destroy())
        frame=ttk.Frame(self.window,padding=18); frame.pack(fill='both',expand=True)
        ttk.Label(frame,text='Privacidade e controle',font=('Segoe UI',21,'bold'),anchor='center').pack(fill='x')
        ttk.Label(frame,text='Veja os acessos desta sessão e escolha o que manter no computador.',
                  wraplength=490,justify='center',anchor='center').pack(fill='x',pady=(4,8))
        self.access_summary=tk.StringVar(self.window)
        self.records_summary=tk.StringVar(self.window)
        self.vaults_summary=tk.StringVar(self.window)
        summary=ttk.Frame(frame); summary.pack(fill='x',pady=(0,8))
        for column,(title,value) in enumerate((
                ('Acessos autorizados',self.access_summary), ('Itens na sessão',self.records_summary),
                ('Cofres desbloqueados',self.vaults_summary))):
            summary.columnconfigure(column,weight=1,uniform='privacy')
            item=ttk.Frame(summary,padding=(10,7),style='Experience.Card.TFrame')
            item.grid(row=0,column=column,sticky='nsew',padx=3)
            ttk.Label(item,textvariable=value,style='Experience.Detail.TLabel',anchor='center').pack(fill='x')
            ttk.Label(item,text=title,style='Experience.Card.TLabel',anchor='center').pack(fill='x')
        footer=ttk.Frame(frame); footer.pack(side='bottom',fill='x')
        actions=ttk.Frame(footer); actions.pack(fill='x')
        for i,(label,cmd) in enumerate([('Gerenciar permissões',hub.open_permissions),('Revogar todos os acessos',self.revoke),('Bloquear cofres',self.lock),('Limpar sessão',self.clear),('Atualizar painel',self.refresh),('Ocultar atalho flutuante',self.hide)]):
            style='Aeris.Primary.TButton' if i==0 else 'Aeris.Stop.TButton' if i==1 else 'TButton'
            ttk.Button(actions,text=label,command=cmd,style=style).grid(row=i//2,column=i%2,sticky='ew',padx=2,pady=2)
        actions.columnconfigure(0,weight=1); actions.columnconfigure(1,weight=1)
        self.status=tk.StringVar(self.window,'')
        ttk.Label(footer,textvariable=self.status,wraplength=495).pack(anchor='w',pady=(4,0))
        tabs=self.tabs=ttk.Notebook(frame); tabs.pack(fill='both',expand=True,pady=(0,8))
        tabs.enable_traversal()
        overview=ttk.Frame(tabs,padding=10); tabs.add(overview,text='Visão geral')
        self.overview=tk.Text(overview,wrap='word',height=1,padx=12,pady=10,font=('Segoe UI',11),relief='flat',highlightthickness=1)
        overview_bar=ttk.Scrollbar(overview,command=self.overview.yview)
        self.overview.configure(yscrollcommand=overview_bar.set)
        overview_bar.pack(side='right',fill='y'); self.overview.pack(fill='both',expand=True)
        self.overview.tag_configure('heading',font=('Segoe UI',11,'bold'))
        for title,body in (
                ('Dados da sessão','Use Limpar sessão para descartar rascunhos e registros temporários. Cópias em disco e a área de transferência do Windows permanecem.'),
                ('Registros salvos','Bloqueie os cofres ao terminar. A aba Detalhes mostra a presença de arquivos conhecidos, como a chave externa protegida.'),
                ('Acesso externo','O chat externo exige confirmação por envio. Revogar acessos bloqueia novas operações do Aeris.')):
            self.overview.insert('end',title+'\n','heading')
            self.overview.insert('end',body+'\n\n')
        self.overview.configure(state='disabled')
        details=ttk.Frame(tabs,padding=8); tabs.add(details,text='Detalhes')
        self.report=tk.Text(details,wrap='word',height=1,state='disabled',padx=12,pady=10,font=('Segoe UI',11),relief='flat',highlightthickness=1)
        bar=ttk.Scrollbar(details,command=self.report.yview); self.report.configure(yscrollcommand=bar.set)
        bar.pack(side='right',fill='y'); self.report.pack(fill='both',expand=True)
        permissions=ttk.Frame(tabs,padding=8); tabs.add(permissions,text='Acessos')
        self.granted_only=tk.BooleanVar(self.window,False)
        ttk.Checkbutton(permissions,text='Somente acessos autorizados',variable=self.granted_only,command=self.refresh).pack(anchor='w')
        self.grants=tk.Listbox(permissions,exportselection=False)
        bar=ttk.Scrollbar(permissions,command=self.grants.yview); self.grants.configure(yscrollcommand=bar.set)
        bar.pack(side='right',fill='y'); self.grants.pack(fill='both',expand=True)
        masking=ttk.Frame(tabs,padding=8); tabs.add(masking,text='Mascarar')
        ttk.Label(masking,text='Prévia local: e-mail, CPF, CNPJ e telefone brasileiro formatados. Não detecta todos os dados sensíveis; revise o resultado.',wraplength=480).pack(anchor='w')
        ttk.Label(masking,text='Texto original',font=('Segoe UI',11,'bold')).pack(anchor='w',pady=(4,0))
        self.original=tk.Text(masking,height=4,wrap='word',padx=10,pady=8,relief='flat',highlightthickness=1); self.original.pack(fill='both',expand=True,pady=4)
        self.original.bind('<<Modified>>',self.invalidate)
        ttk.Button(masking,text='Gerar prévia mascarada',command=self.mask,style='Aeris.Primary.TButton').pack(fill='x')
        ttk.Label(masking,text='Resultado para revisar',font=('Segoe UI',11,'bold')).pack(anchor='w',pady=(6,0))
        self.preview=tk.Text(masking,height=4,wrap='word',state='disabled',padx=10,pady=8,relief='flat',highlightthickness=1); self.preview.pack(fill='both',expand=True,pady=4)
        self.mask_status=tk.StringVar(self.window,'Nenhum texto processado.')
        ttk.Label(masking,textvariable=self.mask_status,wraplength=480).pack(anchor='w')
        ttk.Button(masking,text='Limpar texto e prévia',command=self.reset_mask).pack(fill='x')
        from aeris.storage_ui import StoragePanel
        storage=ttk.Frame(tabs,padding=8); tabs.add(storage,text='Cópias')
        self.storage_panel=StoragePanel(storage,hub,self.refresh)
        from aeris.autosave_ui import AutoSavePanel
        auto=ttk.Frame(tabs,padding=8); tabs.add(auto,text='Automático')
        self.auto_panel=AutoSavePanel(auto,hub,self.refresh)
        for widget in (self.overview,self.report,self.original,self.preview):
            widget.bind('<Tab>',lambda event:event.widget.tk_focusNext().focus_set() or 'break')
            widget.bind('<Shift-Tab>',lambda event:event.widget.tk_focusPrev().focus_set() or 'break')
        self.refresh()
    def refresh(self):
        self.storage_panel.refresh()
        self.auto_panel.refresh()
        grants,files,stores,locks=inventory(self.hub)
        self.access_summary.set(f'{sum(v for _,v in grants)} de {len(grants)}')
        self.records_summary.set(str(sum(count for _,count in stores)))
        self.vaults_summary.set(f'{sum(state=="Desbloqueado" for _,state in locks)} de {len(locks)}')
        lines=[f'Permissões autorizadas: {sum(v for _,v in grants)}/{len(grants)}','\nArquivos locais conhecidos (somente presença):']
        lines.extend(f'  {name}: {state}' for name,state in files)
        lines.append('\nItens em memória (não inclui rascunhos abertos):')
        lines.extend(f'  {name.capitalize()}: {count}' for name,count in stores)
        lines.append('\nCofres:'); lines.extend(f'  {name}: {state}' for name,state in locks)
        lines.append('\nInventário parcial. Backups externos, cópias de recuperação, cache de modelos, memória residual e clipboard do Windows não são examinados.')
        self.report.configure(state='normal'); self.report.delete('1.0','end'); self.report.insert('1.0','\n'.join(lines)); self.report.configure(state='disabled')
        self.grants.delete(0,'end')
        for name,allowed in grants:
            if not self.granted_only.get() or allowed: self.grants.insert('end',('Autorizado: ' if allowed else 'Negado: ')+name)
    def revoke(self):
        message = review_bulk_permissions(self.hub, self.window, grant=False)
        if message is not None:
            self.refresh()
            self.status.set(message)
    def lock(self):
        if not messagebox.askyesno('Bloquear cofres?', 'Descartar rascunhos não salvos de Vault, Bookmarks e Autofill? Registros salvos serão preservados.',parent=self.window): return
        if not self.window.winfo_exists(): return
        self.hub.lock_protected(); self.refresh(); self.status.set('Cofres bloqueados.')
    def clear(self):
        if self.hub.clear_session(): self.status.set('Sessão limpa. Clipboard e registros protegidos preservados.')
    def hide(self):
        self.hub.hide_spotlight(); self.status.set('Spotlight oculto nesta sessão.')
    def set_preview(self,text):
        self.preview.configure(state='normal'); self.preview.delete('1.0','end'); self.preview.insert('1.0',text); self.preview.configure(state='disabled')
    def invalidate(self,_=None):
        if self.original.edit_modified():
            self.original.edit_modified(False); self.set_preview(''); self.mask_status.set('Texto alterado. Gere uma nova prévia.')
    def mask(self):
        self.original.edit_modified(False)
        try: result=mask_text(self.original.get('1.0','end-1c'))
        except ValueError: self.set_preview(''); self.mask_status.set('Limite de 20.000 caracteres.'); return
        self.set_preview(result.text)
        counts='; '.join(f'{name}: {n}' for name,n in result.counts)
        self.mask_status.set(f'{sum(n for _,n in result.counts)} padrões mascarados. {counts}. Revise: não é anonimização garantida.')
    def reset_mask(self):
        self.original.delete('1.0','end'); self.original.edit_modified(False); self.set_preview(''); self.mask_status.set('Nenhum texto processado.')
