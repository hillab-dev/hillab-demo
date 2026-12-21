"""CRC-16/CCITT-FALSE: known answers, properties, and one deliberately flaky test."""

import os
import random

import pytest

# (input, expected): the standard check value and a few others
VECTORS = [
    (b"123456789", 0x29B1),
    (b"", 0xFFFF),
    (b"A", 0xB915),
    (b"\x00", 0xE1F0),
]


@pytest.mark.parametrize("data,expected", VECTORS, ids=["check", "empty", "A", "zero-byte"])
def test_known_answers(crc16, data, expected):
    assert crc16(data) == expected


def test_detects_a_flipped_bit(crc16):
    frame = bytearray(b"telemetry:temp=21.5;hum=40")
    good = crc16(bytes(frame))
    for i in range(len(frame) * 8):
        frame[i // 8] ^= 1 << (i % 8)
        assert crc16(bytes(frame)) != good, f"bit {i} went unnoticed"
        frame[i // 8] ^= 1 << (i % 8)


def test_large_buffer(crc16, results_dir):
    data = bytes(range(256)) * 4096  # 1 MiB
    value = crc16(data)
    report = results_dir / "large-buffer.txt"
    report.write_text(f"length {len(data)} bytes\ncrc16 0x{value:04X}\n")
    print(f"[[ATTACHMENT|{report}]]")  # pytest's JUnit convention: the import copies the file
    assert value == crc16(data)


def test_link_to_gateway():
    """Deliberately flaky, like a radio link in a real lab: it fails about one time in seven.
    Re-run the workflow on the same commit and HIL Lab marks it flaky."""
    if os.environ.get("CI_DEMO_FLAKY", "1") == "1" and random.random() < 0.15:
        pytest.fail("gateway didn't answer within 2 s")
