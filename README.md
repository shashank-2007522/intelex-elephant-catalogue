
# INTELEX AI – Elephant Catalogue

## Milestone 2 – Task 2

### Subtask: Create the Catalogue Record Structure

This implementation uses Python and SQLite to store elephant catalogue records.

## Catalogue Fields

- Unique Elephant ID
- Front, Left and Right image slots
- Left and Right ear tear/hole attributes
- Ear folds
- Scars
- Tail condition
- Tusk status
- Sighting dates
- Record type (SIMULATED DATA / AUTHORISED DATA)

## Features

- Structured elephant record storage.
- Unique ID constraint to prevent duplicate records.
- Save and retrieve catalogue records.
- Coded attributes with predefined allowed values.
- Simulated test record.

## Technology

- Python
- SQLite

## Run the Implementation

```bash
python catalogue.py
```

## Run the Tests

```bash
python -m unittest test_catalogue.py
```

## Test Record

Elephant ID: ELE-SIM-001

Record Type: SIMULATED DATA

The test verifies record saving, retrieval and duplicate ID prevention.
