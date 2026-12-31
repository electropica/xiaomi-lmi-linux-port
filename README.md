# Mobian on the POCO F2 Pro

This project ports **Mobian and Phosh** to the POCO F2 Pro / Redmi K30 Pro (`lmi`). The test phone boots **Linux 7.4.0**. The port is experimental and is not an installation image for other devices.

## Current status

These observations refer to the test phone running Linux 7.4; see the [7.4 status](docs/kernels/linux-7.4/README.md) for limitations.

| Feature | Observation |
|---|---|
| Display, touch and Wi-Fi | Working on the test phone. |
| Audio | Two test sounds were heard after reboot; other uses remain to be checked. |
| Rear camera | Preview observed; stability remains to be verified. |
| Front camera | Preview and complete module retraction observed; video quality and reliability remain to be verified. |
| Battery and suspend | Battery collection and the viewer work. A two-minute suspend ended close to a scheduled alarm, but the wake source is not confirmed. |
| USB wake | Not yet confirmed on the current configuration. |

These observations do not guarantee operation on every build. The phone has previously frozen during extended suspend; battery protection depends on wakeups and cannot act if the system is locked up.

## Priorities

1. Understand standby battery consumption using comparable measurements.
2. Make camera preview, front-camera retraction and video recording reliable.
3. Investigate freezes and validate RTC and USB wake.
4. Document the sources and changes needed for a reproducible Linux 7.4 build.

## Find your way around

| Topic | Document |
|---|---|
| Current validation tasks | [Linux 7.4 checklist](docs/kernels/linux-7.4/CHECKLIST.md) |
| Current port details | [Linux 7.4 status](docs/status/LINUX-7.4-PORT.md) |
| Work by kernel version | [Kernel index](docs/kernels/README.md) |
| Kernel development | [Kernel directory](kernel/README.md) |
| Build and boot | [Build directory](build/README.md) |
| Applications and services | [Userspace directory](userspace/README.md) |
| Project documentation | [Documentation index](docs/README.md) |

## Earlier kernels

The project moved from **Linux 7.2.12 to 7.3.7 and then 7.4.0**. Earlier results are retained as history and **do not validate the current kernel**. Linux 4.19 work is on the `archive/linux-4.19` branch. Historical documents may still be in French.

Proprietary firmware, generated images and personal data are not published in this repository. See [NOTICE](NOTICE) and [LICENSE](LICENSE).
