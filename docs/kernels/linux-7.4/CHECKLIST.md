# Linux 7.4: test-device checklist

A single observation does not validate an entire feature. Record the configuration and conditions of each new test; completed tests on older kernels do not automatically carry over.

| Status | Area | Observed on 7.4 | Still to check |
|---|---|---|---|
| [ ] | Boot and storage | Mobian boots after an experimental UFS/OPP fix. | Reliable reboot and shutdown; reproducible recipe and modules. |
| [ ] | Suspend and RTC | Four 30-minute suspend cycles resumed near their alarms; each increased the RTC IRQ counter by one, without reboot. | Extended stability and other wake sources; an IRQ increment does not exclude simultaneous events. |
| [ ] | Screen after resume | Instrumented GSD installed on the test handset. Sixteen timer-driven resumes recorded DPMS Off after about 16–17 seconds; two natural-suspend cycles subsequently requested screen off and returned to sleep after about 15 seconds. The original five-minute incident was not reproduced. | Capture an abnormal resume and correlate GSD timer, inhibitors, display and suspend. A sleeping collector cannot observe physical screen state; RTC IRQ changes do not exclude simultaneous wake sources. |
| [ ] | USB wake | Not established. | Wake on connection and display/service recovery. |
| [ ] | Battery | Collector active and viewer launched. | Comparable discharge measurements and supervised low-battery behaviour. |
| [ ] | Wi-Fi | Reconnection observed after reboot. | Connection and recovery after suspend. |
| [ ] | Audio | Two sounds heard after reboot. | Extended playback, calls and resume. |
| [ ] | Rear camera | Preview observed. | Stability, orientation, photos and video. |
| [ ] | Front camera | Preview observed; complete retraction confirmed. | Repeated switching, closure, image and video quality. |
| [ ] | Telephony | The SDX55 PCIe endpoint is bound to the MHI driver, but ModemManager reports no modem and no WWAN control device was observed. | Investigate MHI startup and firmware provenance before calls, SMS, mobile data and resume tests. |
| [ ] | Bluetooth | After installing the device's firmware and supplying its existing LineageOS Bluetooth identity, BlueZ exposed the adapter. Discovery worked, including after a reboot; power off/on also succeeded. | Pairing, Bluetooth audio and longer-term reliability remain untested. Firmware and the device identity are not included in this repository. |
| [ ] | Daily use | Not established. | Charging, Bluetooth, reliability and recovery. |

See the [7.4 landing page](README.md) and the [historical kernel index](../README.md).
