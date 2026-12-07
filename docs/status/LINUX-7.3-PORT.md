# Linux 7.3 port: état et historique

Le noyau **7.3.7 a depuis été compilé et démarré sur le téléphone**. Un menu 7.3 est installé ; des variantes expérimentales ont également été démarrées temporairement. Pour les fonctions observées et les limites, voir [l’état du téléphone](LINUX-7.3-HANDSET.md) et la [checklist batterie](BATTERIE-CHECKLIST-2026-12-03.md).

La recette complète, de la source jusqu’à l’image installée, n’est pas encore vérifiée de manière indépendante. Ce document ne permet pas de déclarer une image quelconque prête à flasher.

## Préparation initiale — archive

- The Linux 7.3.7 upstream source archive was downloaded from kernel.org. Its SHA-256 is `c4cbb90c12f90d59e49320b9ab0b5e7b7de0c15dd56ede5bc0c81ba16b30e59d`, matching kernel.org's published checksum. The checksum comparison is not a verification of a release signing key.
- The candidate was assembled in an isolated local source tree. The 7.2.12 baseline configuration and previously used DTB were retained as separate inputs, not assumed compatible with 7.3.7.
- The downstream fuel-gauge and PM8150B charger source files and the TFA98xx amplifier source were copied from the retained working-source tree. Camera sensor matching, Qualcomm audio, the experimental volatile RTC offset and Type-C wake/resynchronization patches were applied to the candidate. Their compatibility and behavior under 7.3 remain unproven.
- The upstream UFS lane-clock fix `f07317a8d57f382ec505597816271dd72ffa20c7` was applied to the initial candidate after a no-fuzz dry run. Later 7.3 discharge estimates are lower than historical 7.2 observations, but the improvement has not been attributed to this patch. See the [battery checklist](BATTERIE-CHECKLIST-2026-12-03.md).

## Vérifications initialement prévues — archive

La liste suivante décrit le plan initial ; plusieurs étapes de compilation et de démarrage ont depuis été réalisées. Elle ne constitue pas un état à jour.

1. Establish a complete, reviewable source and patch manifest; the historical 7.2.12 reconstruction was not proven fully reproducible from upstream sources alone.
2. Resolve compiler and configuration changes and build the kernel and matching RTC module. Do not reuse the 7.2 module on the 7.3 kernel.
3. Check DTB and firmware compatibility, the boot menu, and a known-good recovery path. The earlier DTB is an input for evaluation, not proof of compatibility.
4. First boot temporarily, then separately verify storage integrity, charging, camera, audio, USB wake, RTC, suspend/resume and battery behavior. Only observed results should be recorded as working.

Pour la suite, identifier précisément les sources, correctifs, configuration, DTB et modules du noyau effectivement testé et conserver un retour fonctionnel.
