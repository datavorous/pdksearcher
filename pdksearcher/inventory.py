"""Walk a sky130 PDK tree and locate the canonical model file per MOS device.

Corner files (`__ff`, `__ss`, `__leak`, …) are skipped; we only ingest
the nominal model. The 20V devices have no plain `.pm3.spice` file, so
their `__subcircuit.pm3.spice` is treated as canonical there.
"""

from __future__ import annotations

from pathlib import Path

_CORNER_SUFFIXES = {
    "ff",
    "fs",
    "sf",
    "ss",
    "tt",
    "leak",
    "tt_leak",
    "tt_correln",
    "tt_correlp",
    "wafer",
    "mismatch",
    "subvt_mismatch",
}


def _strip_corner(stem: str) -> tuple[str, str | None]:
    name = stem[:-4] if stem.endswith(".pm3") else stem
    if "__" not in name:
        return name, None
    head, tail = name.rsplit("__", 1)
    if tail in _CORNER_SUFFIXES or tail == "subcircuit":
        return head, tail
    return name, None


def _new_entry(device: str, cell_dir: Path) -> dict:
    return {
        "device_name": device,
        "cell_dir": str(cell_dir),
        "nominal": None,
        "subcircuit": None,
        "corners": {},
    }


def inventory(pdk_root: str | Path) -> dict[str, dict]:
    """Return a manifest of MOS devices: name -> {spice_file, bins_csv, ...}."""
    cells_dir = Path(pdk_root) / "cells"
    if not cells_dir.is_dir():
        raise FileNotFoundError(f"No cells/ directory under {pdk_root}")

    per_device: dict[str, dict] = {}
    for cell_dir in sorted(cells_dir.iterdir()):
        if not cell_dir.is_dir():
            continue
        if not (cell_dir.name.startswith("nfet_") or cell_dir.name.startswith("pfet_")):
            continue

        for spice in cell_dir.glob("sky130_fd_pr__*.pm3.spice"):
            stem = spice.name[: -len(".spice")]
            device, corner = _strip_corner(stem)
            entry = per_device.setdefault(device, _new_entry(device, cell_dir))
            if corner is None:
                entry["nominal"] = str(spice)
            elif corner == "subcircuit":
                entry["subcircuit"] = str(spice)
            else:
                entry["corners"][corner] = str(spice)

        for bins_csv in cell_dir.glob("sky130_fd_pr__*.bins.csv"):
            device = bins_csv.name[: -len(".bins.csv")]
            entry = per_device.setdefault(device, _new_entry(device, cell_dir))
            entry["bins_csv"] = str(bins_csv)

    manifest: dict[str, dict] = {}
    for device, info in per_device.items():
        canonical = info["nominal"] or info["subcircuit"]
        if canonical is None:
            continue
        manifest[device] = {
            "device_name": device,
            "spice_file": canonical,
            "bins_csv": info.get("bins_csv"),
            "cell_dir": info["cell_dir"],
            "device_type": "NMOS" if "nfet" in device else "PMOS",
            "corner_files": info["corners"],
        }
    return manifest
