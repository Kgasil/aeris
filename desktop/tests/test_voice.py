import json
import os
import subprocess
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from dataclasses import asdict
from unittest.mock import Mock
from aeris.voice import companion_payload, parse_voices, serialize, speak_response, speech_payload, start_process
from aeris.permissions import Permissions, PLAY_VOICE
from aeris.settings import Settings, Appearance, FLAGS

class VoiceTests(unittest.TestCase):
    def test_payload_plain_text(self):
        text = "Olá! $env:PATH; ' <speak> & \""
        p=speech_payload(text, 'Voz', -5, 100)
        self.assertEqual(json.loads(serialize(p))['text'],text)
        self.assertTrue(serialize(p).isascii())
    def test_invalid(self):
        for args in [('',),('x'*4001,),('a\0b',),('a','',6,80),('a','',True,80),('a','',0,101),('a','x'*257)]:
            with self.subTest(args=args), self.assertRaises(ValueError): speech_payload(*args)
    def test_companion_payload_selects_exact_locale_and_volume(self):
        for locale,volume in (('pt-BR',0),('en-US',37),('es-ES',100)):
            with self.subTest(locale=locale):
                payload=companion_payload('Olá',locale,volume)
                self.assertEqual(payload,dict(action='speak',text='Olá',voice='',rate=0,volume=volume,locale=locale))
        for locale,volume in (('pt-PT',80),('en-US',True),('es-ES',101),(None,0)):
            with self.subTest(locale=locale,volume=volume),self.assertRaises(ValueError):
                companion_payload('Olá',locale,volume)
    def test_companion_playback_distinguishes_missing_voice_and_timeout(self):
        payload=companion_payload('Olá','pt-BR',80)
        for code,message in ((9,'idioma escolhido'),(1,'dispositivo padrão')):
            with self.subTest(code=code):
                process=Mock(returncode=code)
                with self.assertRaisesRegex(OSError,message): speak_response(process,payload)
                process.communicate.assert_called_once_with(serialize(payload),timeout=90)
        process=Mock()
        process.communicate.side_effect=[subprocess.TimeoutExpired('speech',90),('',None)]
        with self.assertRaisesRegex(OSError,'Tempo de reprodução'): speak_response(process,payload)
        process.kill.assert_called_once_with()
        self.assertEqual(process.communicate.call_count,2)
    def test_voices(self):
        self.assertEqual(parse_voices('["A","B","A"]'),('A','B'))
        for value in ['{}','[1]','[""]']:
            with self.assertRaises(ValueError): parse_voices(value)
    def test_permission(self):
        p=Permissions(); self.assertFalse(p.allowed(PLAY_VOICE)); p.set(PLAY_VOICE,True); p.require(PLAY_VOICE); p.revoke_all(); self.assertFalse(p.allowed(PLAY_VOICE))
    def test_migration(self):
        with TemporaryDirectory() as d:
            p=Path(d)/'settings.json'; data={k:k=='translate_enabled' for k in FLAGS if k!='voice_enabled'}; data.update(schema=11,appearance=asdict(Appearance(favorites=('Translate',))))
            p.write_text(json.dumps(data)); s=Settings(p); self.assertTrue(s.translate_enabled); self.assertFalse(s.voice_enabled); self.assertFalse(s.warning)
            s.set_module('Voice',True); self.assertTrue(Settings(p).voice_enabled); self.assertTrue(Settings(p).translate_enabled)
    @unittest.skipUnless(os.name=='nt','Requer Windows e System.Speech')
    def test_native_voice_enumeration(self):
        p=start_process()
        try: out,_=p.communicate(serialize({'action':'list'}),timeout=20)
        finally:
            if p.poll() is None: p.kill(); p.communicate()
        self.assertEqual(p.returncode,0); self.assertIsInstance(parse_voices(out),tuple)
