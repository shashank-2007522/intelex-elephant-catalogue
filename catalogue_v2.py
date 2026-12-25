"""Revised catalogue aligned with the Subtask 1 specification.

Uses its own database file; catalogue.py and elephant_catalogue.db are untouched.
"""
import sqlite3
from contextlib import closing
from datetime import date
from pathlib import Path

DATABASE = str(Path(__file__).with_name("elephant_catalogue_v2.db"))

PRESENCE = {"P": "Present", "A": "Absent", "U": "Unknown", "NV": "Not visible"}
CODES = {
    "ear_shape": {"ROUNDED": "Rounded", "BROAD": "Broad", "NARROW": "Narrow",
                  "IRREGULAR": "Irregular", "U": "Unknown", "NV": "Not visible"},
    "left_ear_tear_hole": PRESENCE,
    "right_ear_tear_hole": PRESENCE,
    "ear_folds": PRESENCE,
    "scars": PRESENCE,
    "tail_condition": {"I": "Intact", "D": "Damaged", "O": "Other visible variation",
                       "U": "Unknown", "NV": "Not visible"},
    "tusk_status": {"BOTH": "Both visible", "LEFT": "Left visible",
                    "RIGHT": "Right visible", "NONE": "No tusks present",
                    "U": "Unknown", "NV": "Not visible"},
}
IMAGES = ("left_image", "right_image", "front_image")
FIELDS = ("elephant_id", *IMAGES, *CODES, "sighting_dates", "record_type")


def _connect():
    return closing(sqlite3.connect(DATABASE))


def create_catalogue():
    columns = ["elephant_id TEXT PRIMARY KEY NOT NULL CHECK (trim(elephant_id) <> '')"]
    columns += [f"{name} TEXT NOT NULL" for name in IMAGES]
    for name, options in CODES.items():
        allowed = ",".join(f"'{code}'" for code in options)
        columns.append(f"{name} TEXT NOT NULL CHECK ({name} IN ({allowed}))")
    columns += ["sighting_dates TEXT NOT NULL",
                "record_type TEXT NOT NULL CHECK (record_type = 'SIMULATED DATA')"]
    with _connect() as connection, connection:
        connection.execute(f"CREATE TABLE IF NOT EXISTS elephants ({','.join(columns)})")


def parse_dates(dates):
    if not dates:
        raise ValueError("Enter at least one sighting date.")
    for text in dates:
        try:
            valid = date.fromisoformat(text).isoformat() == text
        except ValueError:
            valid = False
        if not valid:
            raise ValueError(f"'{text}' is not a valid date. Use YYYY-MM-DD.")
    return sorted(set(dates))


def add_elephant(record):
    record = dict(record)
    record["elephant_id"] = record["elephant_id"].strip().upper()
    if not record["elephant_id"]:
        raise ValueError("Enter an Elephant ID.")
    for name, options in CODES.items():
        if record[name] not in options:
            raise ValueError(f"Choose a value for {name.replace('_', ' ')}.")
    if record["record_type"] != "SIMULATED DATA":
        raise ValueError("This demonstration accepts SIMULATED DATA only.")
    record["sighting_dates"] = ",".join(parse_dates(record["sighting_dates"]))
    try:
        with _connect() as connection, connection:
            connection.execute(
                f"INSERT INTO elephants ({','.join(FIELDS)}) "
                f"VALUES ({','.join('?' for _ in FIELDS)})",
                [record[field] for field in FIELDS])
    except sqlite3.IntegrityError as error:
        if "UNIQUE" in str(error):
            raise ValueError(f"{record['elephant_id']} already exists. "
                             "The saved record was not changed.") from error
        raise
    return record["elephant_id"]


def get_elephant(elephant_id):
    with _connect() as connection, connection:
        connection.row_factory = sqlite3.Row
        row = connection.execute("SELECT * FROM elephants WHERE elephant_id = ?",
                                 (elephant_id.strip().upper(),)).fetchone()
    return dict(row) if row else None


def list_ids():
    with _connect() as connection, connection:
        rows = connection.execute("SELECT elephant_id FROM elephants ORDER BY elephant_id")
        return [row[0] for row in rows]
