# Battery: tests performed and next leads

> **History up to Linux 7.3.7**: the results and priorities below must be reassessed under 7.4. See [the state of the current kernel](../kernels/linux-7.4/README.md).

Update: 17 December 2026. Inventory of the accessible archives, with no guarantee that all historical tests have been found. A checked box means "test performed", not "problem solved". On-device results, estimates and hypotheses are distinguished.

**Kernel change:** tests performed before 7.3 are historical and do not validate the current kernel. Their results remain useful for guiding checks, but their status must not be interpreted as a successful test on 7.3.

## Recent results and priorities

### Order of the upcoming tests

| Priority | Test and question | Build needed? | Status / decision rule |
|---|---|---|---|
| 1 | Exploit the 15 December capture: timeline of the first RTC wake-up and Phosh signal | Diagnostic kernel `PM_DEBUG` temporarily booted | Done: RTC IRQ available at the logind signal, panel off then reported on about 53 ms after the read. `WakeUpScreen` was captured on another clock; causality and absence of a simultaneous cause not demonstrated. |
| 2 | Screen wake-up: characterise the power button, touch and simultaneous events around the wake-up | No new kernel if the diagnostic one stays booted | First passive RTC capture done; interaction cases and simultaneous causes still to be tested. Do not remove power-on in case of doubt. A touch IRQ is not necessarily a contact. |
| 3 | S5A: compare `AUTO` and `FAST` | Temporary experimental DTB and menu; no kernel recompilation to change the mode | Done: `FAST` ≈ 79 / `AUTO` ≈ 113 / second baseline `FAST` ≈ 102 mA estimated. No visible AUTO gain; variability and different temperatures prevent a precise attribution. Keep FAST and do not repeat identically. [Details](../validation/s5a-mode-2026-12-15.md). |
| 4 | S6A: compare `AUTO` and `FAST` | Experimental DTB; test performed | AUTO: 15 steps over 2 h, about 77 mA estimated; earlier FAST baselines about 79 and 103 mA, different conditions. Gain not established. Rail shared with UFS: prolonged stability not proven. [Details](../validation/s6a-audio-2026-12-17.md). |
| 5 | LineageOS reference: charge counter over a known duration | No if a local readout is available | Redo only with two reliable endpoints without cable; the old single-point result is not enough. |
| 6 | Audio: compare standby without deliberate playback and after playback | No new kernel for the first phases | FAST baseline done: 158 → 142 steps in about 2 h, 23 → 17 °C; automatic audio preparation at boot. Phase after playback in progress: do not anticipate its result. Event sounds temporarily muted during the measurements. |
| 7 | Learned capacity: check the existing proposal | Inventory without build; exposure potentially with a kernel patch | [SDAM draft and synthetic tests](../../kernel/diagnostics/gauge-counter-review/README.md) already prepared, neither compiled nor tested on device. Check the Lineage branch actually used, the vendor, the units and persistence; do not write or recalibrate the gauge. |

The Wi-Fi/airplane comparisons, the `udisks2` and `switcheroo-control` stops, and the `auto_hibern8` UFS test have already been performed: do not redo them identically without a targeted change. After each relevant modification, keep the baseline and indicate which tests become necessary again.

### Results from 14 to 15 December

| Status | Test | Kernel / build | Result and observed improvement | To redo? |
|---|---|---|---|---|
| [x] | Cost of RTC wake-ups, 14 December: 1 / 12 / 1 per hour | 7.3.7, no new build | Raw MSOC lost: 7 / 6 / 7 steps; about 72 / 62 / 72 mAh estimated. Difference below the resolution of the gauge; phases B and A2 started under 60 %. | Not identically; only if the screen, radio or RTC policy changes. |
| [x] | Comparison RTC 1 / 12 / 1 then monitoring, night of 14 to 15 | 7.3.7 diagnostic `PM_DEBUG` temporary | 8 / 8 / 7 steps; 21 RTC IRQs recorded, screen reported on after each wake-up. Whole period: 180 → 115 steps in 9 h 11, ≈ 73 mA estimated. | Not identically without a fix; the IRQs include resumes and do not measure energy. |
| [x] | Wake-up IRQs: RTC and USB connection, 14 December | `PM_DEBUG` temporary; no flashing | 6/6 RTC wake-ups report `pm8xxx_rtc_alarm`; one connection reports `cc-state-change`. The interface gives the first IRQ and does not prove the absence of simultaneous causes. | Test the power button and simultaneous events before use in a screen filter. |

The estimates below all use raw MSOC over 255 steps and the same learned capacity of 2 617 mAh. They do not constitute an independent electrical measurement.

| Status | Test | Kernel / build | Result and observed improvement | To redo? |
|---|---|---|---|---|
| [x] | Day of 3 December, 06 h 33–18 h, 80 → 34 % | 7.2.12 | 205 → 87 steps in 11 h 26: **≈ 106 mA**. Baselines and service tests. | Not identically; keep as a historical reference. |
| [x] | Comparable slice of 3 December, 40 → 34 % | 7.2.12 | 101 → 87 steps in 1 h 24: **≈ 102 mA**. | Not identically. |
| [x] | Night of 4 to 5 December, slice 40 → 34 % | 7.3.7 | 101 → 85 steps in 3 h 01: **≈ 55 mA**. Wi-Fi and Bluetooth not blocked at the endpoints, as in the archived comparison; other conditions not fully matched. | Not identically; analyse the effective changes between kernels. |
| [x] | Night of 6 to 7 December, portion 91 → 76 % | 7.3.7 experimental camera | 234 → 195 steps in about 6 h: **≈ 67 mA**. The manual wake-up wrongly triggered a shutdown by the fallback guard; this is not a demonstrated kernel crash. | Do not restart the old guard. |
| [x] | Day of 7 December, 06 h 54–16 h 56, 77 → 59 % | 7.3.7, after reboot | 198 → 150 steps in about 10 h 02: **≈ 49 mA**; ten additional suspensions succeeded over this range, with no failure counted. Last endpoint after reconnecting while already charging: excluded from the calculation. | Not identically; look for the cause of the discrepancy with 7.2. |
| [x] | Night of 7 to 8 December, 20 h 55–06 h, 100 → 75 % | 7.3.7 | 255 → 193 steps in about 9 h 05: **≈ 70 mA**; 11 successful suspensions, zero failures counted. The gauge still displayed 100 % at 242 steps; the initial plateau complicates interpretation. | Compare periods with a similar charge level before deciding on a test. |
| [x] | Day of 8 December, 06 h 11–17 h 13, 78 → 54 % | 7.3.7 | 199 → 138 steps in 11 h 02: **≈ 57 mA**; temperature 18 → 13 °C. 13 successful suspensions over the whole run, short test and wake-up on reconnecting included; zero failures counted. The following endpoint was already charging and is excluded from the calculation. | No identical repetition without a new hypothesis; compare conditions and changes. |
| [x] | Day of 9 December, 06 h 16–18 h, 82 → 54 % | 7.3.7; RTC classification fixed | 210 → 137 steps in about 11 h 44: **≈ 64 mA**; temperature 15 → 10 °C; 13 successful suspensions and zero failures counted. | No identical repetition without a new hypothesis. |
| [x] | Night of 9 to 10 December, 18 h 50–05 h 52, 57 → 34 % | 7.3.7; RTC classification fixed | 146 → 85 steps in about 11 h 02: **≈ 57 mA**, i.e. about **626 mAh estimated**. The reading after reconnecting is excluded from the calculation. | No identical repetition without a new hypothesis. |
| [x] | Baselines and separate stops of `udisks2` and `switcheroo-control`, 11 December | 7.3.7; no new build | Phases of 1 h 30: baseline A **9 steps**, `udisks2` stopped **9**, baseline B **10**, `switcheroo-control` stopped **10**, baseline C **9**. Services inactive at the endpoints of their phases, restored and active on return; no discernible net gain at this resolution. | Only if the activity or operation of the service changes in a targeted way; the readings at the endpoints do not establish the absence of any reactivation between them. |
| [x] | UFS A/B/A comparison, 9–12 December | 7.3.7: clock reference fix present, temporarily removed, then present | With it: 146 → 85 steps in 11 h 02, **≈ 57 mA** (13 → 17 °C). Without it: 167 → 101 in 6 h 55, **≈ 98 mA** (22 → 14 °C). With it: 162 → 106 in 7 h 01, **≈ 82 mA** (18 → 19 °C). Endpoints discharging and mirrors consistent; RTC wake-ups included. | The trend favours the fix, but the baselines vary by 25 mA and the conditions differ; do not attribute precisely the whole gap to UFS. |
| [x] | Early wake-up on returning on 7 December | Corrected day script | Normal stop of the recording without shutdown; service inactive on return. | Redo only if the script or the wake-up rules change. |

In the start and end captures of the last two UFS tests, the `enable` and `prepare` counts of three `gcc_ufs_phy_*_symbol_*` clocks go from **966 to 973 without the fix**, against **2 to 2 with the fix**. These are kernel reference counts recorded at wake-up, and the times since boot differ: they support the expected effect on the references without measuring hardware power supply in standby or the mA attributable to UFS.

On 13 December, a two-minute trace on the fixed kernel reports `UFS_SLEEP_PWR_MODE` and `UIC_LINK_HIBERN8_STATE` at suspend, then an Hibern8 exit without error on resume. The suspension is counted as successful and the trace reports no loss. This describes the driver states at the transitions, without electrical measurement or guarantee for every instant of standby.

A second two-minute trace on 13 December shows the entry and resume callbacks of the MDSS, DPU and DSI components, completed with `err=0`; the suspension is counted as successful and no trace loss is reported. This demonstrates neither the electrical shutdown of the panel and rails nor their consumption. The trace instance was removed after the test.

A trace of 30 minutes the same day shows the kernel events of disabling then re-enabling `vreg_l5a_0p875`, `vreg_l9a_1p2` and `vreg_l11c_3p3` around the suspension; the UFS rail `vreg_l17a_3p0` also shows these events. Several are shared: the summary of regulators observed at wake-up does not allow attributing the transition to a client nor measuring their current. No trace loss reported; successful RTC exit. Do not generalise from an earlier capture without these events.

On 13 December, two PSCI traces show a `0x4100c244` request covering about two minutes of s2idle. The `S2idle` counter of the CPU domain goes from 26 to 27, with no new rejection in the window; the traces do not contain the firmware return code and do not measure electrical residency. In addition, the nine nocturnal wake-ups examined are each accompanied by a Wi-Fi firmware initialisation message; a reassociation is also observed after a wake-up. The energy cost of the wake-ups and of these relaunches remains to be measured, without confusing this with the Wi-Fi enabled/disabled tests already performed.

On 13 December, the `auto_hibern8` test at 10 ms lasted one hour on battery: **142 → 133 steps**, i.e. about **92 mA estimated**, with no visible gain compared with recent baselines at 150 ms (81–82 mA). The original value of 150 ms was restored and read back; a 1 MiB write/read test succeeded. The fallback was armed before the modification. The `auto_hibern8` read can wake the UFS controller and must not be repeated in the standby collector.

These observations show a clear drop in the estimated discharge in several recordings after switching to 7.3. They do not yet identify the responsible change: kernel, DTB, services and gauge state may differ. The learned capacity is not a certified measurement of the battery.

**Current priority:** compare the images/DTB and the standby captures 7.2 and 7.3, notably UFS and clocks, interrupts and services; exploit the tests already done before proposing new ones. The absence of an observed gain on a factor in 7.2 remains informative, but does not automatically prove its effect in 7.3.

The day of 7 December and the following night show a similar suspension proportion (99,87 % and 99,86 % according to the system clocks). The radios were unblocked and the same controlled services were active at the endpoints. The battery temperature was 18 → 19 °C during the day and 24 → 17 °C at night; the initial level and the gauge plateau also differ. The recorded interrupts include resumes and collection and do not attribute the gap to a device.

**Safety of standalone recordings:** on error, the day script no longer has an independent shutdown guard; the 10 % threshold is only checked at RTC wake-ups. A failure or a blockage can therefore prevent stopping at the threshold. Do not advertise a guaranteed protection.

The 11 December run ended at 18 h at 29 %; the phone was plugged back in later. Automatic threshold control was no longer active after the end of the run: do not present it as a protection until reconnecting.

**RTC classification:** on 9 December, the RTC clock was measured about 8–9 seconds ahead of system time. An older version compared the RTC alarm to the latter and wrongly stopped a recording. The experimental version compares the alarm to the RTC time; two short wake-ups, then the scheduled wake-ups of a day and a night were observed. The behaviour during an early manual wake-up remains to be confirmed; this fix alone does not resolve the clock discrepancy.

Local sources: `work/day-sleep-20261201/RESULTATS-JOURNEE-20261203.md`, `work/day-sleep-20261201/COMPARAISON-VEILLE-737-20261205.md`, `work/day-sleep-20261201/results-night-baseline-20261206/`, `work/day-sleep-20261201/results-day-baseline-20261207/` and `work/ufs-single-factor-ab-20261205/COMPARAISON-NUITS.md` (private captures, outside the public repository).

## History of the tests performed before the 7.3 update

These lines preserve the results obtained on the configurations of the time. They do not constitute a validation of the 7.3 kernel.

| Status | Test and date | Build for this test | Result and observed improvement | To redo? |
|---|---|---|---|---|
| [x] | LineageOS reference, night of 12 to 13 November | No | 82 → 81 % displayed in 10 h 32; counter at the endpoints affected by charging. Too imprecise to establish mA or a reliable discrepancy factor. | Yes: reliable endpoints |
| [x] | Mobian, awake screen off, Wi-Fi active then airplane, November | No | About 141 against 138 mA recorded: difference not significant. No Wi-Fi gain established. | After a radio change |
| [x] | Mobian night, 12 November | No | 69 → 46 % in 5 h 47, about 3,97 points/h. Suspension state and exact conditions to be revalidated in the captures; estimate of about 104 mA with 2 617 mAh, not a direct measurement. | After a fix |
| [x] | Standby baseline, Bluetooth blocked, Wi-Fi driver removed, then combination, 27–28 November | No for the comparison; experimental kernel in service | Baselines ≈ 102–113 mA estimated; Bluetooth or Wi-Fi alone ≈ 102 mA estimated. Combination ≈ 245 mA in a single phase: anomaly not attributed and not repeated. Removing the driver led to a panic risk in other tests: do not reproduce blindly. | After a safe radio fix |
| [x] | UFS: clock gating delay 150 → 50 ms, 29 November | No | 9 MSOC steps/h against 10–11 in baselines: no gain established at the resolution of the gauge. | After a UFS change |
| [x] | PCIe modem: runtime control `on` / `auto` / `on`, 30 November | No | D0 → D3hot confirmed on the system side; 12 / 11 / 11 MSOC steps per hour. No measurable net gain. This test does not establish a complete physical cut-off of the modem. | After a real modem change |
| [x] | Logger stopped then PCIe `auto`, interleaved baselines, night of 1 to 2 December | No | Local archives: 229→216, 216→204, 204→192, 192→180, 180→168 MSOC steps over five successive phases. No clear improvement given the resolution. A runtime state does not prove electrical shutdown. | After a targeted change |
| [x] | `fwupd` and `power-profiles-daemon` stopped separately, 2 December | No | About 10 MSOC steps/h in each phase and in the baselines: no discernible gain. | After modifying the services |
| [x] | Baselines and separate stops of audio, Avahi, vnStat, 3 December | No | Baselines 11, 10, 10, 10 MSOC steps/h; audio 10, Avahi 10, vnStat 11. No discernible net gain; each factor tested once. | After a significant change or a more precise measurement |
| [x] | Off-device verification of the CPU–DDR tags of the archived DTB | No | The eight CPUs carry the `3` / `3` tags, i.e. `QCOM_ICC_TAG_ACTIVE_ONLY`, despite the `0` of the archived source. Do not reapply this change to this DTB; the source/DTB discrepancy remains to be explained. | Verify again after a DTB change |
| [x] | Standby and RTC wake-ups | Yes: RTC driver and earlier candidate menus | Scheduled wake-ups used across several runs. They do not by themselves prove deep hardware residency. USB wake-ups had regressions: separate validation needed. | After an RTC or kernel change |
| [x] | Global PCIe forcing / driver removal, 2 December | Yes for the diagnostic kernel; global setting tested | AER errors, loss of the modem or panic depending on the test. No usable gain; do not rerun this manipulation identically. | Not identically |

Local sources: `work/battery-diagnostic-kernel-20261124/RESULTAT-NUIT-20261128.md`, `work/battery-multitest-20261129-results/`, `work/modem-ab-results-20261130/`, `work/night-results-20261202/`, `docs/status/MOBIAN-2026-12-02.md`, `work/battery-comparison-20261112/lineage/RESULTAT-NUIT-20261113.md`.

### Repetitions identified in the archives examined

Phases are grouped below when the endpoints are available. Two consecutive half-hours of the same phase are not two independent repetitions. Baselines on different dates may have been performed with different kernels or conditions: do not consider them interchangeable without verification.

| Repeated test | Date | Number and results of the phases found | To redo? |
|---|---|---|---|
| Standby baseline, radio campaign | 27–28 November | Two baselines: 217→206 and 162→152 MSOC steps, i.e. respectively 11 and 10 steps in about 1 h. The Bluetooth, Wi-Fi and combination phases are each a distinct test. | After a fix or a significant change, with a paired baseline. |
| Standby baseline, UFS campaign | 29 November | Three baselines of about 1 h: 11, 10 and 10 MSOC steps. One clock gating phase at 9 steps; one phase at a different wake-up rate at 10 steps. | Not the same comparison without changing the UFS policy. |
| PCIe modem baseline `on`, around `auto` | 30 November | Two baselines `on`: 12 and 11 MSOC steps; one `auto` test: 11 steps. Durations about 1 h each. | Only if a modification actually changes the state or the power supply of the modem. |
| Standby baseline, logger and PCIe | Night of 1 to 2 December | Three baselines: 229→216, 204→192, 180→168; logger stopped: 216→204; PCIe `auto`: 192→180. Each phase groups two half-hours. | After a targeted change; no clear gain established here. |
| Baseline between service tests | 2 December | Interleaved baselines around the `fwupd` and `power-profiles-daemon` phases: about 10 steps/h; exact number and endpoints to be filled in from the logs. | After a proven change in the services or in their activity. |
| Standby with RTC wake-up | Several campaigns, including 27–28 November and 1–2 December | Documented repetitions, total number not yet established; the wake-up frequency and the kernel may differ. | After modifying the kernel, the RTC or the wake-up. |

This list does not claim to count all historical tests: fill in dates and repetitions as the archives are reviewed, without inventing missing phases.

### Redo after a change?

| Test performed | To redo? | Precise trigger |
|---|---|---|
| LineageOS reference | Yes, once | Reliable counter endpoints on battery; the past measurement is not enough. |
| Awake, Wi-Fi active / airplane | Not now | Verified change of driver, firmware or radio policy having an effect in the awake state. |
| Mobian night baseline | Yes, after a hardware or standby fix | Quantify the final gain with comparable conditions and endpoints, do not repeat without a change. |
| Bluetooth / Wi-Fi / combination | Not identically | Only if a targeted modification actually changes radio power management and the path is safe. Previous combination abnormal but driver removal risky. |
| UFS clock gating | Not now | Effective modification of the driver or of the UFS policy; the `auto_hibern8` test is another hypothesis. |
| PCIe modem on / auto | Not now | New driver or method proven to modify physical power supply; D3hot alone is not enough. |
| Logger and PCIe auto | Not now | Verified change of the observer or of PCIe bridge management; compare only the modified factor. |
| fwupd and power-profiles-daemon | Not now | Service version or configuration modified and suspicious activity observed. |
| RTC wake-ups | After modifying the kernel, the RTC or the wake-up rules | Check the endpoints, the number of wake-ups and the absence of unwanted power-on. |
| Global PCIe forcing / driver removal | Not identically | Reexamine only with a targeted fix and a recovery plan; the old tests produced incidents. |

## Historical detail: 3 December campaign

| Status | Test of 3 December | Build | Result |
|---|---|---|---|
| [x] | Interleaved baselines and stopping of the audio stack, then Avahi, then vnStat | No new build | Baselines: 11 / 10 / 10 / 10 MSOC steps; audio: 10; Avahi: 10; vnStat: 11. No discernible net gain. Two suspensions counted per phase; services restored. |

## Checklist of the next leads

Compare each factor with a baseline before and after, ideally 1 to 2 h per phase under similar battery and temperature conditions. Log monotonic duration, MSOC and mirror, charge, temperature, actual state of the factor and proof of suspension. Do not automatically apply risky manipulations.

| Status | Test to perform and interest | Build needed? | Expected result / limit |
|---|---|---|---|
| [x] | Exploit the results of the 3 December campaign and verify the restoration of the services | No | Done: no discernible net gain; services restored. |
| [x] | Check the standby endpoints of the 7 December day | No | Successful suspension counter 1 → 11 over the comparison range, then 12 on return; no failure counted. These counters do not measure deep hardware residency. Reexamine after a kernel or RTC change. |
| [ ] | Refine the LineageOS reference with a local charge counter before and after, without charging between the endpoints | No if a readout is available locally | Establish a comparable average current; indicate the uncertainty and the effect of the wake-up. Do not take as proof the calculation from a single displayed point. |
| [ ] | Look for UFS activity and writes in standby in the captures; compare Android/Mobian policies | No for the analysis | Separate wake-ups, collection and periodic accesses; no presumed gain. |
| [x] | UFS: targeted test `auto_hibern8` to 10 ms, 13 December | No | Test on battery for one hour: no visible gain; return to 150 ms confirmed. Do not repeat identically without a new hypothesis. |
| [x] | UFS: examine the potential leak of clock references and the [upstream fix](https://patch.msgid.link/20260909053944.2827968-1-nitin.rawat@oss.qualcomm.com) | Fix present on the reference 7.3.7 kernel; separate build for the test without the fix | A/B/A comparison and reference counts documented above. The trend favours the fix; its own electrical gain is not isolated. Do not confuse with `auto_hibern8`. |
| [ ] | PCIe: examine a targeted standby of the Wi-Fi bridge and of the device, without forcing the modem | Potentially yes | Only after demonstrating that the modem and the link remain stable. Compare with a baseline; AER risk, network loss or reboot. Do not reproduce the global forcing. |
| [ ] | Modem: look for a real reversible power-off, different from `auto`/D3hot and from airplane mode | No if the mechanism is proven; otherwise probably yes | Controlled comparison with a baseline only after a rollback plan. Risk of losing calls and modem; do not equate airplane mode with hardware shutdown. |
| [ ] | Audio: after the results in progress, examine DAPM states and codec power supply at the transitions | No for observation; possible fix yes | Determine whether stopping the services actually changes the codec state. `vreg_s4a_1p8` shared rail and `always-on`: do not cut it nor attribute its counter to audio alone. |
| [ ] | Screen: observe the actual state of the panel, DSI and graphics domain with the screen off | No for the available readouts; possible correction yes | Test a single reversible modification if an anomaly is proven. Black screen risk; plan recovery. |
| [ ] | Wake-up events: touch IRQs, charger, sensors, RTC and other sources | No if counters are available | Identify the wake-ups actually correlated with the transitions; the IRQ counters also include resume. Do not blindly disable the input or USB wake-up. |
| [ ] | Sensors and auxiliary processors: compare their state and their actual activity in standby | No for inventory; targeted stop only if the interface is safe, otherwise build | ADSP/GPU reported off in an old inventory: do not infer their current state. Test a single factor, recovery by reboot, under supervision. |
| [x] | Check the applicability of the historical NPU fix to the current kernel | No for the 13 December inventory | The historical policy targeted three devfreq clients and `/dev/msm_npu` on the 4.19 kernel. On the active 7.3, only GPU and UFS appear in `/sys/class/devfreq`, `/dev/msm_npu` and the sought NPU hook are absent. The old setting is therefore not directly applicable; this does not prove the electrical state of every accelerator. |
| [ ] | Compare exact Mobian/Lineage DT and drivers for RPMh domains, shared rails, clocks and controllers | No for review; potential fix yes | Hypotheses only until tested: null or absent firmware counters and absence of a trace event do not prove an electrical state. No forced vote or rail. |
| [ ] | Gauge: check the availability of a cumulative charge counter and MSOC/capacity consistency | Yes for the driver proposal | `charge_counter` absent on 7.3. [SDAM and learned capacity review proposals](../../kernel/diagnostics/gauge-counter-review/README.md), not compiled and not tested on device; Gen4 SRAM access for the counter still needs to be ported. A 1 Hz readout does not directly measure the current during suspension. |

The value 2 617 mAh is an Android learned capacity, not a certified physical capacity. With this assumption, one MSOC step on 255 represents about 10,3 mAh; a one-hour test therefore has a coarse resolution of about 10 mA per step, before errors and non-linearity. Small differences between phases do not constitute proof of a gain.

General reference: [Linux runtime PM management](https://docs.kernel.org/power/runtime_pm.html), [Linux sleep states](https://docs.kernel.org/admin-guide/pm/sleep-states.html).