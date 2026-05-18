"""Decode a sky130 device name into structured metadata.

The PDK names encode type, supply, threshold flavor, and isolation, e.g.:
    nfet_01v8           NMOS,  1.8 V, standard Vt
    pfet_01v8_hvt       PMOS,  1.8 V, high Vt
    nfet_03v3_nvt       NMOS,  3.3 V, native Vt
    nfet_g5v0d10v5      NMOS,  5.0 V gate / 10.5 V drain (I/O)
    nfet_20v0_iso       NMOS, 20  V, isolated body
"""

from __future__ import annotations

import re

_SIMPLE_V_RE = re.compile(r"^(\d{1,2})v(\d)$")
_GATE_DRAIN_RE = re.compile(r"^g(\d{1,2})v(\d)d(\d{1,2})v(\d)$")

_FLAVOR_TOKENS = {"lvt", "hvt", "mvt", "zvt"}


def decode_device_name(name: str) -> dict:
    """Best-effort metadata derived purely from the device name."""
    info = {
        "device_name": name,
        "type": None,
        "supply_voltage": None,
        "gate_voltage": None,
        "drain_voltage": None,
        "vt_flavor": "standard",
        "use": "analog",
        "isolated": False,
        "native": False,
        "process": "sky130",
    }

    short = name.removeprefix("sky130_fd_pr__").removeprefix("sky130_fd_pr_")
    tokens = short.split("_")

    head, *rest = tokens
    if head == "nfet":
        info["type"] = "NMOS"
    elif head == "pfet":
        info["type"] = "PMOS"

    for tok in rest:
        if tok in _FLAVOR_TOKENS:
            info["vt_flavor"] = tok
            continue
        if tok == "nvt":
            info["vt_flavor"] = "native"
            info["native"] = True
            continue
        if tok == "iso":
            info["isolated"] = True
            continue
        if tok == "reverse":
            continue

        m = _SIMPLE_V_RE.match(tok)
        if m:
            info["supply_voltage"] = int(m.group(1)) + int(m.group(2)) / 10.0
            continue

        gd = _GATE_DRAIN_RE.match(tok)
        if gd:
            g = int(gd.group(1)) + int(gd.group(2)) / 10.0
            d = int(gd.group(3)) + int(gd.group(4)) / 10.0
            info["gate_voltage"] = g
            info["drain_voltage"] = d
            info["supply_voltage"] = g

    sv = info["supply_voltage"]
    if sv is None or sv < 5.0:
        info["use"] = "analog"
    elif sv < 15.0:
        info["use"] = "io"
    else:
        info["use"] = "power"

    return info
