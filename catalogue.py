import sqlite3
from datetime import date
from contextlib import closing

DATABASE = "elephant_catalogue.db"

# Allowed catalogue codes
EAR_CODES = ("P", "A", "NV", "U")
TAIL_CODES = ("I", "M", "D", "NV", "U")
TUSK_CODES = ("P", "A", "B", "NV", "U")
RECORD_TYPES = ("SIMULATED DATA", "AUTHORISED DATA")


def create_catalogue():
    with closing(sqlite3.connect(DATABASE)) as connection, connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS elephants (
                elephant_id TEXT PRIMARY KEY,
                front_image TEXT NOT NULL,
                left_image TEXT NOT NULL,
                right_image TEXT NOT NULL,
                left_ear_tear_hole TEXT NOT NULL
                    CHECK (left_ear_tear_hole IN ('P','A','NV','U')),
                right_ear_tear_hole TEXT NOT NULL
                    CHECK (right_ear_tear_hole IN ('P','A','NV','U')),
                ear_folds TEXT NOT NULL
                    CHECK (ear_folds IN ('P','A','NV','U')),
                scars TEXT NOT NULL
                    CHECK (scars IN ('P','A','NV','U')),
                tail_condition TEXT NOT NULL
                    CHECK (tail_condition IN ('I','M','D','NV','U')),
                tusk_status TEXT NOT NULL
                    CHECK (tusk_status IN ('P','A','B','NV','U')),
                sighting_dates TEXT NOT NULL,
                record_type TEXT NOT NULL
                    CHECK (record_type IN
                    ('SIMULATED DATA','AUTHORISED DATA'))
            )
        """)


def add_elephant(record):
    if not record["sighting_dates"]:
        raise ValueError("At least one sighting date is required.")

    for sighting_date in record["sighting_dates"]:
        if date.fromisoformat(sighting_date).isoformat() != sighting_date:
            raise ValueError("Use YYYY-MM-DD date format.")

    fields = (
        "elephant_id", "front_image", "left_image", "right_image",
        "left_ear_tear_hole", "right_ear_tear_hole",
        "ear_folds", "scars", "tail_condition", "tusk_status",
        "sighting_dates", "record_type"
    )

    values = [record[field] for field in fields]
    values[10] = ",".join(record["sighting_dates"])

    with closing(sqlite3.connect(DATABASE)) as connection, connection:        connection.execute(
            f"INSERT INTO elephants ({','.join(fields)}) "
            f"VALUES ({','.join('?' for _ in fields)})",
            values
        )


def get_elephant(elephant_id):
    with closing(sqlite3.connect(DATABASE)) as connection, connection:
        connection.row_factory = sqlite3.Row
        result = connection.execute(
            "SELECT * FROM elephants WHERE elephant_id = ?",
            (elephant_id,)
        ).fetchone()

        return dict(result) if result else None
