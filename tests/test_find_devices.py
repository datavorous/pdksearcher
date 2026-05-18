import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from pdksearcher import PDKRetrieval


def main():
    db = PDKRetrieval("pdk.db")

    print("--- NMOS at L=150nm ---")
    print(json.dumps(
        db.find_devices(device_type="NMOS", L=150e-9),
        indent=2, default=str,
    ))

    print("--- PMOS at L=150nm ---")
    print(json.dumps(
        db.find_devices(device_type="PMOS", L=150e-9),
        indent=2, default=str,
    ))

    print("--- NMOS, 1.8V, L=150nm ---")
    print(json.dumps(
        db.find_devices(device_type="NMOS", supply_voltage=1.8, L=150e-9),
        indent=2, default=str,
    ))

    print("--- NMOS, vth0 in [0.2, 0.4], L=150nm ---")
    print(json.dumps(
        db.find_devices(device_type="NMOS", L=150e-9, vth_min=0.2, vth_max=0.4),
        indent=2, default=str,
    ))

    print("--- PMOS, vth0 in [-1.2, -0.7] (negative, PMOS), L=150nm ---")
    print(json.dumps(
        db.find_devices(device_type="PMOS", L=150e-9, vth_min=-1.2, vth_max=-0.7),
        indent=2, default=str,
    ))

    print("--- lvt flavor only ---")
    print(json.dumps(
        db.find_devices(vt_flavor="lvt", L=150e-9),
        indent=2, default=str,
    ))

    print("--- NMOS 5V I/O (long-channel L=500nm) ---")
    print(json.dumps(
        db.find_devices(device_type="NMOS", supply_voltage=5.0, L=500e-9),
        indent=2, default=str,
    ))

    print("--- no L constraint (any bin) ---")
    print(json.dumps(
        db.find_devices(device_type="NMOS", supply_voltage=1.8),
        indent=2, default=str,
    ))

    print("--- find_devices_by_vth alias ---")
    print(json.dumps(
        db.find_devices_by_vth(vth_min=0.2, vth_max=0.5, L=150e-9),
        indent=2, default=str,
    ))

    print("--- no results (vth range empty) ---")
    print(json.dumps(
        db.find_devices(device_type="NMOS", L=150e-9, vth_min=5.0, vth_max=6.0),
        indent=2, default=str,
    ))

    db.close()


if __name__ == "__main__":
    main()
