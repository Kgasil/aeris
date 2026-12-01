import os
import tkinter as tk
from tkinter import ttk
import unittest
from unittest.mock import patch

from aeris.audio_endpoints import AudioEndpoint, AudioEndpoints, _display_entries, enumerate_endpoints
from aeris.voice_settings_ui import describe_voice_readiness, open_voice_settings


class AudioEndpointsTests(unittest.TestCase):
    def test_matching_defaults_by_identity_instead_of_duplicate_labels(self):
        rows=(('device-first','Mesmo nome'),('device-second','Mesmo nome'),('other','Outro'))
        self.assertEqual(_display_entries(rows,'device-second','device-first'),(
            AudioEndpoint('Mesmo nome',True),AudioEndpoint('Mesmo nome',False,True),AudioEndpoint('Outro',False),
        ))
        self.assertEqual(_display_entries(rows,'other','other')[0],AudioEndpoint('Outro',True,True))

    def test_missing_default_does_not_mark_a_different_device(self):
        self.assertEqual(_display_entries((('id','\n\0'),),'gone','gone'),(AudioEndpoint('Dispositivo sem nome',False),))
        self.assertEqual(_display_entries((),None),())

    def test_hardware_label_is_bounded_and_plain_text(self):
        result=_display_entries((('id','USB\rÁudio\n'+'x'*250),),None)[0]
        self.assertEqual(len(result.name),198)
        self.assertTrue(result.name.startswith('USB Áudio '))
        self.assertTrue(result.name.endswith('…'))

    def test_non_windows_has_an_explicit_error(self):
        with patch('aeris.audio_endpoints.os.name','posix'),self.assertRaisesRegex(OSError,'Windows'):
            enumerate_endpoints()

    @unittest.skipUnless(os.name=='nt','Requer Windows Core Audio')
    def test_native_enumeration_never_requires_audio_capture(self):
        snapshot=enumerate_endpoints()
        self.assertIsInstance(snapshot,AudioEndpoints)
        for group in (snapshot.inputs,snapshot.outputs):
            self.assertTrue(all(entry.name for entry in group))
            self.assertLessEqual(sum(entry.is_default for entry in group),1)
            self.assertLessEqual(sum(entry.is_communications_default for entry in group),1)

    def test_readiness_distinguishes_installed_speech_and_default_devices(self):
        devices=AudioEndpoints((AudioEndpoint('Entrada fictícia',False,True),),
                               (AudioEndpoint('Saída fictícia',True),))
        self.assertEqual(describe_voice_readiness((True,True),devices),
                         'Ditado · padrão geral de entrada indisponível\n'
                         'Leitura · voz presente e padrão geral de saída encontrado')
        self.assertEqual(describe_voice_readiness(None,AudioEndpoints((),())),
                         'Ditado · nenhum dispositivo de entrada ativo\n'
                         'Leitura · nenhum dispositivo de saída ativo')
        self.assertEqual(describe_voice_readiness((False,True),None),
                         'Ditado · reconhecedor ausente\nLeitura · diagnóstico incompleto')

    def test_refresh_reflects_changed_devices_and_selected_locale_without_applying_preferences(self):
        root=tk.Tk()
        self.addCleanup(root.destroy)
        applied=[]
        initial=AudioEndpoints(inputs=(AudioEndpoint('Microfone fictício',True),),
                               outputs=(AudioEndpoint('Saída fictícia',False,True),))
        refreshed=AudioEndpoints(inputs=(),
                                 outputs=(AudioEndpoint('Saída reconectada',True,True),))

        class InlineThread:
            def __init__(self,*,target,daemon):
                self.target=target

            def start(self):
                self.target()

        def descendants(widget):
            for child in widget.winfo_children():
                yield child
                yield from descendants(child)

        with patch('aeris.voice_settings_ui.enumerate_endpoints',side_effect=(initial,refreshed)) as query, \
             patch('aeris.voice_settings_ui.probe_speech',return_value={'pt-BR':(True,False),'en-US':(True,True),'es-ES':(False,False)}), \
             patch('aeris.voice_settings_ui.threading.Thread',InlineThread):
            window=open_voice_settings(root,'pt-BR',80,lambda *args:applied.append(args))
            root.update()
            controls=tuple(descendants(window))
            table=next(widget for widget in controls if isinstance(widget,ttk.Treeview))
            choice=next(widget for widget in controls if isinstance(widget,ttk.Combobox))
            note=next(widget.cget('textvariable') for widget in controls if isinstance(widget,ttk.Label)
                      and widget.cget('textvariable') and str(window.getvar(widget.cget('textvariable'))).startswith('Atualize para consultar'))
            refresh=next(widget for widget in controls if isinstance(widget,ttk.Button) and widget.cget('text')=='Atualizar diagnóstico')
            self.assertEqual(table.get_children(),())
            refresh.invoke()
            query.assert_called_once_with()
            rows=[table.item(item,'values') for item in table.get_children()]
            self.assertEqual(rows,[('Entrada','Microfone fictício','Sim',''),
                                   ('Saída','Saída fictícia','','Sim')])
            self.assertIn('Leitura · voz ausente',window.getvar(note))

            choice.current(1)
            choice.event_generate('<<ComboboxSelected>>')
            self.assertIn('Leitura · padrão geral de saída indisponível',window.getvar(note))
            query.assert_called_once_with()

            refresh.invoke()
            self.assertEqual(query.call_count,2)
            rows=[table.item(item,'values') for item in table.get_children()]
            self.assertEqual(rows,[('Entrada','Nenhum dispositivo ativo','',''),
                                   ('Saída','Saída reconectada','Sim','Sim')])
            self.assertIn('Ditado · nenhum dispositivo de entrada ativo',window.getvar(note))
            self.assertIn('Leitura · voz presente e padrão geral de saída encontrado',window.getvar(note))
            self.assertEqual(applied,[])

    def test_output_test_uses_draft_preferences_and_stops_when_window_closes(self):
        root=tk.Tk()
        self.addCleanup(root.destroy)
        root.withdraw()
        calls=[]
        applied=[]

        def test_output(locale,volume,feedback):
            calls.append((locale,volume))
            feedback('Teste simulado.',True)

        window=open_voice_settings(root,'en-US',41,lambda *args:applied.append(args),
                                   on_test=test_output,on_stop=lambda **options:calls.append(options))
        footer=next(child for frame in window.winfo_children() for child in frame.winfo_children()
                    if any(isinstance(widget,ttk.Button) and widget.cget('text')=='Testar saída de áudio'
                           for widget in child.winfo_children()))
        test_button=next(widget for widget in footer.winfo_children()
                         if isinstance(widget,ttk.Button) and widget.cget('text')=='Testar saída de áudio')
        apply_button=next(widget for widget in footer.winfo_children()
                          if isinstance(widget,ttk.Button) and widget.cget('text')=='Aplicar')
        test_button.invoke()
        self.assertEqual(calls,[('en-US',41)])
        self.assertEqual(test_button.cget('text'),'Parar teste')
        self.assertEqual(str(apply_button.cget('state')),'disabled')
        window.destroy()
        self.assertEqual(calls[-1],{'closing':True})
        self.assertEqual(applied,[])


if __name__=='__main__':
    unittest.main()
