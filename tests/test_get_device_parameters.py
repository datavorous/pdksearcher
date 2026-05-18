import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from pdksearcher import PDKRetrieval


def main():
    db = PDKRetrieval("pdk.db")

    print("--- nfet_01v8 W=2um L=150nm ---")
    print(json.dumps(
        db.get_device_parameters("sky130_fd_pr__nfet_01v8", W=2e-6, L=150e-9),
        indent=2, default=str,
    ))

    print("--- nfet_01v8 minimum geometry (W=1.26um L=150nm) ---")
    print(json.dumps(
        db.get_device_parameters("sky130_fd_pr__nfet_01v8", W=1.26e-6, L=150e-9),
        indent=2, default=str,
    ))

    print("--- nfet_01v8 large (W=3um L=8um) ---")
    print(json.dumps(
        db.get_device_parameters("sky130_fd_pr__nfet_01v8", W=3e-6, L=8e-6),
        indent=2, default=str,
    ))

    print("--- pfet_01v8 W=2um L=150nm ---")
    print(json.dumps(
        db.get_device_parameters("sky130_fd_pr__pfet_01v8", W=2e-6, L=150e-9),
        indent=2, default=str,
    ))

    print("--- pfet_01v8_hvt W=1um L=150nm ---")
    print(json.dumps(
        db.get_device_parameters("sky130_fd_pr__pfet_01v8_hvt", W=1e-6, L=150e-9),
        indent=2, default=str,
    ))

    print("--- nfet_01v8_lvt W=1um L=150nm ---")
    print(json.dumps(
        db.get_device_parameters("sky130_fd_pr__nfet_01v8_lvt", W=1e-6, L=150e-9),
        indent=2, default=str,
    ))

    print("--- nfet_g5v0d10v5 W=5um L=500nm ---")
    print(json.dumps(
        db.get_device_parameters("sky130_fd_pr__nfet_g5v0d10v5", W=5e-6, L=500e-9),
        indent=2, default=str,
    ))

    print("--- ILLEGAL: L too small (50nm) ---")
    print(json.dumps(
        db.get_device_parameters("sky130_fd_pr__nfet_01v8", W=2e-6, L=50e-9),
        indent=2, default=str,
    ))

    print("--- ILLEGAL: W too small (100nm) ---")
    print(json.dumps(
        db.get_device_parameters("sky130_fd_pr__nfet_01v8", W=100e-9, L=150e-9),
        indent=2, default=str,
    ))

    print("--- ILLEGAL: W between bins for lvt (W=2um) ---")
    print(json.dumps(
        db.get_device_parameters("sky130_fd_pr__nfet_01v8_lvt", W=2e-6, L=150e-9),
        indent=2, default=str,
    ))

    print("--- UNKNOWN device ---")
    print(json.dumps(
        db.get_device_parameters("sky130_fd_pr__does_not_exist", W=1e-6, L=150e-9),
        indent=2, default=str,
    ))

    print("--- get_bin alias (same call) ---")
    print(json.dumps(
        db.get_bin("sky130_fd_pr__nfet_01v8", W=2e-6, L=150e-9),
        indent=2, default=str,
    ))

    db.close()


if __name__ == "__main__":
    main()
