# pdksearcher

Query a PDK as a SQLite database. Built and validated against sky130;
other BSIM4 open PDKs should work with minor adjustments to the inventory
walker and name decoder.

## Build

```bash
git clone https://github.com/datavorous/pdksearcher.git
cd pdksearcher
pip install -e .
pdksearcher-build <pdk-root> pdk.db
```

`<pdk-root>` is a directory containing `cells/<device>/<device>.pm3.spice`
model files. For sky130, clone
[skywater-pdk-libs-sky130_fd_pr](https://github.com/google/skywater-pdk-libs-sky130_fd_pr)
and pass its path.

## API

```python
from pdksearcher import PDKRetrieval

db = PDKRetrieval("pdk.db")

db.list_devices(device_type="NMOS", supply_voltage=1.8)
# ['sky130_fd_pr__nfet_01v8', 'sky130_fd_pr__nfet_01v8_lvt']

db.get_device_parameters("sky130_fd_pr__nfet_01v8", W=2e-6, L=150e-9)
# {'vth0': 0.45777, 'u0': 0.030197, 'toxe': 4.148e-9, 'cgdo': 2.54e-10, ...}
# or None if the geometry is outside any bin

db.find_devices(device_type="NMOS", supply_voltage=1.8, L=150e-9)
# [{'device_name': ..., 'vth0_at_L': 0.27009, ...}, ...] sorted by |Vth|

db.compare_devices(
    ["sky130_fd_pr__nfet_01v8", "sky130_fd_pr__nfet_01v8_lvt"],
    W=1e-6, L=150e-9,
)

db.get_geometry_limits("sky130_fd_pr__nfet_01v8")
# {'L_min': 1.45e-7, 'L_max': 2.0005e-5, 'W_min': 3.59e-7, 'W_max': 7.005e-6, 'bins': 63}
```

All widths and lengths are in meters. Illegal geometries return `None`.

## Tool-use

```python
from pdksearcher.tools import TOOL_SPECS, PDKTools

tools = PDKTools("pdk.db")
result = tools.dispatch("get_device_parameters",
                       device_name="sky130_fd_pr__nfet_01v8",
                       W=2e-6, L=150e-9)
```

`TOOL_SPECS` is the JSON-schema list to register with the Anthropic API.

## Tests

```bash
python demo.py
python tests/test_list_devices.py
python tests/test_find_devices.py
python tests/test_get_device_parameters.py
python tests/test_compare_devices.py
python tests/test_get_geometry_limits.py
```