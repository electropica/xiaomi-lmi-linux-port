# Mobian on the POCO F2 Pro

**A modern Linux phone, built in the open.** This project brings Mobian, Phosh and Linux 7 to the Xiaomi Redmi K30 Pro / POCO F2 Pro (`lmi`), powered by the Qualcomm Snapdragon 865 and Adreno 650.

From early boot experiments to an interactive mobile desktop, each improvement is built, tested on the phone and documented here. The project is actively developed, with ongoing work on power management, hardware support and a cleaner, easier-to-maintain system.

## Start here: current work

The main investigation is standby battery drain. See the [complete battery test checklist](docs/status/BATTERIE-CHECKLIST-2026-12-03.md) for tests performed, results, build requirements and when a test should be repeated.

**Kernel transition:** the test phone has moved from Linux 7.2.12 to 7.3.7. Results obtained on earlier kernels are historical: they do not validate the current kernel and affected functionality must be rechecked on 7.3. The records remain available for comparison and for avoiding unnecessary duplicate investigations.

| Area | What we know / what is being tested | Where to look |
| --- | --- | --- |
| Standby battery | Recent Linux 7.3 observations are around 49–67 mA estimated, compared with about 106 mA in a longer Linux 7.2 observation. The cause of the improvement remains under investigation. | [Battery test checklist](docs/status/BATTERIE-CHECKLIST-2026-12-03.md) |
| Suspend and wake | `s2idle` and scheduled RTC wakes have been exercised; USB wake and the hardware's actual low-power state require separate validation. | [Device status](docs/status/MOBIAN-2026-12-02.md) |
| Rear camera and audio | Both have worked on the handset; intermittent camera preview and playback issues have also been observed. | [Device status](docs/status/MOBIAN-2026-12-02.md) and [validation records](docs/validation/) |
| Front camera | An experimental Linux 7.3 boot produced a recognizable front-camera image and a supervised pop-up cycle; automatic motor control and image quality remain under development. | [Front-camera checkpoint](docs/validation/lmi-front-camera-motor-image-2026-12-06.md) |
| Builds and recovery | Linux 7.3.7 runs on the test phone. The full source-to-image recipe still needs independent verification; older 7.2 recipes are historical, not instructions for rebuilding the current kernel. | [Linux 7.3 handset checkpoint](docs/status/LINUX-7.3-HANDSET.md) and [boot menu](build/boot-menu/permanent/README.md) |

Looking for something specific? Start with the checklist for **what has been tested and what remains**, the device status for **observed hardware behavior**, or the build status for **which artifacts are ready and their limitations**. Dated validation records contain the detailed evidence.

## The phone today

The latest clean Mobian installation uses a larger dedicated partition and a
rebuilt persistent boot menu. Its rear-camera preview and Wi-Fi have been
confirmed on the phone; recent desktop improvements continue to be tested.


The Linux 7 port boots Mobian from a persistent menu and runs a personalized Phosh desktop. Recent handset tests have demonstrated:

- **A touch-friendly desktop:** display, touchscreen, unlock, application drawer and GPU rendering. The drawer's downward-close gesture is currently unreliable; its back button works.
- **A tailored home screen:** favorites, drawer scrolling, search and the requested 300% display scale.
- **Rear camera and flashlight:** rear-camera preview and flashlight control have been demonstrated; camera preview and photos are currently intermittent.
- **Sound and media:** speaker playback and consecutive tracks have been demonstrated, with an intermittent playback failure still being investigated.
- **Connectivity and power:** Wi-Fi and USB networking, battery reporting, charging, `s2idle` suspend and repeated RTC-timed wakes. USB reconnection woke a temporary boot of the kernel now installed; the RTC module loads after time synchronization. See the [device status](docs/status/MOBIAN-2026-12-02.md) for validation limits.
- **Recovery choices:** a boot menu with Android/LineageOS and recovery paths alongside Mobian.

These are results observed during development, not a guarantee that every mode works on every build. The [current build status](docs/status/CURRENT-BUILD.md) and dated [validation records](docs/validation/) provide the details.

## What we're building next

Current work focuses on reducing standby drain, improving charging and wake-up behavior, advancing modem and GPS support, and bringing the pop-up front camera to Linux 7. An experimental [clean Mobian 7 root filesystem](userspace/mobian-clean-linux7/README.md) has also been built and checked off-device to make future updates and maintenance easier.

An [overnight comparison](docs/validation/lmi-sleep-radio-comparison-2026-11-28.md) found an unexpected discharge increase with both radio changes active; its cause remains unconfirmed. The [reconstructed-kernel recipe](kernel/experimental/linux7/reconstruction-20261127/README.md) records camera, charging and audio changes along with the source-provenance limits.

## Explore the project

| Start here | What's inside |
| --- | --- |
| [Linux 7 development](kernel/experimental/linux7/README.md) | Kernel configuration, patches and hardware bring-up. |
| [Mobian status](docs/status/MOBIAN-STATUS.md) | Recent milestones and device observations. |
| [Battery test checklist](docs/status/BATTERIE-CHECKLIST-2026-12-03.md) | Completed and repeated tests, open hypotheses, observed gains and build requirements. |
| [Build status](docs/status/CURRENT-BUILD.md) | Build identities, status and validation context. |
| [Boot menu](build/boot-menu/permanent/README.md) | Permanent menu workflow and recovery context. |
| [Clean Mobian 7 recipe](userspace/mobian-clean-linux7/README.md) | Experimental userspace recipe and image checks. |
| [Architecture](docs/architecture/ARCHITECTURE.md) | How the project fits together. |

`main` follows Linux 7 development. Earlier Linux 4.19 work is retained on `archive/linux-4.19`. Proprietary firmware, generated images, personal data and credentials are kept outside the public repository. See [NOTICE](NOTICE) and [LICENSE](LICENSE) for project and licensing information.
