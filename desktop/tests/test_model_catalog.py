from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from aeris.model_catalog import ACTIVITIES, GIB, MODEL_BY_TAG, MODEL_CATALOG, inspect_hardware, recommend_model


class ModelCatalogTests(unittest.TestCase):
    def test_catalog_has_unique_explicit_local_tags_and_license_sources(self):
        self.assertEqual(len(MODEL_CATALOG), len(MODEL_BY_TAG))
        self.assertIn('qwen2.5:1.5b', MODEL_BY_TAG)
        self.assertIn('qwen2.5vl:3b', MODEL_BY_TAG)
        for model in MODEL_CATALOG:
            with self.subTest(tag=model.tag):
                self.assertRegex(model.tag, r'^[a-z0-9_.-]+:(?!latest$)[a-z0-9_.-]+$')
                self.assertNotIn('cloud', model.tag)
                self.assertEqual(model.source_url, f'https://ollama.com/library/{model.tag}')
                self.assertTrue(model.license_url.startswith('https://'))
                self.assertTrue(model.license_name)
                self.assertLess(model.download_bytes, model.minimum_disk_gib * GIB)
                self.assertTrue(model.activities)
                self.assertLessEqual(set(model.activities), set(ACTIVITIES))

    def test_recommendations_cover_all_activities_and_require_capacity(self):
        for activity in ACTIVITIES:
            with self.subTest(activity=activity):
                model = recommend_model(activity, 11 * GIB, 7 * GIB)
                self.assertIn(activity, model.activities)
                self.assertIsNone(recommend_model(activity, None, 7 * GIB))
                self.assertIsNone(recommend_model(activity, 11 * GIB, None))
                self.assertIsNone(recommend_model(activity, GIB, 7 * GIB))
                self.assertIsNone(recommend_model(activity, 11 * GIB, GIB))
        self.assertIsNone(recommend_model('missing', 100 * GIB, 100 * GIB))

    def test_recommendation_uses_smaller_compatible_models_when_resources_are_limited(self):
        self.assertEqual(recommend_model('chat', 6 * GIB, 3 * GIB).tag, 'qwen2.5:1.5b')
        self.assertEqual(recommend_model('chat', 6 * GIB - 1, 3 * GIB).tag, 'qwen2.5:0.5b')
        self.assertEqual(recommend_model('coding', 6 * GIB, 3 * GIB - 1).tag, 'qwen2.5-coder:0.5b')
        self.assertEqual(recommend_model('vision', 7 * GIB, 6 * GIB).tag, 'qwen2.5vl:3b')
        self.assertEqual(recommend_model('vision', 7 * GIB, 6 * GIB - 1).tag, 'moondream:1.8b')
        self.assertEqual(recommend_model('meetings', 11 * GIB, 7 * GIB).tag, 'qwen2.5:7b')
        self.assertEqual(recommend_model('meetings', 11 * GIB, 7 * GIB - 1).tag, 'qwen2.5:1.5b')

    def test_probe_reads_the_filesystem_for_the_intended_model_store(self):
        with tempfile.TemporaryDirectory() as temp:
            intended_directory = Path(temp) / 'Aeris' / 'models'
            with patch('aeris.model_catalog.shutil.disk_usage', return_value=Mock(free=5 * GIB)) as disk, \
                    patch('aeris.model_catalog._physical_ram', return_value=7 * GIB):
                hardware = inspect_hardware(intended_directory)
                disk.assert_called_once_with(Path(temp))
                self.assertEqual(hardware.free_disk_bytes, 5 * GIB)
                self.assertEqual(hardware.ram_bytes, 7 * GIB)
            self.assertFalse(intended_directory.exists())

    def test_probe_reports_unavailable_measurements_without_guessing(self):
        with tempfile.TemporaryDirectory() as temp:
            with patch('aeris.model_catalog._physical_ram', side_effect=OSError), \
                    patch('aeris.model_catalog.shutil.disk_usage', side_effect=OSError):
                hardware = inspect_hardware(temp)
                self.assertIsNone(hardware.ram_bytes)
                self.assertIsNone(hardware.free_disk_bytes)
