"""SQLite schema and bulk loader. One row per device, one row per bin."""

from __future__ import annotations

import sqlite3
from pathlib import Path

BIN_PARAM_COLUMNS = [
    "lmin",
    "lmax",
    "wmin",
    "wmax",
    "vth0",
    "u0",
    "vsat",
    "toxe",
    "cgdo",
    "cgso",
    "rdsw",
    "noia",
    "noib",
    "af",
    "ef",
    "kf",
    "tnom",
    "kt1",
    "ute",
    "nfactor",
    "voff",
    "lint",
    "wint",
]

SCHEMA = f"""
CREATE TABLE devices (
    device_name     TEXT PRIMARY KEY,
    device_type     TEXT NOT NULL,
    supply_voltage  REAL,
    gate_voltage    REAL,
    drain_voltage   REAL,
    vt_flavor       TEXT NOT NULL,
    intended_use    TEXT NOT NULL,
    isolated        INTEGER NOT NULL DEFAULT 0,
    native          INTEGER NOT NULL DEFAULT 0,
    process         TEXT NOT NULL,
    spice_file      TEXT NOT NULL,
    bins_csv        TEXT
);

CREATE TABLE bins (
    id              INTEGER PRIMARY KEY,
    device_name     TEXT NOT NULL REFERENCES devices(device_name),
    bin_index       INTEGER NOT NULL,
    polarity        TEXT NOT NULL,
    {",\n    ".join(f"{c} REAL" for c in BIN_PARAM_COLUMNS)},
    UNIQUE(device_name, bin_index)
);

CREATE INDEX idx_bins_device          ON bins(device_name);
CREATE INDEX idx_bins_device_geometry ON bins(device_name, lmin, lmax, wmin, wmax);
"""


def connect(db_path: str | Path) -> sqlite3.Connection:
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_schema(conn: sqlite3.Connection) -> None:
    conn.executescript("DROP TABLE IF EXISTS bins; DROP TABLE IF EXISTS devices;")
    conn.executescript(SCHEMA)
    conn.commit()


def load_device(
    conn: sqlite3.Connection, device_row: dict, bin_rows: list[dict]
) -> None:
    """Insert one device and all of its bins."""
    conn.execute(
        """
        INSERT INTO devices (
            device_name, device_type, supply_voltage, gate_voltage, drain_voltage,
            vt_flavor, intended_use, isolated, native, process, spice_file, bins_csv
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            device_row["device_name"],
            device_row["device_type"],
            device_row["supply_voltage"],
            device_row["gate_voltage"],
            device_row["drain_voltage"],
            device_row["vt_flavor"],
            device_row["use"],
            int(device_row["isolated"]),
            int(device_row["native"]),
            device_row["process"],
            device_row["spice_file"],
            device_row["bins_csv"],
        ),
    )

    cols = ["device_name", "bin_index", "polarity", *BIN_PARAM_COLUMNS]
    placeholders = ",".join(["?"] * len(cols))
    insert_sql = f"INSERT INTO bins ({','.join(cols)}) VALUES ({placeholders})"

    # A few 20V variants use a single un-numbered model (`…__base`) rather
    # than `…__base.0`; assign sequential indices in that case.
    next_index = 0
    for rec in bin_rows:
        bin_idx = rec["bin"] if rec["bin"] is not None else next_index
        next_index = max(next_index, bin_idx + 1)
        row = [device_row["device_name"], bin_idx, rec["polarity"]]
        row.extend(rec.get(c) for c in BIN_PARAM_COLUMNS)
        conn.execute(insert_sql, row)
