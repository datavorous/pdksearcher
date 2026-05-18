"""Walk through the five calls from the current-mirror design scenario
described in plan.md, and verify the three correctness checks at the
bottom of that section.

Run after `python -m pdksearcher.build skywater-pdk-libs-sky130_fd_pr pdk.db`.
"""

from __future__ import annotations

import json
from pdksearcher import PDKRetrieval


def banner(n: int, title: str) -> None:
    print()
    print(f"=== Call {n}: {title} " + "=" * (60 - len(title)))


def show(obj) -> None:
    print(json.dumps(obj, indent=2, default=str))


def main() -> None:
    api = PDKRetrieval("pdk.db")

    # ------------------------------------------------------------------
    banner(1, "list_devices(NMOS, 1.8V)")
    devs = api.list_devices(device_type="NMOS", supply_voltage=1.8)
    show(devs)

    # ------------------------------------------------------------------
    banner(2, "find_devices(NMOS, 1.8V, L=150nm)")
    found = api.find_devices(device_type="NMOS", supply_voltage=1.8, L=150e-9)
    show(found)

    # ------------------------------------------------------------------
    banner(3, "compare_devices(standard vs lvt, W=2um L=150nm)")
    cmp = api.compare_devices(
        ["sky130_fd_pr__nfet_01v8", "sky130_fd_pr__nfet_01v8_lvt"],
        W=2e-6, L=150e-9,
    )
    show(cmp)

    # ------------------------------------------------------------------
    banner(4, "get_geometry_limits(nfet_01v8)")
    geom = api.get_geometry_limits("sky130_fd_pr__nfet_01v8")
    show(geom)

    # ------------------------------------------------------------------
    banner(5, "get_device_parameters(nfet_01v8, W=2um L=150nm)")
    params = api.get_device_parameters("sky130_fd_pr__nfet_01v8",
                                       W=2e-6, L=150e-9)
    show(params)

    # ------------------------------------------------------------------
    print()
    print("=== Correctness checks " + "=" * 50)

    # 1. The returned bin's range must actually contain (2um, 150nm).
    assert params is not None, "expected a bin"
    assert params["wmin"] <= 2e-6 <= params["wmax"], \
        f"W=2um not in [{params['wmin']}, {params['wmax']}]"
    assert params["lmin"] <= 150e-9 <= params["lmax"], \
        f"L=150nm not in [{params['lmin']}, {params['lmax']}]"
    print(f"  [PASS] bin {params['bin']} envelope contains (W=2um, L=150nm)")

    # 2. Numbers physically reasonable.
    assert 0.3 <= params["vth0"] <= 0.6, f"vth0={params['vth0']} suspicious"
    assert 1e-9 <= params["toxe"] <= 1e-8, f"toxe={params['toxe']} suspicious"
    assert 1e-11 <= params["cgdo"] <= 1e-8, f"cgdo={params['cgdo']} suspicious"
    print(f"  [PASS] vth0={params['vth0']}  toxe={params['toxe']}  "
          f"cgdo={params['cgdo']}  (physically reasonable)")

    # 3. Illegal geometry returns None.
    illegal = api.get_device_parameters("sky130_fd_pr__nfet_01v8",
                                        W=2e-6, L=50e-9)
    assert illegal is None, f"expected None for L=50nm, got {illegal}"
    print(f"  [PASS] L=50nm (below minimum) returns None")

    api.close()
    print()
    print("All five calls succeeded and all three correctness checks pass.")


if __name__ == "__main__":
    main()
