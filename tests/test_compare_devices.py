import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from pdksearcher import PDKRetrieval


def main():
    db = PDKRetrieval("pdk.db")

    print("--- standard vs lvt NMOS at (W=1um, L=150nm) ---")
    print(json.dumps(
        db.compare_devices(
            ["sky130_fd_pr__nfet_01v8", "sky130_fd_pr__nfet_01v8_lvt"],
            W=1e-6, L=150e-9,
        ),
        indent=2, default=str,
    ))

    print("--- standard vs hvt vs lvt PMOS at (W=1um, L=150nm) ---")
    print(json.dumps(
        db.compare_devices(
            [
                "sky130_fd_pr__pfet_01v8",
                "sky130_fd_pr__pfet_01v8_hvt",
                "sky130_fd_pr__pfet_01v8_lvt",
            ],
            W=1e-6, L=150e-9,
        ),
        indent=2, default=str,
    ))

    print("--- NMOS vs PMOS at (W=2um, L=150nm) ---")
    print(json.dumps(
        db.compare_devices(
            ["sky130_fd_pr__nfet_01v8", "sky130_fd_pr__pfet_01v8"],
            W=2e-6, L=150e-9,
        ),
        indent=2, default=str,
    ))

    print("--- core 1.8V vs I/O 5V (W=5um, L=500nm) ---")
    print(json.dumps(
        db.compare_devices(
            ["sky130_fd_pr__nfet_01v8", "sky130_fd_pr__nfet_g5v0d10v5"],
            W=5e-6, L=500e-9,
        ),
        indent=2, default=str,
    ))

    print("--- one legal, one illegal geometry (W=2um, L=150nm) ---")
    print(json.dumps(
        db.compare_devices(
            ["sky130_fd_pr__nfet_01v8", "sky130_fd_pr__nfet_01v8_lvt"],
            W=2e-6, L=150e-9,
        ),
        indent=2, default=str,
    ))

    print("--- all illegal (L=50nm) ---")
    print(json.dumps(
        db.compare_devices(
            ["sky130_fd_pr__nfet_01v8", "sky130_fd_pr__pfet_01v8"],
            W=1e-6, L=50e-9,
        ),
        indent=2, default=str,
    ))

    print("--- unknown device in list ---")
    print(json.dumps(
        db.compare_devices(
            ["sky130_fd_pr__nfet_01v8", "sky130_fd_pr__does_not_exist"],
            W=1e-6, L=150e-9,
        ),
        indent=2, default=str,
    ))

    db.close()


if __name__ == "__main__":
    main()
