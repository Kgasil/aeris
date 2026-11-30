import threading
import unittest
from unittest.mock import Mock

from aeris.model_performance import measure_model
from aeris.ready import TEST_PROMPT


class ModelMeasurementTests(unittest.TestCase):
    def test_reports_observed_first_text_and_server_throughput(self):
        ticks = iter((10, 11, 13, 20, 20.25, 21))
        calls = []
        cancel = threading.Event()

        def inference(model, history, text, **options):
            calls.append((model, history, text, options['keep_warm'], options['cancel']))
            options['on_chunk']('Olá')
            if len(calls) == 1:
                options['on_metrics']({
                    'load_duration': 900_000_000,
                    'eval_count': 20,
                    'eval_duration': 2_000_000_000,
                })
            return 'Olá'

        first, second = measure_model('qwen2.5:1.5b', cancel, chat_fn=inference,
                                      clock=lambda: next(ticks))
        self.assertEqual(calls, [('qwen2.5:1.5b', (), TEST_PROMPT, True, cancel)] * 2)
        self.assertEqual((first.first_text_seconds, first.elapsed_seconds), (1, 3))
        self.assertEqual((first.load_seconds, first.tokens_per_second), (0.9, 10.0))
        self.assertEqual((second.first_text_seconds, second.elapsed_seconds), (0.25, 1))
        self.assertIsNone(second.tokens_per_second)
        self.assertIsNone(second.load_seconds)

    def test_aborted_request_does_not_start_second_round(self):
        chat = Mock(side_effect=InterruptedError())
        with self.assertRaises(InterruptedError):
            measure_model('qwen2.5:1.5b', threading.Event(), chat_fn=chat)
        chat.assert_called_once()
