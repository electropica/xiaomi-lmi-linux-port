# Fuel-gauge learned capacity: review material

**Do not install, apply, flash or treat this as a build recipe.** This is an uncompiled, untested proposal for review, not a working `charge_counter` implementation. It does not improve battery consumption by itself.

The reference 7.3.7 handset does not expose `charge_counter` or a learned `charge_full`. The archived Android device tree associates its Gen4 fuel gauge with PM8150 SDAM; the running Mobian device tree did not expose a matching node when inspected. The 7.3 kernel contains an SDAM module, but provider presence and a valid learned value on the running device remain unverified.

Files in this directory:

- `sdam-gauge-proposal.dts`: review-only overlay using target paths from an observed live tree. Its merged copy was checked offline for phandle consistency; it was not installed. Bootloader changes mean the live FDT and input DTB hashes differ. This is not a validated boot artifact.
- `sdam-readonly-proposal.patch`: omits the SDAM write callback when the node has `read-only`. The generic NVMEM `read-only` property alone is not an absolute protection against all privileged kernel paths. Review this patch and its impact before building.
- `fg-learned-capacity-proposal.patch`: optional, read-only `CHARGE_FULL` access through `fg_sdam`; missing, erased, unavailable or short reads return `-ENODATA`, which the power-supply uevent path skips. An earlier review version could return `-EPROBE_DEFER` and abort battery uevents; do not use that version. This draft uses a mutex-protected, on-demand one-hour success cache and one-minute failure retry window, timed with boottime including suspend; it schedules no periodic wakeup. Values can be stale for up to an hour, and timing, concurrency and hardware effects still need kernel validation. It does not read or implement `CHARGE_COUNTER`.
- `gauge-counter-conversion.py`: offline model of the archived Android Gen4 signed conversion, partition offsets and synthetic SDAM decoding. Run `python3 gauge-counter-conversion.py --test`; these tests do not exercise a kernel or hardware.
- `test-fg-learned-helper.py`: extracts the proposed C helper from the patch and compiles only that helper against mocked interfaces. It covers a missing property, wrong generation, absent provider, failed or short reads, empty or erased data, caching, refresh and reference release. It is not a kernel build or a kernel integration test.

Both patches passed `patch --dry-run` against the local 7.3 source snapshot. The checked SHA-256 values were `a684073c3d139e6a22fc5be1e1530f1c774dc6d2546a30594ec50c9a1f75eebb` for `drivers/nvmem/qcom-spmi-sdam.c` and `d6f8516bac58ca9b5530f0d72c5fff09b04075f4e3cf93bba0a7aad3877b30be` for `drivers/power/supply/qcom_fg.c`. These identities do not by themselves prove the complete source provenance of the running image.

Before device testing, review the actual PMIC revision, SDAM range, module ABI, device-tree and supplier identity, actual write protection, suspend implications, error paths and the learned value against an Android reference. The Gen4 counter is a separate task: the existing Mobian SRAM helper is initialized only for `qcom,pmi8994-fg`, not PM8150B. The Android Gen4 path uses two-byte words, DMA arbitration and a revision-specific workaround. Do not call the old helper or perform raw register access as a shortcut.

The vendor address mapping and capacity decoding are based on the archived [LineageOS fuel-gauge source](https://github.com/LineageOS/android_kernel_xiaomi_sm8250/blob/71b13e62f057a649b77fe4062feb73ee72ad609c/drivers/power/supply/qcom/qpnp-fg-gen4.c); it is evidence for that source revision, not proof of the active hardware state.
