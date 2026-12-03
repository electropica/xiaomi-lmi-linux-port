# Linux 7.3 port: preparation status

This is an experimental source-port effort for the POCO F2 Pro (`lmi`), separate from the working 7.2.12 installation. **It is not a validated image and must not be flashed based on this document.** No successful 7.3 build, boot, or hardware test has been established here.

## Source and initial preparation

- The Linux 7.3.7 upstream source archive was downloaded from kernel.org. Its SHA-256 is `c4cbb90c12f90d59e49320b9ab0b5e7b7de0c15dd56ede5bc0c81ba16b30e59d`, matching kernel.org's published checksum. The checksum comparison is not a verification of a release signing key.
- The candidate was assembled in an isolated local source tree. The 7.2.12 baseline configuration and previously used DTB were retained as separate inputs, not assumed compatible with 7.3.7.
- The downstream fuel-gauge and PM8150B charger source files and the TFA98xx amplifier source were copied from the retained working-source tree. Camera sensor matching, Qualcomm audio, the experimental volatile RTC offset and Type-C wake/resynchronization patches were applied to the candidate. Their compatibility and behavior under 7.3 remain unproven.
- The upstream UFS lane-clock fix `f07317a8d57f382ec505597816271dd72ffa20c7` was applied to the candidate after a no-fuzz dry run. This targets a plausible clock-reference leak; any battery improvement remains unmeasured. See the [battery checklist](BATTERIE-CHECKLIST-2026-12-03.md).

## Outstanding gates

1. Establish a complete, reviewable source and patch manifest; the historical 7.2.12 reconstruction was not proven fully reproducible from upstream sources alone.
2. Resolve compiler and configuration changes and build the kernel and matching RTC module. Do not reuse the 7.2 module on the 7.3 kernel.
3. Check DTB and firmware compatibility, the boot menu, and a known-good recovery path. The earlier DTB is an input for evaluation, not proof of compatibility.
4. First boot temporarily, then separately verify storage integrity, charging, camera, audio, USB wake, RTC, suspend/resume and battery behavior. Only observed results should be recorded as working.

The current working kernel and recovery remain the reference until those checks pass. No permanent deployment is authorized by the existence of these preparations.
