"""Validate a populated pdk.db against plausibility limits and .bins.csv."""

from __future__ import annotations

import csv
from pathlib import Path

from .retrieval import PDKRetrieval


def _walk_bins_csvs(pdk_root: Path):
    for path in pdk_root.glob("cells/*/sky130_fd_pr__*.bins.csv"):
        device = path.name[: -len(".bins.csv")]
        with path.open() as fh:
            for row in csv.DictReader(fh):
                # A handful of 20V cells include a non-schema "model corner"
                # row; only yield rows that have a numeric (bin, W, L).
                if not (row.get("bin") and row.get("W") and row.get("L")):
                    continue
                yield device, int(row["bin"]), float(row["W"]), float(row["L"])


def validate(db_path: str | Path, pdk_root: str | Path) -> dict:
    errors: list[str] = []
    stats = {"devices": 0, "bins": 0, "csv_rows_checked": 0, "csv_mismatches": 0}

    with PDKRetrieval(db_path) as api:
        known = {
            r["device_name"]: dict(r)
            for r in api._conn.execute(
                "SELECT device_name, vt_flavor, native FROM devices"
            )
        }

        rows = api._conn.execute(
            "SELECT device_name, bin_index, polarity, lmin, lmax, wmin, wmax,"
            "       vth0, u0, cgdo, cgso FROM bins"
        ).fetchall()
        stats["bins"] = len(rows)
        stats["devices"] = len(known)

        for r in rows:
            tag = f"{r['device_name']} bin {r['bin_index']}"
            dev = known[r["device_name"]]
            # Native and zero-Vt flavors sit near 0 V by construction.
            is_native = bool(dev["native"]) or dev["vt_flavor"] in ("native", "zvt")

            if r["lmin"] >= r["lmax"]:
                errors.append(f"{tag}: bad L range lmin={r['lmin']} lmax={r['lmax']}")
            if r["wmin"] >= r["wmax"]:
                errors.append(f"{tag}: bad W range wmin={r['wmin']} wmax={r['wmax']}")
            if r["vth0"] is not None:
                lo = 0.0 if is_native else 0.1
                if not (lo <= abs(r["vth0"]) <= 2.0):
                    errors.append(f"{tag}: vth0={r['vth0']} out of plausible range")
            if r["u0"] is not None and r["u0"] <= 0:
                errors.append(f"{tag}: u0={r['u0']} not positive")
            if r["cgdo"] is not None and not (1e-12 <= r["cgdo"] <= 1e-7):
                errors.append(f"{tag}: cgdo={r['cgdo']} out of plausible range")

        for device, expected_bin, w_um, l_um in _walk_bins_csvs(Path(pdk_root)):
            # RF and a handful of other devices have .bins.csv files but
            # aren't ingested; checking them here would be noise.
            if device not in known:
                continue
            stats["csv_rows_checked"] += 1
            got = api.get_bin(device, W=w_um * 1e-6, L=l_um * 1e-6)
            if got is None or got["bin"] != expected_bin:
                stats["csv_mismatches"] += 1
                errors.append(
                    f"{device}: W={w_um}u L={l_um}u expected bin {expected_bin}, "
                    f"got {got['bin'] if got else None}"
                )

    return {"errors": errors, "stats": stats}
