"""Card library for the existing desktop registry and application routes."""
import tkinter as tk
from tkinter import ttk

from aeris.experience_help import HELP
from aeris.settings import FAVORITES
from aeris.theme import PALETTES, TYPE, apply_tree
from aeris.tool_guides import GUIDES
from aeris.tool_guides_i18n import ENGLISH, SPANISH
from aeris.tool_guides_next import NEXT_TOOL_GUIDES
from aeris.tool_guides_next_i18n import NEXT_ENGLISH, NEXT_SPANISH

ALL_GUIDES = GUIDES | NEXT_TOOL_GUIDES
GUIDES_BY_LANGUAGE = {
    'Português (Brasil)': ALL_GUIDES,
    'English': ENGLISH | NEXT_ENGLISH,
    'Español': SPANISH | NEXT_SPANISH,
}
GUIDE_LABELS = {
    'Português (Brasil)': ('Idioma do guia', 'Fechar', (
        'Quando usar', 'Antes de começar', 'Passo a passo', 'O que acontece', 'Se algo falhar',
    )),
    'English': ('Guide language', 'Close', (
        'When to use it', 'Before you begin', 'Steps', 'What happens', 'If something goes wrong',
    )),
    'Español': ('Idioma de la guía', 'Cerrar', (
        'Cuándo usarla', 'Antes de empezar', 'Pasos', 'Qué sucede', 'Si algo falla',
    )),
}


class ToolLibrary(ttk.Frame):
    def __init__(self, master, *, index, labels, categories, theme, open_tool,
                 favorites, toggle_favorite, recents, query=None, open_list=None):
        super().__init__(master,padding=(16,12))
        self.index=index
        self.labels=labels
        self.categories={'Todas':'Todas as categorias',**categories}
        self.open_tool=open_tool
        self.favorites=favorites
        self.toggle_favorite=toggle_favorite
        self.recents=recents
        self.query=query if query is not None else tk.StringVar(self)
        self.category=tk.StringVar(self,value=self.categories['Todas'])
        self.scope=tk.StringVar(self,value='Todas')
        self.visible=()
        self.cards={}
        self.favorite_buttons={}
        self.open_buttons={}
        self.card_labels={}
        self.columns=1
        self.guide_language = 'Português (Brasil)'

        heading=ttk.Label(self,text='Biblioteca de ferramentas',font=TYPE['title'],anchor='center')
        heading.pack(fill='x',pady=(0,10))
        if open_list is not None:
            ttk.Button(self,text='Ver em lista',command=open_list).pack(anchor='e',pady=(0,6))
        filters=ttk.Frame(self)
        filters.pack(fill='x')
        filters.columnconfigure(0,weight=1)
        ttk.Label(filters,text='Pesquisar ferramentas').grid(row=0,column=0,sticky='w')
        ttk.Label(filters,text='Categoria').grid(row=0,column=1,sticky='w',padx=(8,0))
        self.search=ttk.Entry(filters,textvariable=self.query,width=12)
        self.search.grid(row=1,column=0,sticky='ew')
        self.search.bind('<Escape>',lambda _:self.query.set('') or 'break')
        self.search.bind('<Down>',self.focus_first)
        self.category_box=ttk.Combobox(filters,textvariable=self.category,
                                       values=tuple(self.categories.values()),state='readonly',width=19)
        self.category_box.grid(row=1,column=1,sticky='ew',padx=(8,0))
        self.category_box.bind('<<ComboboxSelected>>',lambda _:self.refresh(rewind=True))

        scopes=ttk.Frame(self)
        scopes.pack(fill='x',pady=(9,6))
        for name in ('Todas','Favoritas','Recentes'):
            ttk.Radiobutton(scopes,text=name,variable=self.scope,value=name,
                            command=lambda:self.refresh(rewind=True)).pack(side='left',padx=(0,10))
        self.result=tk.StringVar(self)
        ttk.Label(scopes,textvariable=self.result,style='Aeris.Muted.TLabel').pack(side='right')
        self.status=tk.StringVar(self)
        self.status_label=ttk.Label(self,textvariable=self.status,style='Aeris.Muted.TLabel',wraplength=320)

        body=ttk.Frame(self)
        body.pack(fill='both',expand=True)
        self.canvas=tk.Canvas(body,highlightthickness=0,borderwidth=0,takefocus=False)
        scroll=ttk.Scrollbar(body,orient='vertical',command=self.canvas.yview)
        scroll.pack(side='right',fill='y')
        self.canvas.configure(yscrollcommand=scroll.set)
        self.canvas.pack(side='left',fill='both',expand=True)
        self.content=ttk.Frame(self.canvas)
        self.content_id=self.canvas.create_window((0,0),window=self.content,anchor='nw')
        self.content.bind('<Configure>',self.update_scroll)
        self.canvas.bind('<Configure>',self.resize)
        self.bind_wheel(self.canvas)
        self.bind_wheel(self.content)
        self.empty=ttk.Label(self.content,style='Aeris.Muted.TLabel',wraplength=290,justify='left')

        self.apply_theme(theme)
        self.query_trace=self.query.trace_add('write',lambda *_:self.refresh(rewind=True))
        self.bind('<Destroy>',self.remove_trace,add='+')
        self.refresh()

    def remove_trace(self,event):
        if event.widget is self:
            self.query.trace_remove('write',self.query_trace)

    def apply_theme(self,theme):
        self.theme=theme
        palette=PALETTES[theme]
        style=ttk.Style(self)
        style.configure('Library.Card.TFrame',background=palette['field'])
        style.configure('Library.Category.TLabel',background=palette['field'],foreground=palette['forest'],font=TYPE['section'])
        style.configure('Library.Name.TLabel',background=palette['field'],foreground=palette['deep'],font=TYPE['subtitle'])
        style.configure('Library.Body.TLabel',background=palette['field'],foreground=palette['secondary'],font=TYPE['body'])
        self.canvas.configure(background=palette['air'])

    def refresh(self, *, rewind=False):
        category=next((key for key,label in self.categories.items() if self.category.get()==label),'Todas')
        rows=self.index.search(self.query.get(),category)
        favorites=set(self.favorites())
        scope=self.scope.get()
        if scope=='Favoritas':
            rows=tuple(m for m in rows if m.name in favorites)
        elif scope=='Recentes':
            by_name={m.name:m for m in rows}
            rows=tuple(by_name[name] for name in dict.fromkeys(self.recents()) if name in by_name)
        self.visible=rows
        self.result.set(f'{len(rows)} de {len(self.index.rows)}')
        for card in self.cards.values():
            card.grid_remove()
        for module in rows:
            if module.name not in self.cards:
                self.build_card(module)
            button=self.favorite_buttons.get(module.name)
            if button is not None:
                button.configure(text='Remover favorito' if module.name in favorites else 'Favoritar')
        if rewind:
            self.status_label.pack_forget()
            self.canvas.yview_moveto(0)
        self.layout_cards()

    def build_card(self,module):
        name=module.name
        label=self.labels.get(name,name)
        description,example=HELP.get(name,(module.description,''))
        card=ttk.Frame(self.content,padding=(12,10),style='Library.Card.TFrame')
        self.cards[name]=card
        ttk.Label(card,text=self.categories.get(module.category,module.category),style='Library.Category.TLabel').pack(anchor='w')
        title=ttk.Label(card,text=label,style='Library.Name.TLabel',justify='left')
        title.pack(fill='x',anchor='w',pady=(2,4))
        body=ttk.Label(card,text=description,style='Library.Body.TLabel',justify='left')
        body.pack(fill='x',anchor='w',pady=(0,8))
        self.card_labels[name]=(title,body)
        actions=ttk.Frame(card,style='Library.Card.TFrame')
        actions.pack(fill='x',side='bottom')
        route=ttk.Frame(actions,style='Library.Card.TFrame')
        route.pack(fill='x')
        open_button=ttk.Button(route,text='Abrir',style='Aeris.Primary.TButton',command=lambda:self.activate(name))
        open_button.pack(side='left')
        self.open_buttons[name]=open_button
        if example:
            ttk.Button(route,text='Como usar',command=lambda:self.show_guide(name,label,description,example)).pack(side='left',padx=(5,0))
        if name in FAVORITES:
            favorite=ttk.Button(actions,command=lambda:self.change_favorite(name))
            favorite.pack(anchor='w',pady=(5,0))
            self.favorite_buttons[name]=favorite
        self.bind_card(card,card)

    def bind_card(self,widget,card):
        self.bind_wheel(widget)
        if isinstance(widget,ttk.Button):
            widget.bind('<FocusIn>',lambda _:self.reveal(card),add='+')
        for child in widget.winfo_children():
            self.bind_card(child,card)

    def show_guide(self,name,label,description,example):
        window=tk.Toplevel(self)
        window.title(f'Aeris · {label}')
        window.transient(self.winfo_toplevel())
        frame=ttk.Frame(window,padding=18)
        frame.pack(fill='both',expand=True)
        ttk.Label(frame,text=label,font=TYPE['detail'],wraplength=360).pack(fill='x')
        if name in ALL_GUIDES:
            window.geometry('505x490')
            window.minsize(390,360)
            languages = ttk.Frame(frame)
            languages.pack(fill='x', pady=(8, 0))
            caption = ttk.Label(languages)
            caption.pack(side='left', padx=(0, 8))
            selector = ttk.Combobox(languages, values=tuple(GUIDES_BY_LANGUAGE), state='readonly', width=18)
            selector.set(self.guide_language)
            selector.pack(side='left')

            close = ttk.Button(frame, command=window.destroy)
            close.pack(side='bottom', anchor='e', pady=(6, 0))
            body=ttk.Frame(frame)
            body.pack(fill='both',expand=True,pady=(8,0))
            text=tk.Text(body,wrap='word',width=1,height=1,padx=12,pady=8,font=TYPE['body'],takefocus=True)
            scrollbar=ttk.Scrollbar(body,orient='vertical',command=text.yview)
            scrollbar.pack(side='right',fill='y')
            text.configure(yscrollcommand=scrollbar.set)
            text.pack(side='left',fill='both',expand=True)
            text.tag_configure('heading',font=TYPE['subtitle'])

            def render_guide(_=None):
                self.guide_language = selector.get()
                guide = GUIDES_BY_LANGUAGE[self.guide_language][name]
                caption_text, close_text, headings = GUIDE_LABELS[self.guide_language]
                caption.configure(text=caption_text)
                close.configure(text=close_text)
                text.configure(state='normal')
                text.delete('1.0', 'end')
                if self.guide_language == 'Português (Brasil)':
                    text.insert('end', description + '\n\n')
                sections = (guide.when, guide.needs, guide.steps, guide.result, guide.troubleshooting)
                for heading, section in zip(headings, sections):
                    text.insert('end', heading + '\n', 'heading')
                    text.insert('end', section + '\n\n')
                text.configure(state='disabled')
                text.yview_moveto(0)

            selector.bind('<<ComboboxSelected>>', render_guide)
            render_guide()
            text.bind('<Tab>',lambda event:self.guide_focus(event.widget.tk_focusNext()))
            text.bind('<Shift-Tab>',lambda event:self.guide_focus(event.widget.tk_focusPrev()))
            text.focus_set()
        else:
            close = ttk.Button(frame, text='Fechar', command=window.destroy)
            close.pack(side='bottom', anchor='e', pady=(6, 0))
            ttk.Label(frame,text=description,wraplength=360,justify='left').pack(fill='x',pady=(8,6))
            ttk.Label(frame,text=example,wraplength=360,justify='left').pack(fill='x',pady=(4,10))
            close.focus_set()
        window.bind('<Escape>',lambda _:window.destroy())
        apply_tree(window,self.theme)
        window.grab_set()

    @staticmethod
    def guide_focus(widget):
        widget.focus_set()
        return 'break'

    def activate(self,name):
        self.open_tool(name)
        self.refresh()

    def change_favorite(self,name):
        was_favorite=name in self.favorites()
        self.toggle_favorite(name)
        self.refresh()
        if was_favorite==(name in self.favorites()):
            self.status.set('Não foi possível salvar a preferência.')
            self.status_label.pack(fill='x',before=self.canvas.master,pady=(0,5))
        else:
            self.status_label.pack_forget()
            if self.scope.get()=='Favoritas' and was_favorite:
                self.focus_first()

    def focus_first(self,_=None):
        if self.visible:
            self.open_buttons[self.visible[0].name].focus_set()
        else:
            self.search.focus_set()
        return 'break'

    def resize(self,event):
        self.canvas.itemconfigure(self.content_id,width=event.width)
        self.columns=3 if event.width>=840 else 2 if event.width>=544 else 1
        self.layout_cards()

    def layout_cards(self):
        wrap=max(190,self.canvas.winfo_width()//self.columns-40)
        for index in range(3):
            self.content.columnconfigure(index,weight=int(index<self.columns),uniform='tools' if index<self.columns else '')
        if not self.visible:
            text={'Favoritas':'Marque ferramentas como favoritas para encontrá-las aqui.',
                  'Recentes':'As ferramentas abertas nesta sessão aparecem aqui.'}.get(self.scope.get())
            if self.query.get().strip() or self.category.get()!=self.categories['Todas'] or not text:
                text='Nenhuma ferramenta encontrada. Experimente outro termo ou categoria.'
            self.empty.configure(text=text)
            self.empty.grid(row=0,column=0,sticky='w',padx=12,pady=12)
            return
        self.empty.grid_remove()
        for index,module in enumerate(self.visible):
            name=module.name
            row,column=divmod(index,self.columns)
            self.cards[name].grid(row=row,column=column,sticky='nsew',padx=(0,8),pady=(0,8))
            for label in self.card_labels[name]:
                label.configure(wraplength=wrap)

    def update_scroll(self,_=None):
        self.canvas.configure(scrollregion=self.canvas.bbox('all'))

    def bind_wheel(self,widget):
        widget.bind('<MouseWheel>',self.wheel,add='+')
        widget.bind('<Button-4>',self.wheel,add='+')
        widget.bind('<Button-5>',self.wheel,add='+')

    def wheel(self,event):
        if event.num in (4,5):
            units=-1 if event.num==4 else 1
        else:
            units=-1 if event.delta>0 else 1
        self.canvas.yview_scroll(3*units,'units')
        return 'break'

    def reveal(self,card):
        top=self.canvas.canvasy(0)
        height=self.canvas.winfo_height()
        position=card.winfo_y()
        end=position+card.winfo_height()
        total=max(1,self.content.winfo_height())
        if position<top:
            self.canvas.yview_moveto(position/total)
        elif end>top+height:
            self.canvas.yview_moveto(max(position if card.winfo_height()>height else end-height,0)/total)
