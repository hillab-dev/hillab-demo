"""The running system, checked over dut.shell: SSH to the board when its station has a link,
its console otherwise. Jigworks chooses; the test reads the same either way."""

import uuid


def test_kernel_is_the_bsp_one(linux, measure):
    release = linux.shell.run_ok("uname -r").strip()
    assert "imx" in release, release  # NXP's linux-imx, not a generic kernel
    rc, out = linux.shell.run("cat /proc/device-tree/model")
    assert rc == 0 and "FRDM" in out.upper(), out


def test_ssh_server_is_running(linux):
    rc, out = linux.shell.run("pidof dropbear")
    assert rc == 0 and out.strip(), "dropbear isn't running"


def test_a_file_survives_the_round_trip(linux, tmp_path):
    token = uuid.uuid4().hex
    local = tmp_path / "note.txt"
    local.write_text(token + "\n")
    linux.shell.put(local, "/tmp/jigworks-note.txt")
    assert linux.shell.get("/tmp/jigworks-note.txt").decode().strip() == token
    rc, _ = linux.shell.run("sync && rm /tmp/jigworks-note.txt")
    assert rc == 0


def test_free_memory(linux, measure):
    kb = int(linux.shell.run_ok("awk '/MemAvailable/ {print $2}' /proc/meminfo"))
    measure("mem_available", kb * 1024, "B", min=256 * 1024 * 1024)
