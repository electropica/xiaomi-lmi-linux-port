# Linux 7.3 handset checkpoint

The experimental Linux 7.3.7 menu has been installed persistently on the test device. Its source provenance and build inputs are not yet a complete, independently reproducible recipe; do not treat these patches or the image as a general release.

**Quick read:** the display, touchscreen, Wi-Fi and sound worked; the rear camera remains intermittent. The front camera and its mechanism were tried under supervision with a recognizable image. RTC standby works during tests, but an earlier prolonged hang is unexplained. See [the home page](../../README.md) and the [battery checklist](BATTERIE-CHECKLIST-2026-12-03.md) for recent results; the details below correspond to the initial observations of this document.

## Recent standby results

Over the course of the day on 7 December, the displayed level went from 77 to 59 % between 6 h 54 and 16 h 56. The MSOC change corresponds to roughly **49 estimated mA**, with an assumed learned capacity of 2 617 mAh. An earlier 7.2 baseline over 11 h 26 gave about **106 estimated mA**. Both values come from the gauge: they show an observed drop, without by themselves identifying the modification responsible.

Twelve successful suspensions were counted between the short test and the return, with no failure at the counter. During the previous night, a manual wake caused a shutdown wrongly requested by the safety guard; the script of the day then stopped normally on returning. The 10 % threshold is only checked at RTC wakes and does not protect against a hang. [Details and comparisons](BATTERIE-CHECKLIST-2026-12-03.md).

## Observed on the device

- The display, touchscreen and Wi-Fi work. Touch required both the board GPI execution-environment offset and the previously used lmi-specific touchscreen power sequence and contact handling. The Wi-Fi reprobe helper was adjusted for 7.3.7.
- Speaker playback worked during the test. The audio startup helper was adjusted for 7.3.7; further playback validation remains necessary.
- Rear camera produced a preview and photos. Preview sometimes goes black after closing the application or deleting photos; restarting PipeWire has restored it temporarily. Some saved photos have displaced and rotated image sections. Causes are unconfirmed.
- The RTC module loaded after system-time synchronization. A supervised 15-minute sleep and several 3- and 5-minute RTC cycles completed. These observations do not prove unattended reliability.

## Battery and reliability — initial observations

The daytime baseline ended prematurely: the last complete observation was at 11:39, after a successful RTC wake, with the displayed battery at 81%. The phone was later unresponsive and the battery was around 21% after restart. The exact failure point and cause remain unknown; no useful persistent crash trace was available. A software threshold cannot protect the battery while the system is locked. Do not rely on an unattended campaign until the failure and recovery strategy are understood.

On one 85% to 81% segment, the raw gauge delta corresponds to roughly 92 mA using a 2617 mAh learned capacity; an earlier 7.2 baseline was about 102 mA. The small difference is not conclusive given gauge quantization and differing conditions.

The patches in `kernel/experimental/linux7/patches/linux737/` document the touchscreen-related source changes. The device tree, remaining patches, build environment, firmware and boot packaging must be independently identified and verified before claiming a reproducible build. Hardware testing and recovery planning remain essential.