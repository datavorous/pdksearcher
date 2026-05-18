import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from pdksearcher import PDKRetrieval


def main():
    db = PDKRetrieval("pdk.db")

    print("--- nfet_01v8 ---")
    print(json.dumps(
        db.get_geometry_limits("sky130_fd_pr__nfet_01v8"),
        indent=2, default=str,
    ))

    print("--- nfet_01v8_lvt ---")
    print(json.dumps(
        db.get_geometry_limits("sky130_fd_pr__nfet_01v8_lvt"),
        indent=2, default=str,
    ))

    print("--- pfet_01v8 ---")
    print(json.dumps(
        db.get_geometry_limits("sky130_fd_pr__pfet_01v8"),
        indent=2, default=str,
    ))

    print("--- pfet_01v8_hvt ---")
    print(json.dumps(
        db.get_geometry_limits("sky130_fd_pr__pfet_01v8_hvt"),
        indent=2, default=str,
    ))

    print("--- pfet_01v8_lvt ---")
    print(json.dumps(
        db.get_geometry_limits("sky130_fd_pr__pfet_01v8_lvt"),
        indent=2, default=str,
    ))

    print("--- pfet_01v8_mvt ---")
    print(json.dumps(
        db.get_geometry_limits("sky130_fd_pr__pfet_01v8_mvt"),
        indent=2, default=str,
    ))

    print("--- nfet_g5v0d10v5 ---")
    print(json.dumps(
        db.get_geometry_limits("sky130_fd_pr__nfet_g5v0d10v5"),
        indent=2, default=str,
    ))

    print("--- nfet_g5v0d16v0 ---")
    print(json.dumps(
        db.get_geometry_limits("sky130_fd_pr__nfet_g5v0d16v0"),
        indent=2, default=str,
    ))

    print("--- nfet_03v3_nvt ---")
    print(json.dumps(
        db.get_geometry_limits("sky130_fd_pr__nfet_03v3_nvt"),
        indent=2, default=str,
    ))

    print("--- nfet_20v0 (power device) ---")
    print(json.dumps(
        db.get_geometry_limits("sky130_fd_pr__nfet_20v0"),
        indent=2, default=str,
    ))

    print("--- get_geometry_range alias ---")
    print(json.dumps(
        db.get_geometry_range("sky130_fd_pr__nfet_01v8"),
        indent=2, default=str,
    ))

    print("--- UNKNOWN device ---")
    print(json.dumps(
        db.get_geometry_limits("sky130_fd_pr__does_not_exist"),
        indent=2, default=str,
    ))

    db.close()


if __name__ == "__main__":
    main()
