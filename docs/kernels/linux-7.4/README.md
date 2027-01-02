# Linux 7.4: current port

The test phone boots Linux 7.4.0 with a DTB inherited from the earlier port. The port remains experimental.

- **Boot and storage:** Mobian booted after an experimental UFS/OPP fix.
- **Wi-Fi:** reconnection after reboot was observed.
- **Audio:** after changes to DSP startup ordering, two sounds were heard after reboot.
- **Cameras:** front and rear previews were observed. Front-module retraction was confirmed visually; stability and video quality remain to be checked.
- **Battery and RTC:** the collector works. Four 30-minute suspend cycles resumed near their alarms, each with an RTC IRQ increment and no reboot; simultaneous wake sources were not excluded.
- **Screen after RTC resume:** in one overnight observation the device stayed awake for about five minutes after a resume; the initial screen-on request was not identified. On three later resumes the display switched off after approximately 16–17 seconds. An instrumented settings-daemon candidate is under development; its full ARM64 build and tests are not yet qualified or installed.
- **Bluetooth:** firmware and the device's existing identity allowed BlueZ to expose the adapter. Discovery, reboot persistence and a power cycle were observed; pairing and audio remain untested.
- **Modem:** the SDX55 binds to MHI but remains in the primary bootloader without a configured firmware image; ModemManager does not see a modem.
- **Outstanding:** USB wake, extended suspend, battery life and daily reliability. A clean incremental build is not a full warning audit.

See the [detailed status](../../status/LINUX-7.4-PORT.md), [7.4 checklist](CHECKLIST.md), and [Bluetooth and modem findings](RADIOS.md). [Older tests](../linux-7.3/README.md) can guide validation but are not proof for 7.4. A complete standalone build recipe has not yet been validated.
