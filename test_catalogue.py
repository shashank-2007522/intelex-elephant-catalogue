
import tempfile
import unittest
from pathlib import Path

import catalogue


class CatalogueTests(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        catalogue.DATABASE = str(
            Path(self.temp_dir.name) / "test_catalogue.db"
        )
        catalogue.create_catalogue()

        self.record = {
            "elephant_id": "ELE-SIM-001",
            "front_image": "Not available",
            "left_image": "Not available",
            "right_image": "Not available",
            "left_ear_tear_hole": "NV",
            "right_ear_tear_hole": "NV",
            "ear_folds": "U",
            "scars": "NV",
            "tail_condition": "U",
            "tusk_status": "U",
            "sighting_dates": ["2026-12-20"],
            "record_type": "SIMULATED DATA"
        }

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_save_and_retrieve(self):
        catalogue.add_elephant(self.record)
        result = catalogue.get_elephant("ELE-SIM-001")

        self.assertIsNotNone(result)
        self.assertEqual(result["elephant_id"], "ELE-SIM-001")
        self.assertEqual(result["record_type"], "SIMULATED DATA")

    def test_duplicate_id_rejected(self):
        catalogue.add_elephant(self.record)

        with self.assertRaises(Exception):
            catalogue.add_elephant(self.record)


if __name__ == "__main__":
    unittest.main()
