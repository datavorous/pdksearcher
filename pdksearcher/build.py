"""End-to-end pipeline: PDK directory -> pdk.db.

python -m pdksearcher.build skywater-pdk-libs-sky130_fd_pr pdk.db
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .db import connect, init_schema, load_device
from .inventory import inventory
from .metadata import decode_device_name
from .parser import parse_spice_file
from .validator import validate


def build(pdk_root: str | Path, db_path: str | Path, verbose: bool = True) -> dict:
    pdk_root = Path(pdk_root)
    db_path = Path(db_path)

    if verbose:
        print(f"[1/5] Inventorying {pdk_root}")
    manifest = inventory(pdk_root)
    if verbose:
        print(f"      found {len(manifest)} MOS device(s)")

    if verbose:
        print("[2/5] Parsing SPICE model files")
    parsed: dict[str, list[dict]] = {}
    total_bins = 0
    for device, info in manifest.items():
        bins = parse_spice_file(info["spice_file"], device)
        parsed[device] = bins
        total_bins += len(bins)
        if verbose:
            print(f"      {device:50s} {len(bins):3d} bins")
    if verbose:
        print(f"      total: {total_bins} bins across {len(parsed)} devices")

    if verbose:
        print("[3/5] Decoding device metadata")
    metadata = {d: decode_device_name(d) for d in manifest}

    if verbose:
        print(f"[4/5] Loading {db_path}")
    conn = connect(db_path)
    try:
        init_schema(conn)
        for device, info in manifest.items():
            device_row = {
                **metadata[device],
                "device_name": device,
                "device_type": info["device_type"],
                "spice_file": info["spice_file"],
                "bins_csv": info["bins_csv"],
            }
            load_device(conn, device_row, parsed[device])
        conn.commit()
    finally:
        conn.close()

    if verbose:
        print("[5/5] Validating")
    result = validate(db_path, pdk_root)
    if verbose:
        print(f"      stats: {result['stats']}")
        if result["errors"]:
            print(f"      {len(result['errors'])} error(s):")
            for e in result["errors"][:10]:
                print(f"        - {e}")
            if len(result["errors"]) > 10:
                print(f"        ... and {len(result['errors']) - 10} more")
        else:
            print("      no errors")
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="pdksearcher.build",
        description="Build pdk.db from a sky130 PDK tree.",
    )
    parser.add_argument("pdk_root", help="Path to skywater-pdk-libs-sky130_fd_pr/")
    parser.add_argument(
        "db_path", nargs="?", default="pdk.db", help="Output SQLite path"
    )
    parser.add_argument("-q", "--quiet", action="store_true")
    args = parser.parse_args(argv)

    result = build(args.pdk_root, args.db_path, verbose=not args.quiet)
    return 0 if not result["errors"] else 1


if __name__ == "__main__":
    sys.exit(main())
