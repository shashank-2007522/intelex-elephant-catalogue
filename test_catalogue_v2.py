import tempfile
import unittest
from pathlib import Path

from streamlit.testing.v1 import AppTest

import catalogue_v2 as catalogue

RECORD = {
    "elephant_id": "ELE-SIM-001",
    "left_image": "Not available", "right_image": "Not available",
    "front_image": "Not available", "ear_shape": "U",
    "left_ear_tear_hole": "NV", "right_ear_tear_hole": "NV",
    "ear_folds": "U", "scars": "NV", "tail_condition": "U", "tusk_status": "U",
    "sighting_dates": ["2026-12-20"], "record_type": "SIMULATED DATA",
}


class CatalogueV2Tests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.original = catalogue.DATABASE
        catalogue.DATABASE = str(Path(self.temp.name) / "test.db")
        catalogue.create_catalogue()

    def tearDown(self):
        catalogue.DATABASE = self.original
        self.temp.cleanup()

    def test_save_and_retrieve(self):
        catalogue.add_elephant(RECORD)
        result = catalogue.get_elephant("ELE-SIM-001")
        self.assertEqual(result, {**RECORD, "sighting_dates": "2026-12-20"})

    def test_duplicate_id_rejected(self):
        catalogue.add_elephant(RECORD)
        with self.assertRaisesRegex(ValueError, "already exists"):
            catalogue.add_elephant({**RECORD, "elephant_id": " ele-sim-001 "})

    def test_invalid_input_rejected(self):
        for change in ({"elephant_id": " "}, {"sighting_dates": []},
                       {"sighting_dates": ["20-12-2026"]}, {"ear_shape": None},
                       {"tusk_status": "B"}, {"record_type": "AUTHORISED DATA"}):
            with self.assertRaises(ValueError):
                catalogue.add_elephant({**RECORD, **change})
        self.assertEqual(catalogue.list_ids(), [])

    def test_save_through_interface(self):
        app = AppTest.from_file("app.py", default_timeout=30).run()
        app.text_input(key="new_id").input("ELE-SIM-001")
        for field in catalogue.CODES:
            app.selectbox(key=field).set_value(RECORD[field])
        app.text_area(key="dates").input("2026-12-20")
        app.button[0].click().run()
        self.assertFalse(app.exception)
        self.assertIn("saved", app.success[0].value)
        self.assertEqual(app.header[0].value, "ELE-SIM-001")
        app.button[0].click().run()
        self.assertIn("already exists", app.error[0].value)


if __name__ == "__main__":
    unittest.main()
