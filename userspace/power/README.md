# UPower battery status opt-in for the validated lmi kernel

## Context for the current phone

The [historical battery checklist](../../docs/status/BATTERIE-CHECKLIST-2026-12-03.md) gathers earlier results, tests and leads. The [Linux 7.4 checklist](../../docs/kernels/linux-7.4/CHECKLIST.md) covers the current device. Applications and recordings have their own [navigation page](../README.md).

The following sections are historical reports tied to their respective kernels and configurations. They do not automatically validate Linux 7.4 or establish that every service mentioned is currently present.

## October 20: corrected overnight accounting and SRAM access review

The corrected overnight observer has completed: 7 h 17 min unplugged, about 95%
suspended. Late filtered-wake samples remain near 49.3 mA; these are gauge
estimates, not independent physical current. Source review completed the DMA
access/release path and corrected a missing-function claim. No matching SRAM
access errors were found in the retained boot journal. Cached recharge_vbat is
negative, so the dynamic 4380 mV fallback is not active at that snapshot. No fix,
new build or charger-policy change follows. See [the bounded review](../../docs/validation/lmi-standby-followup-2026-10-20.md).

## October 19: diagnostic getter correction and UART follow-up

The added charge_done read is not guaranteed passive: its charger getter can
change watchdog/vote/charge state under specific conditions. The kernel's own
FG and uevent paths also invoke it; an observer-caused transition is unproven.
The first night record is preserved with this qualification, and a corrected
collector without the explicit field is now observing after operator unplug.
Retained QUP histories end in zero requests and the driver has a zero bucket;
no new UART fix, kernel build or residual-drain solution is demonstrated.
See [the bounded review](../../docs/validation/lmi-standby-followup-2026-10-19.md) for the source findings and measurement limits.

## October 19: residual accounting isolated from awake gaps

Forty-two qualified suspend brackets still give 47.86 mA software-counter
estimates; the residual is not confined to the initial awake wait. Static
analysis found a real, conditional BMS calibration caller in Android hvdcp_opti.
Its applicability and execution on lmi remain unproven; no calibration or charge
setting was changed. The long recovery test remains deferred. See the
[bounded analysis](../../docs/validation/lmi-standby-followup-2026-10-19.md). No new build or flash is required by this finding.

## Daytime follow-up: quiet natural resumes — 2026-10-19

All 42 natural gauge resumes returned toward suspension within 15.209–15.442 s.
No unplugged WakeUpScreen request was observed; UI versus MSOC differed by at
most one percentage point. Residual demand remains unresolved. The specific
newer UFS bulk-clock bug is absent from the retained downstream lane helpers.
A separate FG calibration interface remains an unverified comparison question,
with read-only follow-up now completed and no calibration or power-policy write.
The cached level is -22; the parallel-measurement vote and hardware bit are off.
These plugged readbacks do not establish an Android initialization omission.
See [the bounded review](../../docs/validation/lmi-standby-followup-2026-10-19.md) for evidence and limits.

## Passive daytime observation — 2026-10-19

The unchanged homedrag7/qualified Phoc Mobian installation completed a passive
10 h 11 min unplugged observation. Displayed capacity was 100% at unplug and
79% at the last unplugged sample, about 2 min 40 s before detected USB return.
The initial current still carried the preceding charging transition; it is not
an instantaneous discharge measurement.

There were 43 paired suspend/resume windows, accounting for 35,078.686 seconds
actually suspended within 36,668.696 seconds from unplug to replug (95.66%).
This includes the normal initial fifteen-minute awake delay. Resume reasons
were 41 msoc-delta, one msoc-high and one USB return. No unpaired callback was
found. These clock deltas establish suspension, not physical panel power.

Qualified unplugged counter intervals give software 51.05 mA and shadow
50.67 mA estimates. Raw nominal-scale accounting gives 90.39 mA; it is not a
second independent ammeter. Learned capacity stayed 2710 mAh, design 4700 mAh.
Across 37 resume endpoints more than an hour after unplug, filtered current
had a median of 49.322 mA (49.273–51.787 mA). Endpoint readings are not continuous
interval-average measurements. This is consistent with the residual order of
demand in the half-hour recovery control; the sessions are not matched causal
A/B tests and do not identify a responsible peripheral or prove calibration.

The same handset boot was retained. The observer exited successfully, no RTC
alarm or pending NPU restoration state remained, and Wi-Fi remained enabled.
No build, flash, forced suspend, scheduled RTC wake, media capture or power-policy
change was introduced for this observation. Residual standby drain remains
unresolved despite working automatic suspension and gauge-wake resuspension.

UPower 1.90.9 overrides a battery's reported state with `Discharging` when
`current_now` is negative, except for `Full`. The observed downstream lmi
kernel uses negative current while charging and positive current while
discharging, with correct `status` transitions. This produces a false
discharge indication and `OnBattery=true` while plugged in.

The patch adds `UPOWER_TRUST_BATTERY_STATUS=1` as an explicit udev opt-in.
It preserves the reported state without changing current values. When the
property is absent or zero, upstream behavior is unchanged. No activation
rule is installed by the package recipe.

See the [hardware and simulation validation](../../docs/validation/lmi-upower-battery-status-2026-10-01.md).
The patch is based on [UPower v1.90.9](https://gitlab.freedesktop.org/upower/upower/-/tree/v1.90.9)
and is GPL-2.0-or-later. Original documentation and helper scripts follow the
repository license.

## Package build: built and deployed on the validated phone

Use an expendable Debian 13 ARM64 build environment, separate from the
phone and the locked image builders. Enable the corresponding Debian source
repositories. Acquire the exact source package `upower=1.90.9-1`, install its
build dependencies and `devscripts`, then run the recipe below. A different
base version requires a new review rather than bypassing the identity check.

The recipe retains Debian's packaging, Polkit, libimobiledevice,
introspection and hardening. It creates version `1.90.9-1+lmi1`, which must
be installed with the matching runtime library and introspection package.
Debian's rules disable automatic test execution; the simulated tests must
also be run explicitly. A successful package build is not, on its own,
equivalent to the recorded seven-test validation.

🐧 WSL / Linux — disposable Debian 13 ARM64 builder — 🏗️ Build — preparation model: GPT-6 Luna high

```sh
apt-get source upower=1.90.9-1
/path/to/xiaomi-lmi-linux-port/userspace/power/scripts/build-upower-package.sh --check ./upower-1.90.9
/path/to/xiaomi-lmi-linux-port/userspace/power/scripts/build-upower-package.sh ./upower-1.90.9
```

`--check` is read-only and starts no build. Build mode modifies the supplied
source tree. Generated `.deb` packages and build trees stay outside Git.
The temporary validation binary disabled Polkit and libimobiledevice: it
must not replace the installed Debian service permanently.

## Installation and rollback procedure

Before installation, verify the package architecture, version, dependencies
and enabled features. Preserve/download the currently installed versions of
`upower`, `libupower-glib3` and `gir1.2-upowerglib-1.0` for local rollback;
do not rely on their continued availability from the mirror. Keep the SSH
session and USB connection during installation. No kernel/boot rebuild or
flash is required for this userspace change.

Install those three matching local packages with APT so dependency checks
remain active. Deploy an activation rule only on the individually validated
phone, after reviewing its kernel and battery driver. The following rule is
a local opt-in template, not a rule to distribute or enable on other phones.
It requires an explicit marker at `/etc/upower/lmi-trust-battery-status` and
matches only the battery supply below the downstream SMB5 device. The marker
must not be added to a generic image.

📱 SSH — validated Xiaomi lmi only — 🛠️ Local udev rule content — preparation model: GPT-6 Luna high

```udev
SUBSYSTEM=="power_supply", KERNEL=="battery", KERNELS=="*qpnp-smb5", TEST=="/etc/upower/lmi-trust-battery-status", ENV{UPOWER_TRUST_BATTERY_STATUS}="1"
```

Store the reviewed rule as `/etc/udev/rules.d/99-lmi-upower-status.rules`.
Create the empty marker only when deliberately enabling this validated
quirk, reload the rules, trigger only the battery supply and restart UPower.
Before and after restart, compare kernel `status`, `current_now`, USB
`online` and UPower `State`/`OnBattery`. Repeat the unplug/replug cycle and
check `Full` when reached. The full package and this persistent rule were
installed and validated
with a physical cycle on 2026-10-03. See the
[deployment record](../../docs/validation/lmi-battery-audio-torch-2026-10-03.md).
Full/low-battery behavior and a rollback execution remain untested.

For rollback, remove only the added rule and marker, reload rules, trigger
the battery supply, reinstall the preserved original versions of all three
packages together using APT's explicit downgrade support, and restart
UPower. Confirm that no opt-in property remains in the battery's udev
database. If it remains, remove the previously applied property through a
temporary, battery-scoped removal rule and trigger it before deleting that
temporary rule. Do not overwrite other UPower configuration or service
drop-ins. Confirm the original service is active and its package versions
match the preserved baseline.

This correction does not load the missing FG battery profile, calibrate
capacity, enable suspend or change charger parameters. With the opt-in,
`OnBattery=false` was obtained while charging even though the USB supply
remained unexported. A separate USB scope correction is still needed for
explicit representation of that supply; it was not applied here.

## CPU idle opt-in — 2026-10-03

The running diagnostic boot passes `lpm_levels.sleep_disabled=1`; the live
parameter is `Y`, blocking non-default cpuidle selection. A controlled unplugged
comparison reported 208.4 mA awake idle with zero C1 entries, then 100.8 mA
with 831 C1 entries after setting it to `N`. Deep suspend succeeded and still
reported 97.2 mA. This is evidence of an awake-idle improvement, not a complete
fix for deep-suspend consumption or fuel-gauge accuracy.

The opt-in helper and service are limited to the exact tested kernel release.
They retain the previous runtime setting and restore it on service stop.
Installation does not alter boot cmdline, kernel or battery charge parameters.
The service requires `/etc/lmi/cpu-idle-opt-in`; the marker is local and must
not be included in generic images before wider validation. No automatic
integration into the next image builder is made by this patch. Runtime USB remained functional and the operator confirmed touch, music and
volume controls. The phone-local service is installed, enabled and active;
its stop/start rollback was tested. Long-run and reboot validation remain
pending. Install the helper as `/usr/local/sbin/lmi-cpu-idle` and the unit
as `/etc/systemd/system/lmi-cpu-idle.service`, with the explicit local marker.
Disable/stop the service to restore the saved parameter. No charge current,
capacity-learning data or thermal protections are modified.

A subsequent private tracefs collection recorded 121.761 seconds of deep
suspend without new failures, with APSS/ADSP asleep almost throughout
and approximately 96.2 mA reported consumption. Static DDR counters
do not identify a memory-power fault; the residual consumer remains
unresolved. The trace instance was removed after reconnect. A subsequent
unplugged inspection confirmed USB runtime suspend and its power domains
disabled; an always-on boost/shared GPIO is a review lead, not a proven cause.


## Finite runtime observation

`scripts/watch-battery-runtime.py` logs selected battery/USB sysfs properties,
suspend counters, boottime/monotonic timestamps and the CPU-idle parameter to
a new private JSONL file. It refuses an existing output and bounds duration
and sampling interval. No wake alarm is created; the sleep pauses during
system suspend, so samples can be delayed until a normal resume. It does not
change charge, display, suspend or regulator policies. Keep logs outside Git.

A six-hour, ten-minute-interval observation was started on the tested phone
after the peripheral-idle test. Its first sample showed Charging, USB online,
95% capacity and `sleep_disabled=N`. This is an active observation, not a
completed long-run validation. Samples spanning charging and unplugged use
must be separated; coarse polling cannot locate every transition exactly.


## Latest long unplugged observation - 2026-10-06

The daytime charge-history interval fell from 97% to 55% in 10.97 hours,
about 3.83 percentage points/hour, with approximately 95.9% deep-suspend
occupancy and no reboot. Conditions were not a controlled Wi-Fi experiment.
Autonomy is not fixed; the bounded gauge re-suspend trial is not permanently
installed. See the [existing observation record](../../docs/validation/lmi-battery-overnight-2026-10-06.md)
for sample boundaries, charge-at-inspection and remaining uncertainties.


Read-only follow-up found the same always-on GPIO-5 boost declaration in all
12 on-phone OEM-style DTBO entries, with that GPIO also assigned to the haptic
supply. PCIe L1/L1SS enable bits are set; no simple disabled-ASPM configuration
was found. These facts do not identify the residual current consumer or validate
a hardware change. See the [existing boost candidate record](../../docs/validation/lmi-boost-diagnostic-candidate-2026-10-06.md).


### Battery diagnostic follow-up - 2026-10-06

The active 416-byte J11 battery-profile payload matches OEM-style DTBO entry 7
exactly. This does not independently validate battery health or gauge calibration.
A separate [power debugfs candidate](../../kernel/diagnostics/power/README.md) is prepared for inspecting
clock/regulator summaries, retaining the reset-GPIO audio correction. External-input preflight and native Kconfig checks pass. It includes the
Qualcomm idle statistics required by this source when debugfs is enabled, with
optional Bluetooth/block debug interfaces disabled. The operator subsequently built the separate diagnostic boot successfully
(54,652,928 bytes; identity in the linked record). Temporary hardware startup is confirmed by the matching live IKCONFIG hash
and readable clock/regulator debugfs interfaces. USB SSH and existing CPU-idle
service work. Short suspend/current results are documented below; no hardware
power policy or durable boot was changed.
Residual deep-suspend consumption remains unresolved.


The first debugfs-boot trial confirms approximately 181 seconds in deep suspend
through both clock accounting and Qualcomm suspend statistics. Gauge-derived
consumption remains approximately 96.4 mA; there is no demonstrated autonomy
improvement. USB power votes drop after unplugging, while PCIe/shared rails
require interpretation rather than forced shutdown. The transient trial ended,
its RTC alarm was cleared, and charging resumed after reconnection.


Follow-up found Wi-Fi runtime PM references balanced, UFS in runtime suspend
with automatic clock gating, and the TFA9874 amplifier's hardware powerdown bit
set with its output stage inactive. PCIe's DRV firmware delegation explains why
an outstanding GDSC software use count alone is not proof of a leak. These
read-only observations narrow the investigation but do not fix or explain the
approximately 96 mA residual current; details are in the power diagnostic record.


The revised trace trial confirms 181.26 seconds of sleep with a complete,
loss-free trace and approximately 95.63 mA gauge-derived consumption. Display,
UFS and PCIe clock-disable transitions precede machine suspend, with no nonzero
device-PM callback result. This narrows the diagnosis but provides no autonomy
fix. The transient collector and RTC alarm are cleaned up; see the linked power
diagnostic record for measurement limits and the invalidated earlier trial.


A separate touch shutdown-notification candidate has now been manually built
and temporarily started. Its live build banner and IKCONFIG match the verified
candidate; USB SSH and charging work. The first unplugged trial now shows
the expected touch suspend/resume path and 181 seconds of deep sleep. The operator
confirmed normal touch response after wake; an autonomy improvement is not
established. This covers one suspend/resume cycle only. The power diagnostic record gives its exact
identity and experimental scope; this is not a production boot update.


### Suspend-only NPU bandwidth policy (2026-10-10)

The current lmi profile now stages a guarded userspace sleep hook for the
existing RPMh/reset-GPIO kernel. It selects powersave for the three reviewed
NPU devfreq bandwidth clients immediately before suspend and restores their
original performance targets on resume. A systemd-suspend.service ExecStopPost
drop-in retries recovery after a failed hook or sleep operation. Recovery does
not require the opt-in marker to remain present. There is no polling daemon.

The helper requires the exact reviewed kernel release/build identity, expected
bandwidth limits and targets, and an unused /dev/msm_npu. It saves recovery
state under root-only /run before writing any governor, rejects symlinks and
external policy changes, and attempts every client's restoration after an
individual failure. It changes no NPU clock, regulator, reset or frequency
limit. Other kernels and busy devices are skipped. The lmi-current installer
adds the opt-in; generic builds are not enabled by this change.

Three short trials support the policy: all-three isolation measured 49.247 mA
from the gauge, the immediate original-policy counter-check 86.561 mA, and a
bounded suspend-only hook 50.575 mA. Touchscreen and application scrolling
worked after wake. These are gauge estimates, not calibrated physical current
or overnight autonomy. Fifteen failure/recovery tests pass for this integration.
Production files are installed with awake governors unchanged and manual pre
rejected. The permanent hook passed a 181.258-second attended sleep cycle with
0.713 seconds awake (99.607% suspended), 2,497 uAh gauge loss and a 49.593 mA
gauge estimate. Original governors/targets were restored; the recovery state,
RTC alarm and trace instance were absent afterward, and Wi-Fi remained enabled.
No trace overruns or dropped events were reported.

One automatic cycle with the permanent NPU hook is now validated: deep
suspend began 900.419 seconds after the unplugged baseline, with 274.239
seconds suspended in the 1,202.132-second observation. The hook applied once
and restored the original policy once on wake; recovery state and RTC alarm
were absent. No forced suspend or RTC alarm was used. The unchanged 100%
capacity and charging return do not establish calibrated current or autonomy.
Multiple automatic cycles, night-long and fresh-image validation remain pending.

Removing the opt-in
prevents future applications; post/recover still restore any saved policy.
Residual consumption near 50 mA remains unresolved. No kernel build or flash
is required for this userspace change.


#### Wi-Fi isolation with the NPU correction active

A subsequent radio-off trial retained the permanent NPU sleep policy. The five
reviewed Wi-Fi supply/domain software use counts were zero before suspend.
It recorded 181.973 seconds, 0.710 seconds awake (99.610% suspended), and
2,535 uAh gauge loss: 50.150 mA estimated, versus 49.593 mA in the preceding
radio-enabled production trial. No visible reduction was demonstrated by
turning off Wi-Fi in these short intervals. This does not establish that Wi-Fi
has no cost during association, traffic or other conditions.

Original NPU governors/targets and enabled Wi-Fi were restored. The finite
collector exited successfully, the fallback timer was stopped, and RTC alarm,
trace instance and NPU recovery state were absent. Trace overruns and dropped
events were zero. Residual consumption near 50 mA remains unresolved; these
gauge readings are not independently calibrated physical current. No kernel
build or flash was performed, and no persistent radio setting was changed.


#### Longer observation interrupted by gauge wakeups

A planned thirty-minute observation ended its counter collection after
1,342.199 seconds (22 minutes 22 seconds), on the second msoc-delta gauge IRQ.
Only one diagnostic retry was permitted. The recorded unplugged, discharging
interval lost 25,731 uAh with 16.830 seconds awake (98.746% suspended), giving
a gauge quotient of 69.015 mA. This is an interrupted interval, not a completed
thirty-minute validation. It does not confirm that the approximately 50 mA
short-trial estimate persists, nor provide a matched longer original-policy
comparison or calibrated physical current.

The diagnostic retry contained an invalid D-Bus interface string and emitted
a GLib assertion. Its attempted-call marker does not establish a successful
forced re-suspend. Subsequent sleeps occurred through the existing power
policy; the last began after the collector had exited. Three NPU pre/post pairs
were observed through final reconnection, with original governors/targets
restored and no recovery state left. The collector ended successfully and its
alarm and trace instance were removed. Wi-Fi remained enabled.

The retry interface has been corrected in a private collector candidate; all
three D-Bus call interface arguments and seven safety cases pass host checks.
That candidate was not deployed or re-run. No NPU production hook, kernel,
radio or gauge configuration was changed. Sustained autonomy and the residual
consumer remain unresolved; longer gauge readings must not be replaced with
the more favorable short-trial value.


### BMS measurement qualification — 2026-10-10

A completed 721-second corrected-policy observation and an interrupted
620-second original-policy reference corroborate the NPU benefit: sleep
raw-counter rates were approximately 83–84 versus 145 mA, and instantaneous
wake readings approximately 49 versus 86 mA. This supports about 42% lower
readings within each method; neither method is an independently calibrated
physical ammeter. Software counters can be reprimed and use a different
capacity scale, so their reported mA values must not be treated as exact
physical consumption. The reference did not complete its planned 12 minutes.
Its cleanup ran twice and the second invocation failed on an already removed
timer; production-policy restoration was independently confirmed. Residual
standby consumption remains unresolved and a fresh image has not validated
this integration. See [the power diagnostic record](../../kernel/diagnostics/power/README.md) for segment values,
source qualifications, and restoration evidence.


### Next targeted power candidate — 2026-10-11

All four L3 frequency voters currently request their maximum under performance
governors. Source review supports a bounded suspend-only isolation at the
existing minimum, with original awake requests restored and the validated NPU
correction retained. Nineteen Linux restoration/guard tests pass. This remains
an uninstalled, unmeasured diagnostic candidate, not a confirmed residual-power
fix or a current image-profile change. See [the power diagnostic record](../../kernel/diagnostics/power/README.md).


### L3 candidate outcome — 2026-10-11

An attended first sleep segment with all four L3 requests at their existing
minimum showed no visible additional benefit beyond the NPU correction:
raw-counter rate 84.24 mA, instantaneous wake reading 50.292 mA. The collector
then double-counted prior wake metadata and ended before its three-minute
target. A reviewed detection guard passes seven cases plus the retained-log
replay, but has not been deployed. All original L3 policies were restored,
and the temporary hook, alarm and trace instance were removed. No permanent
L3 policy is adopted; see [the diagnostic record](../../kernel/diagnostics/power/README.md) for qualifications.


### CPU dynamic-governor usability — 2026-10-11

A temporary schedutil trial passed touch, application launch and scrolling,
with all original CPU limits preserved and original governors restored.
The preceding twenty-second probe confirmed dynamic frequency selection.
No consumption reduction is demonstrated yet; this candidate targets awake
operation before automatic suspension. No permanent CPU policy is installed.
See [the diagnostic record](../../kernel/diagnostics/power/README.md).


### CPU governor comparison completed — 2026-10-11

Two screen-off awake phases completed, with no suspend and identical CPU
limits. Schedutil gave about 4% lower gauge-counter rates, but instantaneous
medians were close (90.331 versus 89.355 mA). This small sequential difference
does not explain residual suspended drain; no permanent governor change
is adopted. Original policies were restored and the owned inhibitor removed.
The next source review concerns unconfigured core_ctl busy thresholds.
See [the diagnostic record](../../kernel/diagnostics/power/README.md).


### core_ctl mechanism verified — 2026-10-11

A twenty-second plugged probe changed only the larger CPU groups' busy
thresholds, retaining their minimum counts and all CPU frequency policies.
The three-core group reduced its active count to one at rest and returned
to three after verified restoration. No consumption benefit or deep-suspend
effect is established. Application validation precedes a battery comparison;
the candidate is not installed permanently.
See [the diagnostic record](../../kernel/diagnostics/power/README.md).


### core_ctl comparison closed — 2026-10-11

Applications and touch passed the temporary threshold trial. A complete
six-minute screen-off awake comparison confirmed reduced scheduler-active
core counts but no coherent consumption gain: gauge-counter rates increased
slightly while instantaneous current declined slightly. All original policies
were restored and the owned inhibitor removed. No permanent core_ctl policy
is adopted; this does not solve the residual deep-suspend drain.
See [the diagnostic record](../../kernel/diagnostics/power/README.md).


## Offline wall-clock recovery

See [clock](clock/README.md) for per-device RTC/UTC restoration. It changes
system time only and is not a battery-current correction.

## Offline candidate: bounded gauge read-order control

[The candidate](diagnostics/gauge-read-control-candidate/README.md) integrates
an injectable observer lifecycle with the balanced natural-wake read probe.
All 17 fake-backend tests pass on the host. It is not installed, armed or
validated on the handset, and is not included in the image/install path.
It makes no charger, calibration, governor, radio or suspend-policy changes.
The Linux adapter requires explicit --run and a separate reviewed arming
preflight; ordinary import/tests perform no device access. Eight callbacks
cap attempts, not duration. Compare only overlapping wake/timing context;
this tests read sensitivity, not calibrated current during suspension.

## Systematic peripheral standby audit

The [peripheral checklist](../../docs/validation/lmi-standby-peripheral-checklist-2026-10-20.md) separates inventory, awake snapshots, suspend traces and unresolved physical power states. Its companion driver coverage list retains every bound class from the selected bus inventory. No inventory row alone excludes a physical consumer.

The [grouped October 20 result](../../docs/validation/lmi-minimal-scope-result-2026-10-20.md) did not demonstrate a reduction in late filtered gauge samples. Hardware that was not actually isolated remains open; all controlled settings were restored.
