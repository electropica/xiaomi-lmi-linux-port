# Linux 7.4: current port

The test phone boots Linux 7.4.0 with a DTB inherited from the earlier port. The port remains experimental.

- **Boot and storage:** Mobian booted after an experimental UFS/OPP fix.
- **Wi-Fi:** reconnection after reboot was observed.
- **Audio:** after changes to DSP startup ordering, two sounds were heard after reboot.
- **Cameras:** front and rear previews were observed. Front-module retraction was confirmed visually; stability and video quality remain to be checked.
- **Battery and RTC:** the collector works and an RTC alarm was observed while awake. A two-minute suspend ended close to a scheduled alarm, but its wake source was not identified.
- **Outstanding:** USB wake, extended suspend, battery life and daily reliability. A clean incremental build is not a full warning audit.

See the [detailed status](../../status/LINUX-7.4-PORT.md) and [7.4 checklist](CHECKLIST.md). [Older tests](../linux-7.3/README.md) can guide validation but are not proof for 7.4. A complete standalone build recipe has not yet been validated.
