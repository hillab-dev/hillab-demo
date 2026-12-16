"""A deliberately flaky test, for the demo: it boots the board, then "waits for a link" that
comes up only about half the time. The plan mutes it (known_issues), so its failures are
recorded and shown as flaky without turning the gate red, until the mute expires."""

import random

import pytest


@pytest.fixture(scope="module")
def booted(dut, jigworks):
    dut.power.cycle()
    dut.flash(jigworks.artifact)
    dut.console.expect("app ready", timeout="10s")
    yield dut
    dut.power.off()


def test_link_comes_up(booted):
    if random.random() < 0.5:
        pytest.fail("link never came up")
