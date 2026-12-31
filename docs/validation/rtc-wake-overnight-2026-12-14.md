# Nightly log and comparison of RTC wakes

## Night of 13 to 14 December: log completed

On the 7.3.7 kernel used during the campaign, the phone was logged on battery between 20 h 32 min 54 s and 6 h 00 min 04 s, Paris time. The displayed capacity went from 77 to 55 %, and the raw MSOC from 196 to 141 over 255; the mirror was consistent at both ends. The status showed `Discharging` at both ends.

Assuming a usable capacity of 2 617 mAh and a linear relationship with MSOC, this represents about 564 mAh and 60 mA over 9 h 27 min. This is an estimate based on the gauge, not a current integration. Ten RTC wakes were logged; the last one was scheduled for 6 h. The log ended normally.

After the end of the log, the phone was plugged back in at 6 h 55: it displayed 53 % and `Charging`. The interval from 6 h until this reconnection is not covered by the log.

The average is below recent observations by about 81–82 mA, but the conditions and temperatures differ: this result demonstrates neither the effect of a fix nor the cost of RTC wakes.

## A/B/A comparison of 13 December: interrupted

The planned trial was to compare a phase with one wake against a phase with wakes every five minutes, then repeat the control. It began at 17 h 08 until 85 %. The first RTC wake took place around 18 h 08, with an MSOC of 218 to 207, i.e. about 113 mAh in one hour according to the same capacity assumption.

The script stopped after this wake: the command intended to hold a ten-second resume window failed. Phases B and A2 did not take place and no per-wake cost can be calculated. The panel was reported as on at the start; its state during the suspension is not established by this single observation. A new attempt with diagnosis of the error must be validated before any conclusion.

## A/B/A comparison of 14 December: completed, non-discriminating result

Three phases of about one hour, with respectively 1, 12 and 1 wakes, gave the raw MSOC deltas 155 → 148, 148 → 142 and 142 → 135. With the assumption of 2 617 mAh, this corresponds to about 72, 62 and 72 mAh per phase. The difference between B and the controls is a single gauge step, i.e. about 10 mAh: no extra cost from the wakes can be discerned. B and A2 begin below the planned comparison range of 60–85 %. The panel was reported as on at the start and at the readings after the wake; these readings do not prove its state during the suspension. The inhibition command had failed on the first attempt because logind was still handling the suspension; a bounded retry made it possible to continue this campaign.

## IRQ diagnosis of 14 December: experimental

An experimental 7.3.7 kernel enables `CONFIG_PM_DEBUG` and `CONFIG_PM_SLEEP_DEBUG`, and exposes `/sys/power/pm_wakeup_irq`. It was booted temporarily; its image and menu are not validated for flashing. The usual RTC loader refuses this kernel fingerprint; the RTC module was loaded with a temporary loader that checks the kernel identity, the module fingerprint and the time.

Between 17 h 01 and 20 h 01, screen confirmed off at the start, six RTC wakes out of six reported the IRQ 299, named `pm8xxx_rtc_alarm` in `/proc/interrupts`. The panel was reported as on after each of the wakes. The battery went from 73 to 64 % and the raw MSOC from 186 to 163, i.e. about 236 mAh or 79 mA on average according to the capacity assumption above. This is not an integrated measurement of the current.

Another observation, after a standby interrupted by USB connection, reported the IRQ 134, named `cc-state-change`. IRQ numbers are specific to this boot and must not be hard-coded. A reading under the Mobian user confirmed access to the interface and to `/proc/interrupts` without privileges on this boot.

Important limitation: the kernel exposes the first IRQ recorded, which does not prove the absence of another simultaneous cause. Wake by Power button and simultaneous events remain to be characterised. There is no validated screen fix and it would be premature to remove its turning on based solely on this value.

## Observation of the resume signal, 15 December

A passive observation, without any change to the screen policy, captured an RTC suspension with the panel off at the start. At the `PrepareForSleep(false)` signal, the observer read the IRQ 299 and the panel was still reported as off; the first `On` state was read about 53 ms after this sample. One additional touch IRQ was counted, with no new contact event or Power press observed in the captured window. These data do not prove that no contact was already active or that no simultaneous cause existed.

A session bus monitor also captured the Phosh signal `WakeUpScreen`. Its timestamp uses a different clock than the panel observer: the capture alone does not demonstrate the exact order or a causality. Both Phosh and the GSD daemon have paths for reactivating the display; no filter was enabled. The temporary observers were stopped.