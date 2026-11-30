import unittest
from unittest.mock import patch
from aeris.voice_feedback import feedback_process, parse_event


class FeedbackTests(unittest.TestCase):
    def test_real_level_and_states(self):
        self.assertEqual(parse_event('{"kind":"level","value":47}'),('level',47))
        self.assertEqual(parse_event('{"kind":"state","value":"Speech"}'),('state','Speech'))
        self.assertEqual(parse_event('{"kind":"partial","value":"Olá"}'),('partial','Olá'))
        self.assertEqual(parse_event('{"kind":"error","value":"recognizer"}'),('error','recognizer'))
        self.assertEqual(parse_event('{"kind":"error","value":"dictation"}'),('error','dictation'))

    def test_invalid_events(self):
        for event in ('{"kind":"level","value":101}','{"kind":"level","value":true}',
                      '{"kind":"state","value":"invented"}','{"kind":"partial","value":""}',
                      '{"kind":"error","value":"remote"}','{"kind":"final","value":"x","extra":1}'):
            with self.subTest(event=event),self.assertRaises(ValueError): parse_event(event)

    def test_only_selected_official_recognizer(self):
        with patch('aeris.voice_feedback.powershell',return_value='powershell'), \
             patch('aeris.voice_feedback.subprocess.Popen') as start:
            for locale in ('pt-BR','en-US','es-ES'):
                with self.subTest(locale=locale):
                    self.assertIs(feedback_process(locale),start.return_value)
                    args=start.call_args.args[0]
                    self.assertEqual(args[:-1],['powershell','-NoLogo','-NoProfile','-NonInteractive','-Command'])
                    self.assertIn(f"$_.Culture.Name -eq '{locale}'",args[-1])
                    self.assertNotIn('__AERIS_SPEECH_LOCALE__',args[-1])

    def test_invalid_locale_cannot_start_capture(self):
        with patch('aeris.voice_feedback.powershell') as executable:
            for locale in ('en-GB',"pt-BR'; exit 1; #",None,[]):
                with self.subTest(locale=locale),self.assertRaises(ValueError):
                    feedback_process(locale)
            executable.assert_not_called()
