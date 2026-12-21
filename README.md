# HIL Lab demo

One push, every board family on the [HIL Lab](https://github.com/hillab-dev/hillab)
reference bench. GitHub Actions hands the commit to the coordinator; the coordinator builds it
and runs its tests on real boards, then the job passes or fails on the result.

| Board | Built with | Tests |
| --- | --- | --- |
| nRF52840 DK (two), nRF5340 DK, ESP32-C3 | Zephyr | `smoke`; `stability` on the nRF52840s |
| nRF54L15 DK, ESP32-C6 (one of each on a Windows bench host) | Zephyr | `smoke` |
| FRDM-MCXA153 | Zephyr, flashed with pyOCD | `tick` |
| ESP32-C3 | ESP-IDF | `idf-smoke`, `idf-unit` (Unity) |
| FRDM-IMX93 | Yocto (NXP's BSP, via kas) | `ptest`; `linux`, pytest over `dut.shell` |

`link` fails about half the time on purpose. The plan mutes it (`known_issues:`): its failures
are recorded and the run shows it as flaky, but the gate stays green until the mute expires.

The tests are pytest, in `tests/`. HIL Lab provides the board (`dut`), measurements, the
console and the shell as fixtures; see [Writing tests](https://hillab.run/docs/writing-tests/).

The plan is `hillab.yaml`; the workflow is `.github/workflows/hil.yml`.

## Tests that run in CI

`.github/workflows/ci-results.yml` runs host tests of the checksum component (`ci-tests/`) on
three GitHub runners: Linux x64, Linux ARM64 and macOS (Intel, or ARM64 when GitHub has no
Intel runner free). Each job imports its JUnit file into
one run on the coordinator with `hil import junit` (`hil` is an alias for `hillab`), and the
last job closes it. The coordinator keeps their history, flaky tests and case pages beside the
hardware runs. `test_link_to_gateway` fails about one time in seven on purpose:
`ci-tests/known-issues.yaml` mutes it, so its failures are recorded without failing the run,
and re-running the workflow on the same commit shows it as flaky. See
[Bring results from your CI](https://hillab.run/docs/import-results/).
