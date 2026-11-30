import tempfile
import time
import threading
import tkinter as tk
import unittest
from pathlib import Path
from unittest.mock import patch
from aeris.redesign3 import RedesignHub
from aeris.settings import Settings
from aeris.theme import PALETTES

class M02UITests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.old={k:dict(v) for k,v in PALETTES.items()}
        self.root=tk.Tk()
        self.h=RedesignHub(self.root,Settings(Path(self.tmp.name)/"settings.json"))
        self.root.geometry("980x680+8+8");self.root.update()
    def tearDown(self):
        self.root.destroy()
        for k,v in self.old.items():PALETTES[k].clear();PALETTES[k].update(v)
        self.tmp.cleanup()
    def spin(self,predicate):
        end=time.monotonic()+5
        while not predicate() and time.monotonic()<end:
            self.root.update();time.sleep(.02)
        self.root.update()
        self.assertTrue(predicate())
    def test_lifecycle_route_and_optional_install(self):
        w=self.h.open_lifecycle();self.root.update()
        self.assertFalse(w.busy)
        self.assertEqual(str(w.bar.cget("mode")),"determinate")
        self.assertEqual(w.locale.get(),"pt-BR")
        self.assertIs(self.h.open_lifecycle(),w)
        with patch("aeris.setup_lifecycle_ui.probe_speech",return_value={k:(True,True) for k in ("pt-BR","en-US","es-ES")}):
            w.diagnostic();self.spin(lambda:not w.busy)
        self.assertIn("pt-BR",w.status.get())
        self.assertEqual(float(w.bar.cget("value")),1)
        w.close()
    def test_one_ai_progress_bar_and_cancel(self):
        self.h.navigate("chat")
        ui=self.h.conversation
        release=threading.Event()
        def fake(model,cancel,progress,*,download):
            progress(("install","Sem percentual",None,None))
            while not release.is_set() and not cancel.is_set():cancel.wait(.02)
            if cancel.is_set():raise InterruptedError("Cancelado.")
            return model
        with patch.object(ui.ai_runtime,"prepare",side_effect=fake):
            ui.begin_ai_setup("qwen2.5:1.5b",download=True)
            try:
                self.spin(lambda:float(ui.setup_bar.cget("value"))==1)
                self.assertEqual(str(ui.setup_bar.cget("mode")),"determinate")
                self.assertTrue(ui.setup_bar.winfo_manager())
                self.assertFalse(ui.activity_progress.winfo_manager())
                ui.stop();self.spin(lambda:not ui.busy)
                self.assertEqual("Configuração cancelada.",ui.ready_state.get())
            finally:release.set()

if __name__=="__main__":unittest.main()
