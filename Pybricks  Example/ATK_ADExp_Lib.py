# ATK AD Sensor Expander library for Pybricks (EV3 / SPIKE)
# Author : Anthony Hsu
# Date   : 2026.11.24, firmware >= 100
#
# 4 analog inputs IO1..IO4, value 0..255 (0..VDD; SPIKE 3.3 V, EV3 5 V).
# Multitask: detected automatically. Inside run_task(), every read function
# returns an awaitable, so use `await`. Outside, it returns the value directly.

# !! Upload this file into your Pybricks editor !!

try:
    from pybricks.iodevices import PUPDevice as _LUMP
except ImportError:
    from pybricks.iodevices import LUMPDevice as _LUMP   # EV3
from pybricks.parameters import Port

_SIGNATURE = 0x414E   # "AN"
_MODE_IO = 9          # IO1, IO2, IO3, IO4, 0, 0, 0
_MODE_ID = 8          # FIRMWARE, status, 0, "AN"

THRESHOLD = 128       # digital: value >= THRESHOLD -> 1

_ALL_PORTS = []
for _p in ('A', 'B', 'C', 'D', 'E', 'F', 'S1', 'S2', 'S3', 'S4'):
    try:
        _ALL_PORTS.append(getattr(Port, _p))
    except AttributeError:
        pass

_ERR_ASYNC = ("ATK AD Sensor Expander not found at startup. Connect it before running "
              "the program, or create AtkADExp() before run_task().")


def _is_board(dev):
    """True / False, or None if it can't be verified (inside run_task())."""
    try:
        if dev.info().get('id') != 61:
            return False
        v = dev.read(_MODE_ID)
        if not isinstance(v, tuple):
            return None
        return (v[3] & 0xFFFF) == _SIGNATURE
    except Exception:
        return False


def _find(port=None):
    unverified = False
    for p in ([port] if port is not None else _ALL_PORTS):
        try:
            dev = _LUMP(p)
        except Exception:
            continue
        ok = _is_board(dev)
        if ok:
            return dev
        if ok is None:
            unverified = True
    if unverified:
        # A real SPIKE Color Sensor has the same type ID: refuse to guess
        raise RuntimeError(_ERR_ASYNC)
    raise RuntimeError("No ATK Analog board found")


# Scan at import time (for Blockly, before run_task)
try:
    _scanned = _find()
except Exception:
    _scanned = None


async def _await(r, fn):
    return fn(await r)


class AtkADExp:
    def __init__(self, port=None):
        """
        Initialize the ATK AD Sensor Expander.

        Args:
            port: Target port, e.g. Port.A or Port.S1. None for auto-search.
        """
        if port is None and _scanned is not None:
            self._dev = _scanned
        else:
            self._dev = _find(port)

    def _get(self, mode, fn):
        r = self._dev.read(mode)
        if isinstance(r, tuple):
            return fn(r)          # normal program: value
        return _await(r, fn)      # inside run_task(): awaitable

    def read(self):
        """
        Read all 4 inputs in one transaction.

        Returns:
            Tuple (IO1, IO2, IO3, IO4), each 0..255.

        Note:
            In multitask: data = await board.read()
        """
        return self._get(_MODE_IO, lambda v: (v[0], v[1], v[2], v[3]))

    def analog(self, n):
        """
        Read one input.

        Args:
            n: 1..4 (IO1..IO4).

        Returns:
            0..255.
        """
        i = n - 1
        return self._get(_MODE_IO, lambda v: v[i])

    def percent(self, n):
        """Read one input as 0..100."""
        i = n - 1
        return self._get(_MODE_IO, lambda v: v[i] * 100 // 255)

    def digital(self, n, threshold=THRESHOLD):
        """
        Read one input as digital.

        Args:
            n: 1..4 (IO1..IO4).
            threshold: 0..255, value >= threshold returns 1. Default 128 (VDD / 2).

        Returns:
            0 or 1.
        """
        i = n - 1
        return self._get(_MODE_IO, lambda v: 1 if v[i] >= threshold else 0)

    def firmware(self):
        """
        Read the board firmware version, e.g. 100 for v1.0.0.

        Note:
            Switches the sensor to mode 8. Don't call it every loop.
        """
        return self._get(_MODE_ID, lambda v: v[0])


# ---------- Flat functions for Blockly ----------
# No arguments, so they work as plain imported-function blocks.
# Inside run_task() they return an awaitable, otherwise the value.

_board = None


async def _noop():
    pass


def an_init():
    global _board
    _board = AtkADExp()
    return _noop()


def _b():
    if _board is None:
        raise RuntimeError("Call an_init() first")
    return _board


def an_io1():
    return _b().analog(1)


def an_io2():
    return _b().analog(2)


def an_io3():
    return _b().analog(3)


def an_io4():
    return _b().analog(4)


def an_d1():
    return _b().digital(1)


def an_d2():
    return _b().digital(2)


def an_d3():
    return _b().digital(3)


def an_d4():
    return _b().digital(4)


def an_firmware():
    return _b().firmware()
