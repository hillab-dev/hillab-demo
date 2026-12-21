"""Host tests of the checksum component, the way a team runs its own tests in CI and imports
the results with `hil import junit`. The component is compiled for the host the job runs on."""

import ctypes
import os
import platform
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
COMPONENT = ROOT / "esp-idf" / "components" / "checksum"


@pytest.fixture(scope="session")
def crc16(tmp_path_factory):
    """crc16_ccitt from checksum.c, built as a shared library with the host's C compiler."""
    lib = tmp_path_factory.mktemp("lib") / ("libchecksum.dylib" if platform.system() == "Darwin" else "libchecksum.so")
    cc = os.environ.get("CC", "cc")
    subprocess.run(
        [cc, "-shared", "-fPIC", "-O2", "-I", str(COMPONENT / "include"), str(COMPONENT / "checksum.c"), "-o", str(lib)],
        check=True,
    )
    fn = ctypes.CDLL(str(lib)).crc16_ccitt
    fn.argtypes = [ctypes.c_char_p, ctypes.c_size_t]
    fn.restype = ctypes.c_uint16
    return lambda data: fn(data, len(data))


@pytest.fixture
def results_dir():
    """Files a test attaches go here, beside the JUnit file, so the import can pick them up."""
    d = ROOT / "results" / "files"
    d.mkdir(parents=True, exist_ok=True)
    return d
