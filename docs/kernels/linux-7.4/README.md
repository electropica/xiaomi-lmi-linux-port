# Linux 7.4: current port

The test phone boots Linux 7.4.0 with a DTB inherited from the earlier port. The port remains experimental.

- **Boot and storage:** Mobian booted after an experimental UFS/OPP fix.
- **Wi-Fi:** reconnection after reboot was observed.
- **Audio:** after changes to DSP startup ordering, two sounds were heard after reboot.
- **Cameras:** front and rear previews were observed. Front-module retraction was confirmed visually; stability and video quality remain to be checked.
- **Battery and RTC:** the collector works. Four 30-minute suspend cycles resumed near their alarms, each with an RTC IRQ increment and no reboot; simultaneous wake sources were not excluded.
- **Screen after RTC resume:** an overnight observation showed approximately five minutes awake after resume; the initial screen-on request was not identified. An instrumented settings-daemon package is now installed on the test handset, with rollback packages retained. Sixteen timer-driven cycles observed DPMS Off after about 16–17 seconds. Two later naturally initiated suspends resumed near private RTC alarms, followed by an off request and renewed suspension after about 15 seconds; the collector slept too, so it did not directly observe the physical screen afterwards. Simultaneous wake sources are not excluded. The original prolonged-screen-on issue remains unresolved.
- **USB and display investigation:** after one USB reconnection, a suspend request was refused while a USB guard held a sleep inhibitor, and the display remained on. Human activity was not excluded. DRM atomic-commit `EBUSY` messages were also seen on some resumes that subsequently went back to sleep; their cause and relationship to the original issue remain unproven.
- **Bluetooth:** firmware and the device's existing identity allowed BlueZ to expose the adapter. Discovery, reboot persistence and a power cycle were observed; pairing and audio remain untested.
- **Modem:** the SDX55 binds to MHI but remains in the primary bootloader without a configured firmware image; ModemManager does not see a modem.
- **Outstanding:** USB wake, extended suspend, battery life and daily reliability. A clean incremental build is not a full warning audit.

See the [detailed status](../../status/LINUX-7.4-PORT.md), [7.4 checklist](CHECKLIST.md), and [Bluetooth and modem findings](RADIOS.md). [Older tests](../linux-7.3/README.md) can guide validation but are not proof for 7.4. A complete standalone build recipe has not yet been validated.
