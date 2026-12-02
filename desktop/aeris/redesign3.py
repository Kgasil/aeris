"""Redesign 3.0 / M01: native shell with the existing permission-aware backend.

Design tokens from the approved private concept (no prototype code or user data).
Use only via the explicit source review entry point until accepted.
"""
import tkinter as tk
from tkinter import ttk, messagebox
from aeris.experience import CATEGORIES, NAMES, ExperienceHub
from aeris.tool_library_ui import ToolLibrary
from aeris.theme import PALETTES, wind_mark

# Semantic, technology-neutral tokens; the private Web may reuse these values.
TOKENS = {
    "Escuro": dict(bg="#101b17", sidebar="#15241e", surface="#1a2b23",
                   panel="#20362b", line="#31473b", text="#eaf1eb",
                   muted="#a0b8a8", accent="#a1d5b2", accentink="#143025",
                   danger="#efa9a2", soft="#2b4738"),
    "Claro": dict(bg="#e9eee9", sidebar="#dce6dd", surface="#f4f6f2",
                  panel="#e1ebe1", line="#c3d1c5", text="#263a2d",
                  muted="#546c5d", accent="#356c4e", accentink="#ffffff",
                  danger="#a7423c", soft="#ccdfd0"),
}
SPACE = (4, 8, 12, 16, 24, 32)
NAV_WIDTH, RAIL_WIDTH = 238, 74
NARROW_RAIL_WIDTH = 54
HOME_EDITOR_WIDTH = 800
NAV = (
    ("Início", "home", "home"), ("Conversar", "chat", "chat"),
    ("Tela", "screen", "screen"), ("Anotações", "notes", "notes"),
    ("Reuniões", "meeting", "meeting"), ("Tarefas", "tasks", "tasks"),
    ("Ferramentas", "catalog", "catalog"),
    ("Configurações", "appearance", "settings"),
    ("Privacidade", "privacy", "shield"), ("Permissões", "permissions", "lock"),
)
TILES = (
    ("screen", "Perguntar sobre a tela", "Capture e analise com os controles existentes.", "screen"),
    ("tasks", "Organizar tarefas", "Abra sua lista de tarefas local.", "tasks"),
    ("meeting", "Preparar reunião", "Acesse transcrição e anotações.", "meeting"),
    ("catalog", "Explorar 50 ferramentas", "Encontre e abra as ferramentas existentes.", "catalog"),
    ("chat", "Escolher minha IA", "Confira os modelos locais já disponíveis.", "ai"),
    ("settings", "Preparar meu Aeris", "Configure IA, fala e componentes opcionais.", "setup"),
)

def native_palette(name):
    t = TOKENS[name]
    return dict(air=t["bg"], soft=t["panel"], natural=t["accent"],
                forest=t["accent"], deep=t["text"], muted=t["line"],
                secondary=t["muted"], focus=t["accent"], field=t["surface"],
                selected=t["soft"], select_text=t["text"], primary=t["accent"],
                primary_hover=t["accent"], primary_text=t["accentink"],
                sidebar=t["sidebar"], sidebar_text=t["text"],
                sidebar_muted=t["accent"], sidebar_hover=t["panel"],
                nav_selected=t["soft"], nav_text=t["text"],
                success=t["accent"], info="#9ec9f4" if name=="Escuro" else "#245d8c",
                warning="#f2c56e" if name=="Escuro" else "#805500", danger=t["danger"])

def configure_redesign(root, name):
    t = TOKENS[name]
    s = ttk.Style(root)
    for role, bg, fg, font in (
        ("R3.Title", "bg", "text", ("Segoe UI", 26, "bold")),
        ("R3.Muted", "bg", "muted", ("Segoe UI", 11)),
        ("R3.Eyebrow", "bg", "accent", ("Segoe UI", 9, "bold")),
        ("R3.Section", "bg", "text", ("Segoe UI", 15, "bold")),
        ("R3.CardTitle", "surface", "text", ("Segoe UI", 12, "bold")),
        ("R3.CardMuted", "surface", "muted", ("Segoe UI", 10)),
        ("R3.CardAccent", "surface", "accent", ("Segoe UI", 10, "bold")),
        ("R3.TileIcon", "panel", "accent", ("Segoe UI", 10)),
        ("R3.SideText", "sidebar", "text", ("Segoe UI", 10)),
        ("R3.SideMuted", "sidebar", "muted", ("Segoe UI", 9)),
        ("R3.Brand", "sidebar", "text", ("Segoe UI", 23, "bold")),
    ):
        s.configure(role+".TLabel", background=t[bg], foreground=t[fg], font=font)
    for role, bg in (("R3.Main", "bg"), ("R3.Card", "surface"),
                     ("R3.Side", "sidebar"), ("R3.Icon", "panel")):
        s.configure(role+".TFrame", background=t[bg], borderwidth=0)
    for role, bg, fg, anchor in (("R3.Nav", "sidebar", "text", "w"),
            ("R3.Active", "soft", "accent", "w"), ("R3.Rail", "sidebar", "text", "center"),
            ("R3.RailActive", "soft", "accent", "center"),
            ("R3.Primary", "accent", "accentink", "center"),
            ("R3.CardLink", "surface", "accent", "w"),
            ("R3.Quiet", "panel", "text", "center")):
        key=role+".TButton"
        s.configure(key, background=t[bg], foreground=t[fg], padding=(9,7),
                    borderwidth=0, relief="flat", anchor=anchor,
                    font=("Segoe UI",10,"bold" if role in ("R3.Active","R3.RailActive","R3.Primary") else "normal"))
        s.map(key, background=[("active",t["soft"] if role!="R3.Primary" else t["accent"])],
              foreground=[("disabled",t["muted"])],
              focuscolor=[("focus",t[fg])], bordercolor=[("focus",t["accent"])])

# Small vector icons, no icon font/dependency, no external resource.
def icon_image(master, kind, ink, size=22):
    img=tk.PhotoImage(master=master,width=size,height=size)
    paths={
        "spark": [[(11,2),(13,8),(19,11),(13,13),(11,20),(9,13),(3,11),(9,8),(11,2)]],
        "home": [[(3,10),(11,3),(19,10)],[(5,9),(5,19),(17,19),(17,9)],[(9,19),(9,13),(13,13),(13,19)]],
        "chat": [[(3,4),(19,4),(19,15),(10,15),(5,19),(5,15),(3,15),(3,4)]],
        "screen": [[(2,3),(20,3),(20,15),(2,15),(2,3)],[(11,15),(11,19)],[(6,19),(16,19)]],
        "notes": [[(5,2),(17,2),(17,20),(5,20),(5,2)],[(8,7),(14,7)],[(8,11),(14,11)],[(8,15),(13,15)]],
        "meeting": [[(4,19),(4,15),(8,12),(12,15),(12,19)],[(14,12),(18,15),(18,19)],[(6,7),(8,5),(10,7),(8,9),(6,7)],[(14,7),(16,5),(18,7),(16,9),(14,7)]],
        "tasks": [[(4,5),(7,8),(11,3)],[(13,6),(19,6)],[(4,13),(7,16),(11,11)],[(13,14),(19,14)]],
        "catalog": [[(3,3),(9,3),(9,9),(3,9),(3,3)],[(13,3),(19,3),(19,9),(13,9),(13,3)],[(3,13),(9,13),(9,19),(3,19),(3,13)],[(13,13),(19,13),(19,19),(13,19),(13,13)]],
        "settings": [[(3,5),(19,5)],[(3,11),(19,11)],[(3,17),(19,17)],[(7,3),(7,7)],[(15,9),(15,13)],[(10,15),(10,19)]],
        "shield": [[(11,2),(19,5),(18,13),(15,17),(11,20),(7,17),(4,13),(3,5),(11,2)],[(7,11),(10,14),(15,8)]],
        "lock": [[(5,10),(17,10),(17,20),(5,20),(5,10)],[(7,10),(7,6),(9,3),(13,3),(15,6),(15,10)],[(11,14),(11,17)]],
        "collapse": [[(3,3),(19,3),(19,19),(3,19),(3,3)],[(8,3),(8,19)],[(15,7),(11,11),(15,15)]],
    }
    for path in paths.get(kind,paths["chat"]):
        for (x,y),(xx,yy) in zip(path,path[1:]):
            steps=max(abs(xx-x),abs(yy-y),1)
            for i in range(steps+1):
                a=round(x+(xx-x)*i/steps); b=round(y+(yy-y)*i/steps)
                img.put(ink,to=(a,b,min(size,a+2),min(size,b+2)))
    return img

def shell_layout(width, collapsed):
    if width <= 580:
        return NARROW_RAIL_WIDTH, 1, 12, 18
    if width <= 900:
        return RAIL_WIDTH, 2, 20, 24
    return (RAIL_WIDTH if collapsed else NAV_WIDTH), 3, 34, 30


def outline_points(width, height, radius):
    x, y = max(1, width - 1), max(1, height - 1)
    r = min(radius, x / 2, y / 2)
    return (r, 1, x-r, 1, x, 1, x, r, x, y-r, x, y,
            x-r, y, r, y, 1, y, 1, y-r, 1, r, 1, 1)


class HomeSurface(tk.Canvas):
    """Rounded paint around native, keyboard-accessible controls."""

    def __init__(self, parent, theme, *, radius, inset, minimum=1):
        super().__init__(parent, width=1, height=minimum, highlightthickness=0, borderwidth=0)
        self.radius, self.inset, self.minimum = radius, inset, minimum
        self.shape = self.create_polygon(*outline_points(3,3,radius),smooth=True,splinesteps=16)
        self.content = ttk.Frame(self, style="R3.Card.TFrame")
        self.content_item = self.create_window(inset, inset, anchor="nw", window=self.content)
        self.bind("<Configure>", self.resize_surface)
        self.content.bind("<Configure>", self.fit_height)
        self.use_theme(theme)

    def use_theme(self, theme):
        colors = TOKENS[theme]
        self.configure(background=colors["bg"])
        self.itemconfigure(self.shape, fill=colors["surface"], outline=colors["line"], width=1)

    def fit_height(self, _=None):
        height = max(self.minimum, self.content.winfo_reqheight() + 2 * self.inset)
        if int(self.cget("height")) != height:
            self.configure(height=height)

    def resize_surface(self, event):
        self.coords(self.shape, *outline_points(event.width, event.height, self.radius))
        self.itemconfigure(self.content_item, width=max(1, event.width - 2 * self.inset))
        self.fit_height()


class RedesignHub(ExperienceHub):
    """Use all legacy module dispatch/consent logic; replace only the outer shell."""
    def __init__(self, root, settings=None):
        self._icons={}
        self._r3_ready=False
        self._shell_width=901
        self._rail_width=NAV_WIDTH
        self.library=None
        # Process-local only: legacy fallback in a separate launch is unchanged.
        for name in TOKENS:
            PALETTES[name].update(native_palette(name))
        super().__init__(root,settings)
        self.root.bind("<Configure>",self.resize_shell,add="+")
        self.root.bind("<Control-b>",lambda _: self.toggle_sidebar() or "break")
        self.root.bind("<Alt-Home>",lambda _: self.navigate("home") or "break")
        self.root.title("Aeris · Redesign 3.0 (desenvolvimento)")

    def build(self):
        super().build()
        side=self.sidebar
        for child in side.winfo_children():
            child.pack_forget()
        side.configure(style="R3.Side.TFrame",padding=8,width=NAV_WIDTH)
        self.r3_brand=ttk.Frame(side,style="R3.Side.TFrame")
        self.r3_brand.pack(fill="x",pady=(5,10))
        self.r3_mark=wind_mark(self.r3_brand,self.settings.appearance.theme,size=40,surface="sidebar",ink="sidebar_muted")
        self.r3_mark.pack(side="left",padx=4)
        self.r3_name=ttk.Label(self.r3_brand,text="aeris.",style="R3.Brand.TLabel")
        self.r3_name.pack(side="left",padx=4)
        self.r3_caption=ttk.Label(side,text="K&G VISION  ·  DESKTOP",style="R3.SideMuted.TLabel")
        self.r3_caption.pack(anchor="w",padx=8,pady=(0,9))
        self.r3_nav={}
        self.r3_groups=[]
        self.nav_buttons={}
        for label,route,kind in NAV:
            caption = None
            if route in ("home", "appearance"):
                group = "ESPAÇO DE TRABALHO" if route == "home" else "PREFERÊNCIAS"
                caption = ttk.Label(side,text=group,style="R3.SideMuted.TLabel")
                caption.pack(anchor="w",padx=8,pady=(10,4))
            b=ttk.Button(side,text=label,command=lambda r=route:self.dispatch(r),style="R3.Nav.TButton",takefocus=True)
            b.pack(fill="x",pady=1)
            if caption is not None:
                self.r3_groups.append((caption,b))
            b.bind("<Enter>",lambda e,l=label:self.rail_hint.set(l))
            b.bind("<Leave>",lambda e:self.rail_hint.set(""))
            self.r3_nav[route]=(b,label,kind)
        self.r3_toggle=ttk.Button(side,text="Recolher menu",command=self.toggle_sidebar,takefocus=True,style="R3.Nav.TButton")
        self.r3_toggle.pack(side="bottom",fill="x",pady=3)
        self.r3_footer=ttk.Label(side,text="Redesign 3.0 · Em desenvolvimento",style="R3.SideMuted.TLabel")
        self.r3_footer.pack(side="bottom",pady=4)
        self.rail_hint=tk.StringVar(self.root,"")
        self.home=ttk.Frame(self.root,style="R3.Main.TFrame")
        self.home_top=ttk.Frame(self.home,style="R3.Main.TFrame",padding=(28,0),height=63)
        self.home_top.pack(fill="x")
        self.home_top.pack_propagate(False)
        ttk.Label(self.home_top,text="Início",style="R3.Muted.TLabel").pack(side="left")
        ttk.Label(self.home_top,textvariable=self.rail_hint,style="R3.Muted.TLabel").pack(side="left",padx=12)
        ttk.Button(self.home_top,text="Alternar tema",command=self.toggle_theme,style="R3.Quiet.TButton").pack(side="right")
        ttk.Separator(self.home).pack(fill="x")
        self.home_canvas=tk.Canvas(self.home,highlightthickness=0,borderwidth=0,takefocus=True)
        self.home_canvas._aeris_scroll=True
        scroll=ttk.Scrollbar(self.home,orient="vertical",command=self.home_canvas.yview)
        scroll.pack(side="right",fill="y")
        self.home_canvas.pack(side="left",fill="both",expand=True)
        self.home_canvas.configure(yscrollcommand=scroll.set)
        self.home_body=ttk.Frame(self.home_canvas,style="R3.Main.TFrame",padding=(34,30,34,40))
        self.home_item=self.home_canvas.create_window(0,0,anchor="nw",window=self.home_body)
        self.home_body.bind("<Configure>",lambda e:self.home_canvas.configure(scrollregion=self.home_canvas.bbox("all")))
        self.home_canvas.bind("<Configure>",self.home_resize)
        self.home_canvas.bind("<Prior>",lambda e:self.home_canvas.yview_scroll(-1,"pages"))
        self.home_canvas.bind("<Next>",lambda e:self.home_canvas.yview_scroll(1,"pages"))
        self.home_body.columnconfigure(0,weight=1)
        hero=ttk.Frame(self.home_body,style="R3.Main.TFrame")
        hero.grid(row=0,column=0,sticky="ew",pady=(10,28))
        ttk.Label(hero,text="AERIS  ·  ESPAÇO DE TRABALHO",style="R3.Eyebrow.TLabel",anchor="center").pack(fill="x")
        self.hero_badge=tk.Canvas(hero,width=58,height=58,highlightthickness=0,borderwidth=0)
        self.hero_badge.pack(pady=(7,12))
        self.hero_shape=self.hero_badge.create_polygon(*outline_points(58,58,18),smooth=True,splinesteps=16)
        self.hero_picture=self.hero_badge.create_image(29,29)
        ttk.Label(hero,text="Como posso ajudar hoje?",style="R3.Title.TLabel",anchor="center").pack(fill="x")
        self.hero_note=ttk.Label(hero,text="Seu trabalho, suas ferramentas e sua IA. Tudo em um espaço simples.",style="R3.Muted.TLabel",anchor="center",justify="center",wraplength=600)
        self.hero_note.pack(fill="x",pady=(5,0))
        theme=self.settings.appearance.theme
        self.home_composer=HomeSurface(self.home_body,theme,radius=18,inset=14)
        self.home_composer.grid(row=1,column=0,sticky="ew")
        composer=self.home_composer.content
        ttk.Label(composer,text="Peça uma tarefa, escreva uma pergunta ou comece uma conversa",
                  style="R3.CardMuted.TLabel",wraplength=405).pack(anchor="w",pady=(0,6))
        self.home_input=tk.Text(composer,height=3,wrap="word",font=("Segoe UI",11),relief="flat",highlightthickness=1,padx=10,pady=8)
        self.home_input.pack(fill="x")
        self.home_input.bind("<Control-Return>",lambda _:self.open_chat_draft() or "break")
        row=ttk.Frame(composer,style="R3.Card.TFrame");row.pack(fill="x",pady=(8,0))
        ttk.Label(row,text="IA local",style="R3.CardMuted.TLabel").pack(side="left")
        ttk.Button(row,text="Conversar  →",command=self.open_chat_draft,style="R3.Primary.TButton").pack(side="right")
        ttk.Button(row,text="Voz e áudio",command=lambda:self.dispatch("audio"),style="R3.Quiet.TButton").pack(side="right",padx=(0,8))
        self.home_section=ttk.Frame(self.home_body,style="R3.Main.TFrame")
        self.home_section.grid(row=2,column=0,sticky="ew",pady=(24,12))
        ttk.Label(self.home_section,text="O que deseja fazer?",style="R3.Section.TLabel").pack(anchor="w")
        ttk.Label(self.home_section,text="Acesse seus recursos mais usados.",style="R3.Muted.TLabel").pack(anchor="w",pady=(5,0))
        self.tiles=ttk.Frame(self.home_body,style="R3.Main.TFrame")
        self.tiles.grid(row=3,column=0,sticky="ew")
        self.tile_cards=[]
        self.tile_icons=[]
        for kind,title,detail,route in TILES:
            card=HomeSurface(self.tiles,theme,radius=14,inset=18,minimum=140)
            content=card.content
            badge=ttk.Frame(content,style="R3.Icon.TFrame",width=40,height=40)
            badge.pack(anchor="w",pady=(0,8))
            badge.pack_propagate(False)
            icon=ttk.Label(badge,style="R3.TileIcon.TLabel",anchor="center")
            icon.pack(fill="both",expand=True)
            self.tile_icons.append((icon,kind))
            heading=ttk.Label(content,text=title,style="R3.CardTitle.TLabel",wraplength=185,justify="left")
            heading.pack(anchor="w",fill="x",pady=(0,6))
            description=ttk.Label(content,text=detail,style="R3.CardMuted.TLabel",wraplength=185,justify="left")
            description.pack(anchor="w",fill="x",expand=True)
            card.bind("<Configure>",lambda e,h=heading,d=description: self.wrap_tile(e,h,d),add="+")
            ttk.Button(content,text="Abrir  →",command=lambda r=route:self.dispatch(r),style="R3.CardLink.TButton").pack(anchor="w",pady=(6,0))
            self.tile_cards.append(card)
        self._columns=0
        self.layout_tiles(3)
        self._r3_ready=True
        self.navigate("home")

    def layout_tiles(self, columns):
        if columns==self._columns: return
        self._columns=columns
        for i in range(3): self.tiles.columnconfigure(i,weight=int(i<columns),uniform="r3tile" if i<columns else "")
        for i,card in enumerate(self.tile_cards):
            row, column = divmod(i, columns)
            card.grid(row=row,column=column,sticky="nsew",
                      padx=(0 if column == 0 else 7,0 if column == columns-1 else 7),
                      pady=(0 if row == 0 else 14,0))

    def resize_shell(self,event):
        if event.widget is not self.root or event.width <= 1 or event.width == self._shell_width:
            return
        self._shell_width=event.width
        rail, _, _, _ = shell_layout(event.width,self.sidebar_compact)
        if rail != self._rail_width:
            self.refresh_rail()
        self.resize_home(self.home_canvas.winfo_width())

    def home_resize(self,event):
        self.resize_home(event.width)

    @staticmethod
    def wrap_tile(event, heading, description):
        width=max(1,event.width-2*event.widget.inset)
        heading.configure(wraplength=width)
        description.configure(wraplength=width)

    def resize_home(self,width):
        _, columns, inset, top = shell_layout(self._shell_width,self.sidebar_compact)
        self.home_canvas.itemconfigure(self.home_item,width=width)
        self.home_body.configure(padding=(inset,top,inset,40))
        self.home_top.configure(padding=(28 if self._shell_width>900 else 16,0))
        available=max(1,width-2*inset)
        margin=max(0,(available-HOME_EDITOR_WIDTH+1)//2)
        for widget in (self.home_composer,self.home_section):
            widget.grid_configure(padx=margin)
        self.hero_note.configure(wraplength=max(1,min(790,available)))
        self.layout_tiles(columns)

    def dispatch(self, route):
        if route=="tasks": return self.open_friendly("Checklist")
        if route=="appearance": return self.open_appearance()
        if route=="privacy": return self.open_privacy()
        if route=="permissions": return self.open_permissions()
        if route=="setup": return self.open_lifecycle()
        if route=="audio": return self.conversation.show_voice_settings()
        if route=="ai":
            self.navigate("chat")
            if not self.conversation.ai_open: self.conversation.toggle_ai_settings()
            return
        self.navigate(route)

    def open_lifecycle(self):
        from aeris.setup_lifecycle_ui import LifecycleWindow
        window=getattr(self,"lifecycle_window",None)
        if window is not None and window.window.winfo_exists():
            window.window.lift();return window
        self.lifecycle_window=LifecycleWindow(self)
        return self.lifecycle_window

    def ensure_library(self):
        if self.library is None:
            self.library=ToolLibrary(
                self.root,index=self.catalog_index,labels=NAMES,categories=CATEGORIES,
                theme=self.settings.appearance.theme,open_tool=self.open_library_tool,
                favorites=lambda:self.settings.appearance.favorites,toggle_favorite=self.toggle_favorite,
                recents=lambda:self.recent_tools,query=self.query,open_list=self.show_catalog_list,
            )
            ttk.Button(self.catalog,text="Ver em cartões",command=lambda:self.navigate("catalog")).pack(anchor="e",pady=(4,0))
        return self.library

    def open_library_tool(self,name):
        routes = {"Hub": lambda: self.navigate("chat"), "Spotlight": self.open_appearance,
                  "Privacy": self.open_privacy, "Permissions": self.open_permissions}
        route = routes.get(name)
        if route is None:
            self.open_friendly(name)
        else:
            route()
            self.record_recent_tool(name)

    def show_catalog_list(self):
        self.library.pack_forget()
        self.catalog.pack(fill="both",expand=True)
        self.search.focus_set()

    def focus_catalog(self,_=None):
        self.navigate("catalog")
        return "break"

    def open_search_result(self,result):
        if result.source=="Ferramentas":
            library=self.ensure_library()
            library.category.set(library.categories["Todas"])
            library.scope.set("Todas")
        return super().open_search_result(result)

    def navigate(self,view):
        if not self._r3_ready: return super().navigate(view)
        self.home.pack_forget()
        if self.library is not None: self.library.pack_forget()
        if view=="home":
            if self.conversation.voice.active: self.conversation.stop_voice()
            if self.conversation.vision.active: self.conversation.stop_vision()
            self.catalog.pack_forget(); self.conversation.window.pack_forget()
            self.home.pack(fill="both",expand=True)
            self.view="home"
        else:
            super().navigate(view)
            if view=="catalog":
                self.catalog.pack_forget()
                library=self.ensure_library()
                library.refresh()
                library.pack(fill="both",expand=True)
                library.search.focus_set()
        self.refresh_rail()

    def open_chat_draft(self):
        text=self.home_input.get("1.0","end-1c").strip()
        if text and not self.conversation.idle():
            messagebox.showinfo("Aeris","Conclua a atividade atual antes de transferir o rascunho.",parent=self.root);return
        existing=self.conversation.input.get("1.0","end-1c")
        if text and existing.strip():
            if not messagebox.askyesno("Aeris","Adicionar o texto ao rascunho existente?",parent=self.root): return
        self.navigate("chat")
        if text:
            self.conversation.input.insert("end",("\n" if existing.strip() else "")+text)
            self.home_input.delete("1.0","end")
        self.conversation.input.focus_set()
        # No automatic send; existing conversation review/permission flow is used.

    def refresh_rail(self):
        if not self._r3_ready: return
        name=self.settings.appearance.theme;t=TOKENS[name]
        self._rail_width, _, _, _ = shell_layout(self._shell_width,self.sidebar_compact)
        compact=self._rail_width != NAV_WIDTH
        self.sidebar.configure(width=self._rail_width,padding=5 if self._rail_width==NARROW_RAIL_WIDTH else 10 if compact else 13)
        for label in (self.r3_name,self.r3_caption,self.r3_footer):
            if compact: label.pack_forget()
        if not compact:
            if not self.r3_name.winfo_manager(): self.r3_name.pack(side="left",padx=4)
            if not self.r3_caption.winfo_manager(): self.r3_caption.pack(anchor="w",padx=8,pady=(0,9),before=next(iter(self.r3_nav.values()))[0])
            if not self.r3_footer.winfo_manager(): self.r3_footer.pack(side="bottom",pady=4,before=self.r3_toggle)
        for group,button in self.r3_groups:
            if compact:
                group.pack_forget()
            elif not group.winfo_manager():
                group.pack(anchor="w",padx=8,pady=(10,4),before=button)
        for route,(button,label,kind) in self.r3_nav.items():
            active=route==self.view
            ink=t["accent"] if active else t["text"]
            image=icon_image(self.root,kind,ink);self._icons[route]=image
            button.configure(image=image,compound="left",text="" if compact else "  "+label,
                style=("R3.RailActive" if active else "R3.Rail")+".TButton" if compact else ("R3.Active" if active else "R3.Nav")+".TButton")
            # Visible hint for keyboard focus and hover, including icon-only rail.
            button.bind("<FocusIn>",lambda e,l=label:self.rail_hint.set(l),add=False)
            button.bind("<FocusOut>",lambda e:self.rail_hint.set(""),add=False)
        for i,(widget,kind) in enumerate(self.tile_icons):
            image=icon_image(self.root,"spark" if kind=="chat" else kind,t["accent"]);self._icons["tile"+str(i)]=image
            widget.configure(image=image)
        self.hero_badge.configure(background=t["bg"])
        self.hero_badge.itemconfigure(self.hero_shape,fill=t["panel"],outline=t["line"],width=1)
        self._icons["hero"]=icon_image(self.root,"spark",t["accent"])
        self.hero_badge.itemconfigure(self.hero_picture,image=self._icons["hero"])
        for panel in (self.home_composer,*self.tile_cards):
            panel.use_theme(name)
        self.home_input.configure(highlightbackground=t["surface"])
        image=icon_image(self.root,"collapse",t["text"]);self._icons["collapse"]=image
        self.r3_toggle.configure(image=image,compound="left",text="" if compact else "  Recolher menu",style="R3.Rail.TButton" if compact else "R3.Nav.TButton")
        self.r3_toggle.state(["disabled" if self._shell_width <= 900 else "!disabled"])
    def toggle_sidebar(self):
        if self._shell_width <= 900:
            return
        self.sidebar_compact=not self.sidebar_compact
        self.refresh_rail()
    def clear_session(self):
        if not super().clear_session(): return False
        if self.alive(self.appearance_window):
            self.appearance_window.close_feedback()
        self.home_input.delete("1.0","end")
        if self.library is not None: self.library.refresh()
        return True
    def close(self):
        window=getattr(self,"lifecycle_window",None)
        if window is not None and window.busy:
            window.request_cancel();window.window.lift();return
        if self.home_input.get("1.0","end-1c").strip() and not messagebox.askyesno("Encerrar Aeris?","O rascunho da tela inicial ainda não foi enviado. Encerrar?",parent=self.root): return
        super().close()
    def apply_appearance(self):
        super().apply_appearance()
        if self._r3_ready:
            configure_redesign(self.root,self.settings.appearance.theme)
            if self.library is not None: self.library.apply_theme(self.settings.appearance.theme)
            self.refresh_rail()

def main(configure=False):
    root=tk.Tk()
    hub=RedesignHub(root)
    if configure:
        root.after(500,hub.open_lifecycle)
    else:
        root.after(500,hub.conversation.restore_ai)
    root.mainloop()
