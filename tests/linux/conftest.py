"""The FRDM-IMX93, written and booted: the image from the plan's `frdm` build on its eMMC,
then U-Boot, the kernel and a root shell on the console. Once per test file."""

import pytest


@pytest.fixture(scope="module")
def linux(dut, jigworks, measure):
    dut.flash(jigworks.artifact)  # the recovery driver writes the eMMC
    measure("boot_to_shell", dut.boot_to_shell(), "s", max=120)
    yield dut
    dut.power.off()
