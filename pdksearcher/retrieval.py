"""Query API over the populated PDK database. Width and length are in meters."""

from __future__ import annotations

import sqlite3
from pathlib import Path

from .db import BIN_PARAM_COLUMNS, connect


class PDKRetrieval:
    """Read-only handle to a populated pdk.db."""

    def __init__(self, db_path: str | Path = "pdk.db"):
        self._conn = connect(db_path)

    def _bin_row_to_dict(self, row: sqlite3.Row) -> dict:
        d = {
            "device": row["device_name"],
            "bin": row["bin_index"],
            "polarity": row["polarity"],
        }
        for c in BIN_PARAM_COLUMNS:
            d[c] = row[c]
        return d

    def list_devices(
        self,
        device_type: str | None = None,
        supply_voltage: float | None = None,
        vt_flavor: str | None = None,
        intended_use: str | None = None,
    ) -> list[str]:
        """Return device names matching every given constraint."""
        clauses, params = [], []
        if device_type is not None:
            clauses.append("device_type = ?")
            params.append(device_type.upper())
        if supply_voltage is not None:
            clauses.append("ABS(supply_voltage - ?) < 1e-6")
            params.append(float(supply_voltage))
        if vt_flavor is not None:
            clauses.append("vt_flavor = ?")
            params.append(vt_flavor)
        if intended_use is not None:
            clauses.append("intended_use = ?")
            params.append(intended_use)

        sql = "SELECT device_name FROM devices"
        if clauses:
            sql += " WHERE " + " AND ".join(clauses)
        sql += " ORDER BY device_name"
        return [r["device_name"] for r in self._conn.execute(sql, params)]

    def get_bin(self, device_name: str, W: float, L: float) -> dict | None:
        """Return the bin whose envelope covers (W, L), or None if illegal."""
        # 1 fm epsilon — well below any real geometry, accommodates the
        # half-ULP misses you get passing the canonical W/L from .bins.csv.
        eps = 1e-12
        row = self._conn.execute(
            """
            SELECT * FROM bins
            WHERE device_name = ?
              AND lmin - ? <= ? AND ? <= lmax + ?
              AND wmin - ? <= ? AND ? <= wmax + ?
            ORDER BY bin_index
            LIMIT 1
            """,
            (device_name, eps, float(L), float(L), eps, eps, float(W), float(W), eps),
        ).fetchone()
        return self._bin_row_to_dict(row) if row is not None else None

    get_device_parameters = get_bin

    def find_devices(
        self,
        device_type: str | None = None,
        supply_voltage: float | None = None,
        L: float | None = None,
        vth_min: float | None = None,
        vth_max: float | None = None,
        vt_flavor: str | None = None,
    ) -> list[dict]:
        """Return one representative bin per matching device, sorted by |Vth|."""
        clauses = ["d.device_name = b.device_name"]
        params: list = []
        if device_type is not None:
            clauses.append("d.device_type = ?")
            params.append(device_type.upper())
        if supply_voltage is not None:
            clauses.append("ABS(d.supply_voltage - ?) < 1e-6")
            params.append(float(supply_voltage))
        if vt_flavor is not None:
            clauses.append("d.vt_flavor = ?")
            params.append(vt_flavor)
        if L is not None:
            clauses.append("b.lmin <= ? AND ? <= b.lmax")
            params.extend([float(L), float(L)])
        if vth_min is not None:
            clauses.append("b.vth0 >= ?")
            params.append(float(vth_min))
        if vth_max is not None:
            clauses.append("b.vth0 <= ?")
            params.append(float(vth_max))

        sql = f"""
            SELECT d.device_name, d.device_type, d.vt_flavor, d.supply_voltage,
                   b.bin_index, b.vth0, b.u0, b.lmin, b.lmax, b.wmin, b.wmax
              FROM devices d, bins b
             WHERE {' AND '.join(clauses)}
        """
        rows = self._conn.execute(sql, params).fetchall()

        per_device: dict[str, sqlite3.Row] = {}
        for r in rows:
            name = r["device_name"]
            if name not in per_device or r["bin_index"] < per_device[name]["bin_index"]:
                per_device[name] = r

        out = [
            {
                "device_name": r["device_name"],
                "device_type": r["device_type"],
                "vt_flavor": r["vt_flavor"],
                "supply_voltage": r["supply_voltage"],
                "bin": r["bin_index"],
                "vth0_at_L": r["vth0"],
                "u0_at_L": r["u0"],
                "L_range": (r["lmin"], r["lmax"]),
                "W_range": (r["wmin"], r["wmax"]),
            }
            for r in per_device.values()
        ]
        out.sort(key=lambda d: (abs(d["vth0_at_L"]), d["device_name"]))
        return out

    def find_devices_by_vth(
        self, vth_min: float, vth_max: float, L: float
    ) -> list[dict]:
        return self.find_devices(vth_min=vth_min, vth_max=vth_max, L=L)

    def compare_devices(
        self, device_names: list[str], W: float, L: float
    ) -> list[dict]:
        """Look up the same (W, L) across multiple devices, side by side."""
        out = []
        for name in device_names:
            bin_data = self.get_bin(name, W=W, L=L)
            if bin_data is None:
                out.append({"device": name, "legal_geometry": False})
            else:
                bin_data["legal_geometry"] = True
                out.append(bin_data)
        return out

    def get_geometry_range(self, device_name: str) -> dict | None:
        """Return the (W, L) envelope and total bin count for one device."""
        row = self._conn.execute(
            """
            SELECT MIN(lmin) AS lmin, MAX(lmax) AS lmax,
                   MIN(wmin) AS wmin, MAX(wmax) AS wmax,
                   COUNT(*)  AS bins
              FROM bins
             WHERE device_name = ?
            """,
            (device_name,),
        ).fetchone()
        if row["bins"] == 0:
            return None
        return {
            "device": device_name,
            "L_min": row["lmin"],
            "L_max": row["lmax"],
            "W_min": row["wmin"],
            "W_max": row["wmax"],
            "bins": row["bins"],
        }

    get_geometry_limits = get_geometry_range

    def close(self) -> None:
        self._conn.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
