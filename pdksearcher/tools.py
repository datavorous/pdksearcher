"""Agent tool wrapper. `TOOL_SPECS` is the JSON schema list for tool use."""

from __future__ import annotations

from typing import Any

from .retrieval import PDKRetrieval

TOOL_SPECS: list[dict[str, Any]] = [
    {
        "name": "list_devices",
        "description": (
            "List MOS devices available in the PDK that match optional filters. "
            "Use this at the start of device selection to see what flavors "
            "(standard/lvt/hvt/mvt/native) and voltage rails are available."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "device_type": {"type": "string", "enum": ["NMOS", "PMOS"]},
                "supply_voltage": {
                    "type": "number",
                    "description": "Rail in volts, e.g. 1.8 or 5.0",
                },
                "vt_flavor": {
                    "type": "string",
                    "enum": ["standard", "lvt", "hvt", "mvt", "zvt", "native"],
                },
                "intended_use": {
                    "type": "string",
                    "enum": ["analog", "io", "power"],
                },
            },
        },
    },
    {
        "name": "find_devices",
        "description": (
            "Find MOS devices matching design constraints and return their "
            "representative bin (Vth, mobility, geometry envelope) at the given L. "
            "Result is sorted by |Vth| ascending."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "device_type": {"type": "string", "enum": ["NMOS", "PMOS"]},
                "supply_voltage": {"type": "number"},
                "L": {"type": "number", "description": "Channel length in meters"},
                "vth_min": {"type": "number"},
                "vth_max": {"type": "number"},
                "vt_flavor": {"type": "string"},
            },
        },
    },
    {
        "name": "compare_devices",
        "description": (
            "Look up the same (W, L) across multiple devices and return their "
            "parameters side-by-side. Use when choosing between candidate "
            "devices for the same role."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "device_names": {"type": "array", "items": {"type": "string"}},
                "W": {"type": "number"},
                "L": {"type": "number"},
            },
            "required": ["device_names", "W", "L"],
        },
    },
    {
        "name": "get_geometry_limits",
        "description": (
            "Return the legal (W, L) envelope and total bin count for a device. "
            "Call this before sizing to confirm the geometry you plan to use is "
            "within the bin coverage."
        ),
        "input_schema": {
            "type": "object",
            "properties": {"device_name": {"type": "string"}},
            "required": ["device_name"],
        },
    },
    {
        "name": "get_device_parameters",
        "description": (
            "Return the SPICE bin parameters for a device at a specific (W, L): "
            "vth0, u0, vsat, toxe, cgdo, cgso, rdsw, noise, temperature, and "
            "process parameters. Returns null when the geometry is outside the "
            "bin coverage."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "device_name": {"type": "string"},
                "W": {"type": "number", "description": "Channel width in meters"},
                "L": {"type": "number", "description": "Channel length in meters"},
            },
            "required": ["device_name", "W", "L"],
        },
    },
]

_TOOL_NAMES = {spec["name"] for spec in TOOL_SPECS}


class PDKTools:
    def __init__(self, db_path: str = "pdk.db"):
        self.api = PDKRetrieval(db_path)

    def dispatch(self, name: str, **kwargs) -> Any:
        if name not in _TOOL_NAMES:
            raise ValueError(f"Unknown tool: {name}")
        return getattr(self.api, name)(**kwargs)

    def close(self) -> None:
        self.api.close()
