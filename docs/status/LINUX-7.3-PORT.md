# Linux 7.3 port: status and history

The **7.3.7 kernel has since been compiled and booted on the phone**. A 7.3 menu is installed; experimental variants have also been temporarily booted. For the observed functions and the limits, see [the phone status](LINUX-7.3-HANDSET.md) and the [battery checklist](BATTERIE-CHECKLIST-2026-12-03.md).

The complete recipe, from the source through to the installed image, has not yet been independently verified. This document does not make it possible to declare any given image ready to flash.

## Initial preparation — archive

- The Linux 7.3.7 upstream source archive was downloaded from kernel.org. Its SHA-256 is `c4cbb90c12f90d59e49320b9ab0b5e7b7de0c15dd56ede5bc0c81ba16b30e59d`, matching kernel.org's published checksum. The checksum comparison is not a verification of a release signing key.
- The candidate was assembled in an isolated local source tree. The 7.2.12 baseline configuration and previously used DTB were retained as separate inputs, not assumed compatible with 7.3.7.
- The downstream fuel-gauge and PM8150B charger source files and the TFA98xx amplifier source were copied from the retained working-source tree. Camera sensor matching, Qualcomm audio, the experimental volatile RTC offset and Type-C wake/resynchronization patches were applied to the candidate. Their compatibility and behavior under 7.3 remain unproven.
- The upstream UFS lane-clock fix `f07317a8d57f382ec505597816271dd72ffa20c7` was applied to the initial candidate after a no-fuzz dry run. Later 7.3 discharge estimates are lower than historical 7.2 observations, but the improvement has not been attributed to this patch. See the [battery checklist](BATTERIE-CHECKLIST-2026-12-03.md).

## Checks originally planned — archive

The following list describes the initial plan; several compilation and boot steps have since been carried out. It is not a current status.

1. Establish a complete, reviewable source and patch manifest; the historical 7.2.12 reconstruction was not proven fully reproducible from upstream sources alone.
2. Resolve compiler and configuration changes and build the kernel and matching RTC module. Do not reuse the 7.2 module on the 7.3 kernel.
3. Check DTB and firmware compatibility, the boot menu, and a known-good recovery path. The earlier DTB is an input for evaluation, not proof of compatibility.
4. First boot temporarily, then separately verify storage integrity, charging, camera, audio, USB wake, RTC, suspend/resume and battery behavior. Only observed results should be recorded as working.

For what follows, precisely identify the sources, patches, configuration, DTB and kernel modules actually tested, and keep a functional rollback.