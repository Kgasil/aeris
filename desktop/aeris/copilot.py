"""Local, restricted Portuguese command router. No AI, shell, audio or network."""
from dataclasses import dataclass
from datetime import date, datetime, timedelta
import re
import unicodedata
from time import time
from aeris.checklist import ChecklistStore, PRIORITIES, Task, clean
from aeris.ideas import field
from aeris.permissions import COPILOT_RUN
from aeris.reminder import MAX_MINUTES

EXAMPLES = (
    'Lembre-me de revisar o relatório em 30 minutos',
    'Marque uma reunião amanhã às 14:00',
    'Adicione estudar Python à lista Estudos',
    'Inicie uma concentração de 25 minutos',
    'Anote minha ideia de automatizar relatórios',
    'Aeris, me lembre de revisar o relatório em 30 minutos',
    'Aeris, marque uma reunião amanhã às 14h',
    'Aeris, comece uma concentração de 25 minutos',
)
CHECKLIST_EXAMPLE = 'Adicione revisar o relatório à lista Trabalho para amanhã com prioridade alta'
_CHECKLIST_START = re.compile(r'adicione ', re.I)
_CHECKLIST_LIST = re.compile(r' (?:à|a) lista ', re.I)
_CHECKLIST_LIST_SHAPE = re.compile(r' (?:à|a) lista(?:\s|$)', re.I)
_CHECKLIST_DETAILS = re.compile(
    r'(?: para (?P<due>hoje|amanh[ãa]|[0-9/]{1,16}))?(?: com prioridade (?P<priority>.+))?', re.I)
_CHECKLIST_DETAIL_START = re.compile(r' (?=para |com prioridade )', re.I)

@dataclass(frozen=True)
class Proposal:
    tool: str
    args: tuple
    preview: str


def _command_text(text):
    if not isinstance(text,str) or len(text)>500 or any(unicodedata.category(c).startswith('C') for c in text):
        raise ValueError('Comando inválido (até 500 caracteres, sem controles).')
    text=text.strip().rstrip('.').strip()
    return re.sub(r'^aeris,?\s+', '', text, count=1, flags=re.I)


def is_checklist_command(text):
    if not isinstance(text, str):
        return False
    text = re.sub(r'^aeris,?\s+', '', text.strip(), count=1, flags=re.I)
    return _CHECKLIST_START.match(text) is not None and _CHECKLIST_LIST_SHAPE.search(text) is not None


def _checklist_candidates(text):
    body = text[_CHECKLIST_START.match(text).end():]
    for split in reversed(tuple(_CHECKLIST_LIST.finditer(body))):
        title, raw_name = body[:split.start()].strip(), body[split.end():].strip()
        quoted = re.fullmatch(r'"(.+)"(.*)', raw_name)
        if quoted:
            details = _CHECKLIST_DETAILS.fullmatch(quoted[2])
            if details:
                yield title, quoted[1], details['due'], details['priority']
        else:
            for boundary in _CHECKLIST_DETAIL_START.finditer(raw_name):
                details = _CHECKLIST_DETAILS.fullmatch(raw_name[boundary.start():])
                if details:
                    yield title, raw_name[:boundary.start()].rstrip(), details['due'], details['priority']
        yield title, raw_name, None, None


def _checklist_due(value, now):
    if value is None:
        return ''
    if value.casefold() in ('hoje', 'amanhã', 'amanha'):
        today = datetime.fromtimestamp(now).date()
        return (today + timedelta(days=value.casefold() != 'hoje')).isoformat()
    try:
        if not re.fullmatch(r'[0-9]{2}/[0-9]{2}/[0-9]{4}', value):
            raise ValueError
        day, month, year = (int(part) for part in value.split('/'))
        return date(year, month, day).isoformat()
    except ValueError:
        raise ValueError('Prazo inválido. Use hoje, amanhã ou uma data DD/MM/AAAA.') from None


def _checklist_proposal(text, now, list_names):
    candidates = tuple(dict.fromkeys(_checklist_candidates(text)))
    if not candidates:
        raise ValueError('Indique o título da tarefa e o nome da lista.')
    available = tuple(candidate for candidate in candidates if candidate[1] in list_names)
    if len(available) > 1:
        raise ValueError('Há mais de uma lista possível. Coloque o nome exato da lista entre aspas e revise o prazo e a prioridade.')
    title, name, due_value, priority_value = (available or candidates)[0]
    title, name = clean(title, 200), clean(name, 80)
    if due_value is None and priority_value is None:
        return Proposal('Checklist', (name, title), f'Criar tarefa: {title}\nLista existente: {name}\nPrioridade: Normal')
    priority = 'Normal'
    if priority_value is not None:
        priority = priority_value.strip().casefold().capitalize()
        if priority not in PRIORITIES:
            raise ValueError('Use prioridade baixa, normal ou alta.')
    due = _checklist_due(due_value, now)
    display_due = '/'.join(reversed(due.split('-'))) if due else 'sem prazo'
    return Proposal('Checklist', (name, title, priority, due),
                    f'Criar tarefa: {title}\nLista existente: {name}\nPrioridade: {priority}\nPrazo: {display_due}')


def parse_command(text, now=None, *, list_names=()):
    text = _command_text(text)
    now=time() if now is None else now
    match=re.fullmatch(r'(?:lembre-me de|me lembre de|crie um lembrete para) (.+) em ([0-9]{1,5}) minutos?',text,re.I)
    if match:
        title=clean(match[1],200); minutes=int(match[2])
        if not 1<=minutes<=MAX_MINUTES: raise ValueError('Lembrete: de 1 a 10080 minutos.')
        due=now+minutes*60
        return reminder_proposal(title,due)
    match=re.fullmatch(r'marque (.+) (hoje|amanhã|amanha) (?:às|as) ([0-9]{1,2})(?::([0-9]{2})|h(?:([0-9]{2}))?)',text,re.I)
    if match:
        title=clean(match[1],200); day=datetime.fromtimestamp(now).date()+timedelta(days=match[2].casefold()!='hoje')
        try: local=datetime(day.year,day.month,day.day,int(match[3]),int(match[4] or match[5] or 0))
        except ValueError: raise ValueError('Horário inválido. Use HH:MM.') from None
        stamps={local.replace(fold=f).timestamp() for f in (0,1)}
        if len(stamps)!=1 or datetime.fromtimestamp(next(iter(stamps)))!=local:
            raise ValueError('Horário local inexistente ou ambíguo.')
        due=stamps.pop()
        if not now<due<=now+MAX_MINUTES*60: raise ValueError('O horário precisa estar no futuro.')
        return reminder_proposal(title,due)
    if _CHECKLIST_START.match(text) and _CHECKLIST_LIST.search(text):
        return _checklist_proposal(text, now, list_names)
    match=re.fullmatch(r'(?:inicie|comece) (?:uma? )?(concentração|concentracao|intervalo) de ([0-9]{1,3}) minutos?',text,re.I)
    if match:
        mode='Intervalo' if match[1].casefold()=='intervalo' else 'Concentração'; minutes=int(match[2])
        if not 1<=minutes<=120: raise ValueError('Focus: de 1 a 120 minutos.')
        return Proposal('Focus',(mode,minutes),f'Iniciar {mode.lower()} de {minutes} minutos. Abrirá o Focus, sem substituir sessão ativa ou pausada.')
    match=re.fullmatch(r'anote (?:minha )?ideia de (.+)',text,re.I)
    if match:
        title=field(match[1],160)
        return Proposal('Ideas',(title,),f'Registrar ideia: {title}\nCategoria: Geral\nEstado: Nova')
    raise ValueError('Comando não reconhecido. Use um dos modelos disponíveis; nenhuma ação realizada.')


def reminder_proposal(title,due):
    return Proposal('Reminder',(title,due),f'Criar lembrete: {title}\nHorário local: {datetime.fromtimestamp(due):%d/%m/%Y %H:%M:%S}\nAlerta visual genérico: sim')


@dataclass(frozen=True)
class CreatedTask:
    revision: int
    store: ChecklistStore
    name: str
    task: Task


class CopilotSession:
    """Single-use proposal; editing, cancellation or revocation invalidates it."""
    def __init__(self, hub):
        self.hub=hub
        self.pending=None
        self.pending_revision=None
        self._created_task=None

    def cancel(self):
        self.pending=None
        self.pending_revision=None

    def clear(self):
        self.cancel()
        self._created_task=None

    def prepare(self,text):
        self.cancel()
        self.hub.permissions.require(COPILOT_RUN)
        if not self.hub.enabled('Copilot'): raise ValueError('Copilot desativado.')
        store = self.hub.checklist_store
        proposal=parse_command(text, list_names=() if store is None else store.names())
        self.check_target(proposal)
        self.pending=proposal
        self.pending_revision=self.hub.permissions.revision
        return proposal

    def check_target(self,p):
        h=self.hub
        if not h.enabled(p.tool): raise ValueError(f'Ative {p.tool} no catálogo antes de continuar.')
        if p.tool=='Checklist' and (h.checklist_store is None or p.args[0] not in h.checklist_store.names()):
            raise ValueError('Crie a lista indicada no Checklist antes de continuar (nome exato).')
        if p.tool=='Focus' and h.focus_timer and h.focus_timer.state in ('running','paused'):
            raise ValueError('Há uma sessão Focus ativa ou pausada. Não será substituída.')

    def confirm(self):
        p, revision = self.pending, self.pending_revision
        self.cancel()
        if p is None: raise ValueError('Prepare uma nova prévia antes de confirmar.')
        h=self.hub
        h.permissions.require(COPILOT_RUN)
        if h.permissions.revision != revision:
            raise ValueError('As permissões mudaram. Prepare uma nova prévia.')
        if not h.enabled('Copilot'): raise ValueError('Copilot desativado.')
        self.check_target(p)
        created = None
        result = f'Operação concluída em {p.tool}. Dados temporários nesta sessão.'
        # Explicit dispatch only. No generic method lookup or arbitrary execution.
        if p.tool=='Reminder':
            from aeris.reminder import ReminderStore
            store=h.reminder_store if h.reminder_store is not None else ReminderStore()
            store.add_at(*p.args,alert=True); h.reminder_store=store
            h.schedule_reminders()
            if h.alive(h.reminder_window): h.reminder_window.render()
        elif p.tool=='Checklist':
            store = h.checklist_store
            task = store.add(*p.args)
            name = p.args[0]
            created = CreatedTask(revision, store, name, task)
            result = f'Tarefa “{task.title}” criada na lista “{name}”.'
            if h.alive(h.checklist_window): h.checklist_window.render()
        elif p.tool=='Ideas':
            from aeris.ideas import IdeasStore
            store=h.ideas_store if h.ideas_store is not None else IdeasStore()
            store.add(p.args[0],'Geral'); h.ideas_store=store
            if h.alive(h.ideas_window): h.ideas_window.render()
        elif p.tool=='Focus':
            h.open_tool('Focus'); ui=h.focus_window
            ui.mode.set(p.args[0]); ui.minutes.set(str(p.args[1])); ui.start()
            if h.focus_timer.state!='running': raise ValueError('Não foi possível iniciar Focus.')
        else: raise ValueError('Operação não autorizada.')
        self._created_task = created
        if h.alive(h.privacy_window): h.privacy_window.refresh()
        return result

    @property
    def can_undo(self):
        h = self.hub
        created = self._created_task
        return (
            created is not None and h.permissions.allowed(COPILOT_RUN)
            and h.permissions.revision == created.revision and h.enabled('Copilot') and h.enabled('Checklist')
            and h.checklist_store is created.store and created.name in created.store.names()
            and any(task is created.task for task in created.store.tasks(created.name))
        )

    def undo_last_task(self):
        created, eligible = self._created_task, self.can_undo
        self.clear()
        self.hub.permissions.require(COPILOT_RUN)
        if not eligible:
            raise ValueError('A última tarefa não pode ser desfeita porque a ação, a tarefa ou as permissões mudaram.')
        created.store.delete(created.name, created.task.id)
        if self.hub.alive(self.hub.checklist_window): self.hub.checklist_window.render()
        if self.hub.alive(self.hub.privacy_window): self.hub.privacy_window.refresh()
        return f'Criação da tarefa “{created.task.title}” desfeita.'
