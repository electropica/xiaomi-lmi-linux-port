# Everyday phone: what still needs to be validated

> **Linux 7.3.7 history**: the checkboxes and results below do not validate Linux 7.4. For the current state, see [Linux 7.4](../kernels/linux-7.4/README.md).

This list concerns the test phone under Linux 7.3.7. A behaviour observed once is not a lasting validation; a checked box means that a specific test is documented, not that the function has been fully made reliable. Tests under the older kernels remain historical.

**Legend:** "no" in the build column means that the test can be attempted with the existing interfaces; a fix may then require a build. A missing result remains unknown.

## Priority 1: being able to rely on the phone

| Status | Function and test | Useful criterion | Build to test | Redo after |
|---|---|---|---|---|
| [ ] | Boot, reboot, shutdown and system selection | Several complete cycles, charge and data preserved, without unusual intervention | No | Kernel, menu, initramfs or partitions |
| [ ] | Charging and display | Plugging in, unplugging and switching between charged/uncharged; consistent state, icon and current | No | Charger driver, DTB, power supply |
| [ ] | Sleep and wake | On battery, wake by Power button and USB, correct time and services available; no lockup over the chosen duration | No if RTC available | Kernel, RTC, charger, screen, modem |
| [ ] | Everyday battery | Discharge over one day and one night, conditions noted; low-battery threshold and behaviour verified under monitoring | No | Gauge, sleep, power supply or services |
| [ ] | Calls and SMS | Incoming/outgoing call, microphone and earpiece on both sides, SMS in both directions, after sleep | To check depending on modem | Modem, audio, SIM, sleep |
| [ ] | Mobile data and emergency | Connection and resumption after sleep; availability of emergency calls to be verified with appropriate means | To check depending on modem | Modem, network, power management |
| [ ] | Wi-Fi and Bluetooth | Connection, holding, disconnect/reconnect and resumption after sleep; Bluetooth headset and microphone | No | Radio drivers, firmware, audio, sleep |
| [ ] | Backup and recovery | Verify a backup and a bootable path back, without erasure during the check | No for checking | Partitioning, menu, updates |

## Priority 2: visible functions and multimedia

| Status | Function and test | Useful criterion | Build to test | Redo after |
|---|---|---|---|---|
| [ ] | Screen and touch | Wake, rotation, brightness and gestures; no lockup or erroneous tap | No | DTB, screen, touch, Phosh |
| [ ] | Drawer and keyboard | Open/close by gesture, scroll then launch the right application; French keyboard, hiding | No | Phosh, keyboard, updates |
| [ ] | Sound and music | Loudspeaker, earpiece, headset and microphone; pause/resume, same track and playlist of several titles | No | Driver, audio profiles, PipeWire |
| [ ] | Rear camera | Preview and repeated photos, closing/reopening and deletion; check saved images and absence of black preview | No | Kernel, libcamera, PipeWire, Snapshot |
| [ ] | Front camera and mechanism | Opening and closing supervised; verify image, retracted position and behaviour when the application closes | Candidate build necessary if features are missing | Drivers, DTB, supervisor, application |
| [ ] | Pop-up safety | First simulate Hall errors and an application out of the phone; verify under supervision the retraction at closing, at sleep and at reboot when a safe shutdown is established | Depending on fix | Any change to engine/Hall/supervisor |
| [ ] | Video and quality | Each option actually offered: record, play back and verify resolution, frame rate and file duration; fallback if frame rate is missing | Candidate application if option is missing | Snapshot, GStreamer, PipeWire, sensor |
| [ ] | Notifications and basic functions | Locking, unlocking, alarm, notifications, time and time zone after sleep/reboot | No | Phosh, RTC, session services |

## Priority 3: endurance over time and reproducibility

| Status | Function and test | Useful criterion | Build to test | Redo after |
|---|---|---|---|---|
| [ ] | Extended stability | Chain together usual uses and several sleeps; note crashes and useful logs | No | Related kernel or service fix |
| [ ] | Storage and USB | Read/write then verify the data, USB transfer and reconnection after sleep | No | UFS, power supply, USB, DTB |
| [ ] | Applications and updates | Installation, removal and update; versions and absence of duplicates verified | No | Repositories, Flatpak, system image |
| [ ] | Build recipe | Identify sources, fixes, config, DTB, firmware, modules, rootfs and packaging tool; reproduce then verify the relevant checksums | Yes, by the operator | Any change of input |
| [ ] | Recovery after failure | Document the menu and a verified way back before a risky test; keep the necessary data | Depending on case | Menu, partitioning, kernel |

For power consumption measurements and experiments already carried out, see the [detailed battery checklist](BATTERIE-CHECKLIST-2026-12-03.md). Tests involving movement or a power modification require a concrete way back and suitable supervision.

For the goals, the pop-up mechanism and recording quality, see the [cameras checklist](CAMERA-CHECKLIST.md).