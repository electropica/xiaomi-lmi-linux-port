# Linux 7.4: port status

The POCO F2 Pro boots Linux 7.4.0 with the DTB from the earlier port. UFS storage and the desktop were observed after an experimental OPP probe-deferral fix. This does not validate other configurations or standby power consumption.

Wi-Fi reconnected after the driver was retried once its firmware became available; automatic recovery was then observed after reboot. The battery collector runs and viewer 0.1.14 launches. These observations are not a discharge campaign.

Both camera sensors are detected and front and rear previews have been observed. The supervisor was adapted for 7.4 and its Hall-guard cleanup was checked on the device: the user visually confirmed complete module retraction after closure. Video quality and stability remain unvalidated.

DSP startup and audio ordering were adjusted. After reboot, two test sounds were heard; this does not validate all audio use cases.

The RTC module exposes a clock and an alarm produced an interrupt while the phone was awake. In a subsequent test, the phone suspended for about two minutes and resumed close to the scheduled alarm, but the available log did not identify the wake source. RTC wake from suspend therefore remains unconfirmed.

The inherited DTB produces warnings when decompiled. Full DTB compatibility, video stability, USB wake and extended suspend remain to be checked. Kernel changes and images are experimental; no flashable image is published here.
