"""M02 focused tests: no downloads, elevation, real audio or system modifications."""
import tempfile
import unittest
import threading
from pathlib import Path
from unittest.mock import patch,Mock
from aeris.setup_lifecycle import (SetupProgress,Inventory,prepare_speech,speech_script,
    remove_private_models,removal_plan,probe_speech)
from aeris.ai_setup import ManagedRuntime
from aeris.settings import Settings

class LifecycleTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.path=Path(self.tmp.name)/"settings.json"
        self.inventory=Inventory(self.path)
    def tearDown(self):self.tmp.cleanup()
    def test_stage_progress_never_fakes_or_regresses(self):
        p=SetupProgress()
        self.assertEqual(p.event("check","Verificando"),0)
        self.assertEqual(p.event("install","Sem percentual"),1)
        self.assertEqual(p.event("start","Iniciando"),2)
        self.assertEqual(p.event("download","Camada",200,400),3)
        self.assertIn("50% da camada",p.label())
        self.assertEqual(p.event("download","Outra camada",10,100),3)
        self.assertEqual(p.event("test","Testando"),4)
        p.finish();self.assertEqual(p.completed,5)
    def test_shared_inventory_and_corrupt_manifest_fail_closed(self):
        self.inventory.record("ollama","preexisting")
        self.assertEqual(self.inventory.read(),{"ollama":"preexisting"})
        with self.assertRaises(ValueError):self.inventory.record("ollama","exclusive")
        with self.assertRaises(ValueError):self.inventory.record("untrusted","exclusive")
        self.inventory.path.write_text('{"schema":1,"components":{"ollama":"exclusive"}}')
        with self.assertRaises(ValueError):removal_plan(self.inventory)
        with self.assertRaises(ValueError):remove_private_models(self.path,self.inventory,confirmed=True)
    def test_official_speech_names_and_reject_injection(self):
        for locale in ("pt-BR","en-US","es-ES"):
            script=speech_script(locale)
            for name in ("Basic","TextToSpeech","Speech"):
                self.assertIn(f"Language.{name}~~~{locale}~0.0.1.0",script)
            self.assertIn("Get-WindowsCapability",script)
            self.assertIn("Add-WindowsCapability",script)
        with self.assertRaises(ValueError):speech_script("pt-BR; arbitrary")
    def test_probe_exact_recognizer_and_voice(self):
        result=Mock(returncode=0,stdout='{"recognizers":["en-US"],"voices":["pt-BR","en-US"]}')
        with patch("aeris.setup_lifecycle.powershell",return_value="fixed"):
            rows=probe_speech(run=Mock(return_value=result))
        self.assertEqual(rows["pt-BR"],(False,True))
        self.assertEqual(rows["en-US"],(True,True))
        self.assertEqual(rows["es-ES"],(False,False))
    def test_already_ready_does_not_install(self):
        install=Mock()
        result=prepare_speech("pt-BR",threading.Event(),lambda _:None,self.inventory,
            probe=lambda:{"pt-BR":(True,True)},install=install)
        install.assert_not_called()
        self.assertIn("Já disponível",result)
        self.assertEqual(self.inventory.read()["speech:pt-BR"],"preexisting")
    def test_missing_then_verified(self):
        probe=Mock(side_effect=[{"pt-BR":(False,True)},{"pt-BR":(True,True)}])
        install=Mock(return_value=0);events=[]
        prepare_speech("pt-BR",threading.Event(),events.append,self.inventory,probe=probe,install=install)
        self.assertEqual([e[0] for e in events],["check","install","verify"])
        self.assertEqual(self.inventory.read()["speech:pt-BR"],"confirmed")
        install.assert_called_once()
    def test_install_success_code_without_recognizer_not_approved(self):
        with self.assertRaises(OSError):
            prepare_speech("pt-BR",threading.Event(),lambda _:None,self.inventory,
                probe=lambda:{"pt-BR":(False,True)},install=Mock(return_value=0))
        self.assertEqual(self.inventory.read()["speech:pt-BR"],"incomplete")
    def test_restart_and_denied_uac_and_retry(self):
        probe=lambda:{"es-ES":(False,False)}
        for code in (12,13,15,16):
            with self.assertRaises(OSError):
                prepare_speech("es-ES",threading.Event(),lambda _:None,self.inventory,probe=probe,install=Mock(return_value=code))
        self.assertEqual(self.inventory.read()["speech:es-ES"],"incomplete")
        prepare_speech("es-ES",threading.Event(),lambda _:None,self.inventory,
            probe=Mock(side_effect=[{"es-ES":(False,False)},{"es-ES":(True,True)}]),install=Mock(return_value=0))
        self.assertEqual(self.inventory.read()["speech:es-ES"],"confirmed")
    def test_cancel_before_start(self):
        c=threading.Event();c.set();p=Mock();i=Mock()
        with self.assertRaises(InterruptedError):prepare_speech("en-US",c,lambda _:None,self.inventory,probe=p,install=i)
        p.assert_not_called();i.assert_not_called()
    def test_cancel_during_os_servicing_records_actual_state(self):
        c=threading.Event()
        def install(*_):c.set();return 0
        msg=prepare_speech("en-US",c,lambda _:None,self.inventory,
            probe=Mock(side_effect=[{"en-US":(False,False)},{"en-US":(True,True)}]),install=install)
        self.assertIn("Cancelamento",msg)
        self.assertEqual(self.inventory.read()["speech:en-US"],"confirmed")
    def test_removal_only_owned_models_and_explicit_confirmation(self):
        runtime=ManagedRuntime(self.path);runtime.models.mkdir(parents=True)
        (runtime.models/"fixture").write_text("synthetic")
        runtime.choice.write_text("choice")
        personal=self.path.parent/"notes.txt";personal.write_text("keep")
        with self.assertRaises(ValueError):remove_private_models(self.path,self.inventory,confirmed=True)
        self.inventory.record("private-models","exclusive")
        with self.assertRaises(PermissionError):remove_private_models(self.path,self.inventory)
        remove_private_models(self.path,self.inventory,confirmed=True)
        self.assertFalse(runtime.models.exists());self.assertFalse(runtime.choice.exists())
        self.assertTrue(personal.exists());self.assertEqual(self.inventory.read()["private-models"],"removed")
    def test_redirected_model_root_rejected(self):
        runtime=ManagedRuntime(self.path);runtime.root.mkdir()
        target=self.path.parent/"unrelated";target.mkdir();(target/"keep").write_text("keep")
        try:runtime.models.symlink_to(target,target_is_directory=True)
        except OSError:self.skipTest("symlink privilege unavailable")
        self.inventory.record("private-models","exclusive")
        with self.assertRaises(ValueError):remove_private_models(self.path,self.inventory,confirmed=True)
        self.assertTrue((target/"keep").exists())

if __name__=="__main__":unittest.main()
