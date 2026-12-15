# ATK A/D Sensor Expander for SPIKE/EV3
<img width="100%" alt="image" src="https://github.com/user-attachments/assets/a9f351d6-0000-488c-a9f1-5365446f67bd" />

**Four-Channel Analog Sensor Expansion Module — Technical Data Manual**

| Item | Content |
|---|---|
| Manufacturer | AntonTek |
| Document Version | 1.2 (2026-11-29) |
| Applicable Firmware | v1.0.0 (100) and above |
| Supported Platforms | LEGO® SPIKE™ Prime / Robot Inventor Hub, MINDSTORMS® EV3 |
| Supported Software | Pybricks (Python / Blocks), SPIKE™ App 3 (Python / Word Blocks) |

---

## 1. Overview

The ATK A/D Sensor Expander provides four analog inputs (IO1–IO4), converting the voltage from external analog sensors into 8-bit values for the Hub to read. The module connects via the LPF2 / LUMP protocol and presents itself to the Hub as a SPIKE™ Color Sensor-compatible device.

## 2. Specifications

| Parameter | Specification |
|---|---|
| Input Channels | 4 (IO1–IO4) |
| Resolution / Value Range | 8 bit / 0–255 |
| Input Voltage Range | 0 V – VDD (SPIKE 3.3 V; EV3 5 V) |
| Current | Approx. 100mA |
| Default Digital Threshold | 128 (approx. VDD / 2) |
| Device Type ID / Signature | 61 / `0x414E` (`"AN"`) |
| Data Modes | Mode 9: `IO1–IO4`; Mode 8: `FW, STATUS, 0, SIGNATURE` |

## 3. Included Files

| File | Description |
|---|---|
| `ATK_ADExp_Lib.py` | Pybricks library |
| `ATK_ADExp_Ex_Python.py` / `_Multitask.py` | Pybricks Python examples (standard / multitask) |
| `ATK_ADExp_Ex_Block.py` / `_Multitask.py` | Pybricks Blocks examples (standard / multitask) |
| `ATK_ADExp_SpikeApp_Block.llsp3` | SPIKE App 3 Word Blocks example |
| `ATK_ADExp_SpikeApp_Python.llsp3` | SPIKE App 3 Python example |

---

## Part 1　Pybricks

## 4. Usage

1. Upload `ATK_ADExp_Lib.py` in the Pybricks editor (the filename must not be changed).
2. Connect the module before running the program; the library automatically searches for the port when loaded.
3. **Multitask mode**: The library automatically detects the execution environment. Reading functions called inside `run_task()` must be preceded by `await`; objects must be created before `run_task()`.

## 5. API Reference

### 5.1 Class `AtkADExp(port=None)`

When `port` is `None`, the port is searched automatically.

| Method | Return Value | Description |
|---|---|---|
| `read()` | `(IO1, IO2, IO3, IO4)` | Read all four channels at once (recommended) |
| `analog(n)` | 0–255 | Read channel `n` (1–4) |
| `percent(n)` | 0–100 | Read channel `n` as a percentage |
| `digital(n, threshold=128)` | 0 / 1 | 1 when the value ≥ threshold |
| `firmware()` | `int` | Firmware version code (uses Mode 8; do not call in a loop) |

### 5.2 Blocks Functions

| Function | Description |
|---|---|
| `an_init()` | Initialization; must be called first |
| `an_io1()` – `an_io4()` | Analog values 0–255 |
| `an_d1()` – `an_d4()` | Digital values 0 / 1 (threshold 128) |
| `an_firmware()` | Firmware version code |

## 6. Examples

**Python standard mode** (`ATK_ADExp_Ex_Python.py`)

```python
from ATK_ADExp_Lib import *
from pybricks.tools import wait

board = AtkADExp()

while True:
    io1, io2, io3, io4 = board.read()
    print(io1, io2, io3, io4, "D1:", board.digital(1))
    wait(100)
```

**Python multitask mode** (`ATK_ADExp_Ex_Python_Multitask.py`): one task reads, another task outputs.

```python
board = AtkADExp()
data = (0, 0, 0, 0)

async def read_task():
    global data
    while True:
        data = await board.read()
        await wait(10)

async def print_task():
    while True:
        print(data)
        await wait(100)

run_task(multitask(read_task(), print_task()))
```

**Blocks examples** (`ATK_ADExp_Ex_Block.py` / `_Multitask.py`): open in Pybricks to display as blocks. In standard mode, `an_io1`–`an_io4` are output every 100 ms after `an_init`; in multitask mode, `task_SensorRead` stores the readings in `d_io1`–`d_io4`, and `task_Print` outputs them.

<img width="100%" alt="image" src="https://github.com/user-attachments/assets/09d797ba-fe48-4876-826e-7ff3d7230e41" />


## 7. Direct Access (Without the Library)

Without importing the library, you can directly use `PUPDevice` (`LUMPDevice` on EV3) to read Mode 9. Indices 0–3 correspond to IO1–IO4.

```python
from pybricks.iodevices import PUPDevice
from pybricks.parameters import Port
from pybricks.tools import wait

dev = PUPDevice(Port.A)

while True:
    v = dev.read(9)              # Inside a multitask: v = await dev.read(9)
    print(v[0], v[1], v[2], v[3])
    wait(100)
```

The port must be specified manually. `PUPDevice` must be created before `run_task()`.

## 8. Troubleshooting

| Error Message | Solution |
|---|---|
| `No ATK Analog board found` | Check the wiring; connect the module before running |
| `...not found at startup...` | Create the object or call `an_init()` before `run_task()` |
| `Call an_init() first` | Blocks programs must call `an_init()` first |

---

## Part 2　SPIKE App 3

## 9. Data Mapping

The module is recognized as a "Color Sensor"; no library installation is required.

| Channel | Word Blocks | Python |
|---|---|---|
| IO1 | Color | `color_sensor.color(port.A)` |
| IO2 | Reflected Light | `color_sensor.reflection(port.A)` |
| IO3 | Raw Red Value ÷ 256, rounded down | `math.floor(color_sensor.rgbi(port.A)[0] / 256)` |
| IO4 | Remainder of Raw Red Value ÷ 256 | `color_sensor.rgbi(port.A)[0] % 256` |

The "Raw Color" block requires adding the **More Sensors** extension first. The example program labels the values as percentages (0–100).

## 10. Examples

**Word Blocks** (`ATK_ADExp_SpikeApp_Block.llsp3`)

```
When program starts
Forever
    Set IO_1 to [A Color]
    Set IO_2 to [A Reflected Light]
    Set IO_3 to [Round Down ([A Raw Red Value] ÷ 256)]
    Set IO_4 to [Remainder of ([A Raw Red Value] ÷ 256)]
```

**Python** (`ATK_ADExp_SpikeApp_Python.llsp3`)

```python
from hub import port
import runloop
import math
import color_sensor

async def main():
    while True:
        IO_2 = color_sensor.reflection(port.A)
        IO_1 = color_sensor.color(port.A)
        IO_3 = math.floor(color_sensor.rgbi(port.A)[0] / 256)
        IO_4 = color_sensor.rgbi(port.A)[0] % 256

        print("IO 1-4 (%): ", IO_1, IO_2, IO_3, IO_4, sep=" ")
        await runloop.sleep_ms(100)

runloop.run(main())
```

---

## Revision History

| Version | Date | Description |
|---|---|---|
| 1.0 | 2026-11-24 | Initial release |
| 1.1 | 2026-11-29 | Added "Direct Access" section |
| 1.2 | 2026-11-29 | Content streamlined |
