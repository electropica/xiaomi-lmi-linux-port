# Linux 7.3 handset checkpoint

The experimental Linux 7.3.7 menu has been installed persistently on the test device. Its source provenance and build inputs are not yet a complete, independently reproducible recipe; do not treat these patches or the image as a general release.

**Lecture rapide :** l’écran, le tactile, le Wi-Fi et le son ont fonctionné ; la caméra arrière reste intermittente. La caméra avant et son mécanisme ont été essayés sous supervision avec une image reconnaissable. La veille RTC fonctionne lors des essais, mais un ancien blocage prolongé n’est pas expliqué. Voir [l’accueil](../../README.md) et la [checklist batterie](BATTERIE-CHECKLIST-2026-12-03.md) pour les résultats récents ; les détails ci-dessous correspondent aux observations initiales de ce document.

## Résultats récents de veille

Sur la journée du 7 décembre, le niveau affiché est passé de 77 à 59 % entre 6 h 54 et 16 h 56. La variation de MSOC correspond à environ **49 mA estimés**, avec une capacité apprise supposée de 2 617 mAh. Un ancien relevé 7.2 de 11 h 26 donnait environ **106 mA estimés**. Les deux valeurs viennent de la jauge : elles montrent une baisse observée, sans identifier à elles seules la modification responsable.

Douze suspensions réussies ont été comptées entre l’essai court et le retour, sans échec au compteur. Lors de la nuit précédente, un réveil manuel a provoqué une extinction demandée à tort par le garde de sécurité ; le script du jour s’est ensuite arrêté normalement au retour. Le seuil de 10 % n’est vérifié qu’aux réveils RTC et ne protège pas contre un blocage. [Détails et comparaisons](BATTERIE-CHECKLIST-2026-12-03.md).

## Observed on the device

- The display, touchscreen and Wi-Fi work. Touch required both the board GPI execution-environment offset and the previously used lmi-specific touchscreen power sequence and contact handling. The Wi-Fi reprobe helper was adjusted for 7.3.7.
- Speaker playback worked during the test. The audio startup helper was adjusted for 7.3.7; further playback validation remains necessary.
- Rear camera produced a preview and photos. Preview sometimes goes black after closing the application or deleting photos; restarting PipeWire has restored it temporarily. Some saved photos have displaced and rotated image sections. Causes are unconfirmed.
- The RTC module loaded after system-time synchronization. A supervised 15-minute sleep and several 3- and 5-minute RTC cycles completed. These observations do not prove unattended reliability.

## Battery and reliability — observations initiales

The daytime baseline ended prematurely: the last complete observation was at 11:39, after a successful RTC wake, with the displayed battery at 81%. The phone was later unresponsive and the battery was around 21% after restart. The exact failure point and cause remain unknown; no useful persistent crash trace was available. A software threshold cannot protect the battery while the system is locked. Do not rely on an unattended campaign until the failure and recovery strategy are understood.

On one 85% to 81% segment, the raw gauge delta corresponds to roughly 92 mA using a 2617 mAh learned capacity; an earlier 7.2 baseline was about 102 mA. The small difference is not conclusive given gauge quantization and differing conditions.

The patches in `kernel/experimental/linux7/patches/linux737/` document the touchscreen-related source changes. The device tree, remaining patches, build environment, firmware and boot packaging must be independently identified and verified before claiming a reproducible build. Hardware testing and recovery planning remain essential.
