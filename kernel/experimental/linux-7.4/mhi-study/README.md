# SDX55 MHI study patches — Linux 7.4

**Experimental source review only. Do not install or flash these patches.** They do not provide a working modem, a complete standalone build recipe, firmware, EFS data or a boot image. They have not been tested on the phone.

`profil-pci-etude.patch` adds a disabled-by-default study profile selected only for the LMI device tree and the observed modem PCI identity. It retains the generic PCI aliases for other devices. The study profile does not expose EDL, EFS or FIREHOSE channels and suppresses some PCI recovery paths; other PCI and MHI core resets remain possible.

`coeur-mhi-etude.patch` gates the study behavior on that profile's controller name. It accepts a previously observed SBL state, scopes a channel START workaround to the study modem's two Sahara channels, rejects stale SBL observations and may queue a hardware-observed SBL after READY. It does not force M0. The fallback can queue repeated SBL events; existing device creation skips channels already associated with devices, but complete idempotence and error handling are not established. The default Wi-Fi path is intended to retain its prior behavior; this has only been checked with host doubles, not on hardware.

The patches were prepared against a locally ported Linux 7.4 source tree. The following SHA-256 values identify the original files relevant to their application; they are not proof of the identity of the entire source tree:

| Original file | SHA-256 |
| --- | --- |
| `drivers/bus/mhi/host/pci_generic.c` | `29591349d04134d787a66d0154bcc865888f86197dc820f1b2f5741340cc6e4e` |
| `drivers/bus/mhi/host/internal.h` | `420483b10675646d44e1e292740675b142e65e86bfc7ebec6b629d66254231d5` |
| `drivers/bus/mhi/host/pm.c` | `82806bb039b9df3b95246936300babc8c37d7a9e867b74d2055b3e835ad4c0ad` |
| `drivers/bus/mhi/host/main.c` | `149b8c4f03e332e3c88fc69a17e76f272effa3ddac87b37b4518771a4bcdb8a2` |
| `drivers/bus/mhi/host/boot.c` | `45ad7eb553784465a6308cc70d78b107e38a80675298f2c2de5978f3f10beac8` |

The combined MHI subtree compiled in an isolated 7.4 build tree with `W=1` and `-Werror`; host tests exercised the scoped controller and synthetic SBL observations. These checks do not prove DMA safety, concurrent teardown, firmware compatibility or successful modem initialization. An initial full kernel build failed because `W=1` enabled expected ARM64 syscall initializer warnings; the build recipe was adjusted to use standard kernel warnings and `-Werror`, but a complete resumed build has not yet been verified.

The separate Sahara study is adapted from the [GPL-2.0-only Black Shark SDX55M driver](https://github.com/CaullenOmdahl/postmarketos-blackshark-klein/blob/ff7e8cba285816d9f2001e82fbaecabb6f6c3471/pmaports/device/testing/device-blackshark-klein/mhi_sahara_sdx55m.c); it remains incomplete and is not included here. Image IDs 34 and 38, EFS handling, reset paths and MHI lifecycle need further review before any device test. See the [radio status](../../../../docs/kernels/linux-7.4/RADIOS.md).
