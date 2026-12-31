# Linux 7.4: test-device checklist

A single observation does not validate an entire feature. Record the configuration and conditions of each new test; completed tests on older kernels do not automatically carry over.

| Status | Area | Observed on 7.4 | Still to check |
|---|---|---|---|
| [ ] | Boot and storage | Mobian boots after an experimental UFS/OPP fix. | Reliable reboot and shutdown; reproducible recipe and modules. |
| [ ] | Suspend and RTC | Alarm observed while awake; a two-minute suspend ended near an alarm. | Identify the wake source, verify RTC wake and extended stability. |
| [ ] | USB wake | Not established. | Wake on connection and display/service recovery. |
| [ ] | Battery | Collector active and viewer launched. | Comparable discharge measurements and supervised low-battery behaviour. |
| [ ] | Wi-Fi | Reconnection observed after reboot. | Connection and recovery after suspend. |
| [ ] | Audio | Two sounds heard after reboot. | Extended playback, calls and resume. |
| [ ] | Rear camera | Preview observed. | Stability, orientation, photos and video. |
| [ ] | Front camera | Preview observed; complete retraction confirmed. | Repeated switching, closure, image and video quality. |
| [ ] | Telephony | Not established in this checkpoint. | Calls, SMS, mobile data and resume. |
| [ ] | Daily use | Not established. | Charging, Bluetooth, reliability and recovery. |

See the [7.4 landing page](README.md) and the [historical kernel index](../README.md).
