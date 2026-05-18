import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from pdksearcher import PDKRetrieval


def main():
    db = PDKRetrieval("pdk.db")

    print("--- all devices ---")
    print(json.dumps(db.list_devices(), indent=2))

    print("--- NMOS only ---")
    print(json.dumps(db.list_devices(device_type="NMOS"), indent=2))

    print("--- PMOS only ---")
    print(json.dumps(db.list_devices(device_type="PMOS"), indent=2))

    print("--- 1.8V supply ---")
    print(json.dumps(db.list_devices(supply_voltage=1.8), indent=2))

    print("--- 5.0V supply ---")
    print(json.dumps(db.list_devices(supply_voltage=5.0), indent=2))

    print("--- lvt flavor ---")
    print(json.dumps(db.list_devices(vt_flavor="lvt"), indent=2))

    print("--- hvt flavor ---")
    print(json.dumps(db.list_devices(vt_flavor="hvt"), indent=2))

    print("--- analog use ---")
    print(json.dumps(db.list_devices(intended_use="analog"), indent=2))

    print("--- io use ---")
    print(json.dumps(db.list_devices(intended_use="io"), indent=2))

    print("--- power use ---")
    print(json.dumps(db.list_devices(intended_use="power"), indent=2))

    print("--- NMOS + 1.8V + standard + analog ---")
    print(json.dumps(
        db.list_devices(device_type="NMOS", supply_voltage=1.8,
                        vt_flavor="standard", intended_use="analog"),
        indent=2,
    ))

    print("--- no match (PMOS + 20V + lvt) ---")
    print(json.dumps(
        db.list_devices(device_type="PMOS", supply_voltage=20.0, vt_flavor="lvt"),
        indent=2,
    ))

    db.close()


if __name__ == "__main__":
    main()
