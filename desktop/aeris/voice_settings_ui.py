"""Session audio preferences and a read-only Windows speech diagnostic."""
import os
import queue
import subprocess
import threading
import tkinter as tk
from tkinter import ttk

from aeris.audio_endpoints import enumerate_endpoints
from aeris.setup_lifecycle import LOCALES, probe_speech


def _readiness_label(installed, devices, resource, direction):
    if installed is False:
        return f'{resource} ausente'
    if devices == ():
        return f'nenhum dispositivo de {direction} ativo'
    if devices is not None and not any(device.is_default for device in devices):
        return f'padrão geral de {direction} indisponível'
    if installed is None or devices is None:
        return 'diagnóstico incompleto'
    return f'{resource} presente e padrão geral de {direction} encontrado'


def describe_voice_readiness(availability, endpoints):
    recognizer, voice = availability if availability is not None else (None, None)
    inputs = endpoints.inputs if endpoints is not None else None
    outputs = endpoints.outputs if endpoints is not None else None
    return (f"Ditado · {_readiness_label(recognizer, inputs, 'reconhecedor', 'entrada')}\n"
            f"Leitura · {_readiness_label(voice, outputs, 'voz', 'saída')}")


def open_voice_settings(master, current_locale, current_volume, on_apply, *, on_test=None, on_stop=None):
    window=tk.Toplevel(master)
    window.title('Aeris · Voz e áudio')
    window.transient(master.winfo_toplevel())
    window.geometry('465x660' if on_test else '465x610')
    window.minsize(440, 650 if on_test else 600)
    frame=ttk.Frame(window,padding=16)
    frame.pack(fill='both',expand=True)

    ttk.Label(frame,text='Voz e áudio',style='Experience.Subtitle.TLabel',anchor='center').pack(fill='x')
    ttk.Label(frame,text='Idioma de ditado e leitura').pack(anchor='w',pady=(8,2))
    choice=ttk.Combobox(frame,state='readonly',values=tuple(LOCALES.values()))
    choice.current(tuple(LOCALES).index(current_locale))
    choice.pack(fill='x')
    volume=tk.IntVar(window,value=current_volume)
    output=ttk.Frame(frame)
    output.pack(fill='x',pady=(8,2))
    ttk.Label(output,text='Volume da leitura').pack(side='left')
    percent=tk.StringVar(window,value=f'{current_volume}%')
    ttk.Label(output,textvariable=percent,width=5,anchor='e').pack(side='right')
    ttk.Scale(output,from_=0,to=100,orient='horizontal',variable=volume,
              command=lambda value:percent.set(f'{int(float(value))}%')).pack(
                  side='left',fill='x',expand=True,padx=8)
    ttk.Label(frame,text='O Aeris usa os padrões do Windows. Após trocar ou reconectar um dispositivo, atualize o diagnóstico e inicie outra operação de voz.',
              wraplength=380,justify='left').pack(fill='x',pady=(4,8))

    statuses={locale:tk.StringVar(window,value=f'{label} · Aguardando diagnóstico')
              for locale,label in LOCALES.items()}
    for status in statuses.values():
        ttk.Label(frame,textvariable=status,wraplength=380).pack(anchor='w')
    ttk.Label(frame,text='Dispositivos ativos e padrões do Windows').pack(anchor='w',pady=(8,2))
    devices_frame=ttk.Frame(frame)
    devices_frame.pack(fill='x')
    devices=ttk.Treeview(devices_frame,columns=('direction','name','default','communications'),
                         show='headings',height=4,selectmode='browse')
    for key,label,width,stretch in (('direction','Tipo',56,False),('name','Dispositivo',190,True),
                                    ('default','Geral',55,False),('communications','Chamadas',78,False)):
        devices.heading(key,text=label,anchor='w')
        devices.column(key,width=width,minwidth=52,anchor='w',stretch=stretch)
    scroll=ttk.Scrollbar(devices_frame,orient='vertical',command=devices.yview)
    devices.configure(yscrollcommand=scroll.set)
    scroll.pack(side='right',fill='y')
    devices.pack(side='left',fill='x',expand=True)
    note=tk.StringVar(window,value='Atualize para consultar os recursos do idioma selecionado e os padrões do Windows para uso geral e chamadas.')
    ttk.Label(frame,textvariable=note,wraplength=380,justify='left').pack(fill='x',pady=(4,8))
    actions=ttk.Frame(frame)
    actions.pack(fill='x')
    footer=ttk.Frame(frame)
    footer.pack(fill='x',pady=(8,0))
    results=queue.Queue(maxsize=1)
    poll_id=None
    testing=False
    snapshot=None

    def show_readiness(_=None):
        if snapshot is not None and poll_id is None:
            availability,endpoints=snapshot
            locale=tuple(LOCALES)[choice.current()]
            note.set(describe_voice_readiness(availability[locale] if availability is not None else None,endpoints))

    choice.bind('<<ComboboxSelected>>', show_readiness)

    def poll():
        nonlocal poll_id,snapshot
        poll_id=None
        try:
            availability,endpoints=results.get_nowait()
        except queue.Empty:
            poll_id=window.after(75,poll)
            return
        snapshot=availability,endpoints
        diagnostic.configure(state='normal')
        devices.delete(*devices.get_children())
        if endpoints is None:
            devices.insert('','end',values=('', 'Consulta indisponível', '', ''))
        else:
            for direction,rows in (('Entrada',endpoints.inputs),('Saída',endpoints.outputs)):
                if not rows:
                    devices.insert('','end',values=(direction,'Nenhum dispositivo ativo','',''))
                for entry in rows:
                    devices.insert('','end',values=(direction,entry.name,
                                                   'Sim' if entry.is_default else '',
                                                   'Sim' if entry.is_communications_default else ''))
        if availability is None:
            for locale,label in LOCALES.items():
                statuses[locale].set(f'{label} · Indisponível para consulta')
        else:
            for locale,label in LOCALES.items():
                recognizer,voice=availability[locale]
                statuses[locale].set(f"{label} · Reconhecedor {'instalado' if recognizer else 'ausente'} · Voz {'instalada' if voice else 'ausente'}")
        show_readiness()

    def diagnose():
        diagnostic.configure(state='disabled')
        note.set('Consultando idiomas e dispositivos. O Aeris não abre o microfone nem reproduz áudio neste diagnóstico.')

        def run():
            try:
                endpoints=enumerate_endpoints()
            except OSError:
                endpoints=None
            try:
                availability=probe_speech()
            except (OSError,ValueError,subprocess.SubprocessError):
                availability=None
            results.put_nowait((availability,endpoints))

        threading.Thread(target=run,daemon=True).start()
        poll()

    def sound_settings():
        try:
            os.startfile('ms-settings:sound')
        except OSError:
            note.set('Abra Configurações do Windows, Sistema, Som para trocar os dispositivos padrão.')

    def destroy(event):
        if event.widget is not window:
            return
        if poll_id is not None:
            window.after_cancel(poll_id)
        if testing and on_stop is not None:
            on_stop(closing=True)

    def test_status(message, running):
        nonlocal testing
        testing=running
        if window.winfo_exists():
            preview_notice.set(message)
            test_button.configure(text='Parar teste' if testing else 'Testar saída de áudio')
            apply_button.configure(state='disabled' if testing else 'normal')

    def test_output():
        if testing:
            if on_stop is not None:
                on_stop()
            return
        on_test(tuple(LOCALES)[choice.current()],volume.get(),test_status)

    def apply():
        on_apply(tuple(LOCALES)[choice.current()],volume.get())
        window.destroy()

    diagnostic=ttk.Button(actions,text='Atualizar diagnóstico',command=diagnose)
    diagnostic.pack(side='left')
    if os.name=='nt':
        ttk.Button(actions,text='Som do Windows',command=sound_settings).pack(side='left',padx=5)
    apply_button=ttk.Button(footer,text='Aplicar',command=apply)
    apply_button.pack(side='right')
    ttk.Button(footer,text='Cancelar',command=window.destroy).pack(side='right',padx=5)
    if on_test is not None:
        preview_notice=tk.StringVar(window,value='')
        test_button=ttk.Button(footer,text='Testar saída de áudio',command=test_output)
        test_button.pack(side='left')
        ttk.Label(frame,textvariable=preview_notice,wraplength=390,justify='left').pack(fill='x')
    window.bind('<Escape>',lambda _:window.destroy())
    window.bind('<Destroy>',destroy,add='+')
    window.grab_set()
    choice.focus_set()
    return window
