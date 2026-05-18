"""Parse one sky130 SPICE model file into a list of bin records.

Each `.model … nmos|pmos` starts a new bin. Parameter values wrapped in
`{ … }` are BSIM nominal-plus-variation expressions like
`{0.49439 + …_diff_0 + …}`; the leading numeric literal is the nominal,
and the trailing `_diff` / `_slope` terms are zero outside Monte Carlo.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Iterable

PARAMS_OF_INTEREST = {
    "lmin",
    "lmax",
    "wmin",
    "wmax",
    "vth0",
    "u0",
    "vsat",
    "toxe",
    "cgdo",
    "cgso",
    "rdsw",
    "noia",
    "noib",
    "af",
    "ef",
    "kf",
    "tnom",
    "kt1",
    "ute",
    "nfactor",
    "voff",
    "lint",
    "wint",
}

_MODEL_RE = re.compile(r"^\s*\.model\s+(\S+)\s+(nmos|pmos)\b", re.IGNORECASE)
_ENDS_RE = re.compile(r"^\s*\.ends\b", re.IGNORECASE)

_NUMBER_RE = re.compile(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")

_KV_RE = re.compile(
    r"""
    (?P<name>[A-Za-z_][A-Za-z0-9_]*)
    \s*=\s*
    (?P<value>
        \{[^{}]*\}
      | [^=\s]+
    )
    """,
    re.VERBOSE,
)


def _nominal(value: str) -> float | None:
    inner = value[1:-1] if value.startswith("{") and value.endswith("}") else value
    m = _NUMBER_RE.search(inner)
    return float(m.group(0)) if m else None


def _iter_model_blocks(lines: Iterable[str]):
    current: dict | None = None
    for raw in lines:
        stripped = raw.lstrip().rstrip("\n")
        if not stripped or stripped.startswith("*"):
            continue
        if _ENDS_RE.match(stripped):
            if current is not None:
                yield current["name"], current["polarity"], current["body"]
                current = None
            continue
        m = _MODEL_RE.match(stripped)
        if m:
            if current is not None:
                yield current["name"], current["polarity"], current["body"]
            current = {
                "name": m.group(1),
                "polarity": m.group(2).lower(),
                "body": [],
            }
            continue
        if current is None:
            continue
        if stripped.startswith("+"):
            stripped = stripped[1:]
        current["body"].append(stripped)
    if current is not None:
        yield current["name"], current["polarity"], current["body"]


def _bin_index_from_model_name(model_name: str) -> int | None:
    if "." not in model_name:
        return None
    tail = model_name.rsplit(".", 1)[1]
    try:
        return int(tail)
    except ValueError:
        return None


def parse_spice_file(path: str | Path, device_name: str) -> list[dict]:
    """Return one record per `.model` bin found in the file."""
    text = Path(path).read_text()
    records: list[dict] = []
    for model_name, polarity, body in _iter_model_blocks(text.splitlines()):
        joined = " ".join(body)
        record: dict = {
            "device": device_name,
            "polarity": polarity,
            "model": model_name,
            "bin": _bin_index_from_model_name(model_name),
        }
        for kv in _KV_RE.finditer(joined):
            name = kv.group("name").lower()
            if name not in PARAMS_OF_INTEREST:
                continue
            val = _nominal(kv.group("value"))
            if val is not None:
                record[name] = val
        records.append(record)
    return records
