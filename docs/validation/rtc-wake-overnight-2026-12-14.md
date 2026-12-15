# Relevé nocturne et comparaison des réveils RTC

## Nuit du 13 au 14 décembre : relevé terminé

Sur le noyau 7.3.7 utilisé lors de la campagne, le téléphone a été relevé sur batterie entre 20 h 32 min 54 s et 6 h 00 min 04 s, heure de Paris. La capacité affichée est passée de 77 à 55 %, et le MSOC brut de 196 à 141 sur 255 ; le miroir était cohérent aux deux bornes. Le statut indiquait `Discharging` aux deux bornes.

En supposant une capacité utile de 2 617 mAh et une relation linéaire avec le MSOC, cela représente environ 564 mAh et 60 mA sur 9 h 27 min. Il s'agit d'une estimation fondée sur la jauge, pas d'une intégration du courant. Dix réveils RTC ont été relevés ; le dernier était prévu à 6 h. Le relevé s'est terminé normalement.

Après la fin du relevé, le téléphone a été rebranché vers 6 h 55 : il affichait 53 % et `Charging`. L'intervalle de 6 h à ce rebranchement n'est pas couvert par le relevé.

La moyenne est inférieure aux observations récentes d'environ 81–82 mA, mais les conditions et températures diffèrent : ce résultat ne démontre ni l'effet d'un correctif ni le coût des réveils RTC.

## Comparaison A/B/A du 13 décembre : interrompue

L'essai prévu devait comparer une phase avec un réveil à une phase avec des réveils toutes les cinq minutes, puis répéter le témoin. Il a commencé à 17 h 08 à 85 %. Le premier réveil RTC a eu lieu vers 18 h 08, avec un MSOC de 218 à 207, soit environ 113 mAh en une heure selon la même hypothèse de capacité.

Le script s'est arrêté après ce réveil : la commande destinée à maintenir une fenêtre de reprise de dix secondes a échoué. Les phases B et A2 n'ont pas eu lieu et aucun coût par réveil ne peut être calculé. Le panneau était indiqué allumé au départ ; son état pendant la suspension n'est pas établi par cette seule observation. Une nouvelle tentative avec diagnostic de l'erreur est à valider avant toute conclusion.

## Comparaison A/B/A du 14 décembre : terminée, résultat non discriminant

Trois phases d'environ une heure, avec respectivement 1, 12 et 1 réveils, ont donné les deltas de MSOC brut 155 → 148, 148 → 142 et 142 → 135. Avec l'hypothèse de 2 617 mAh, cela correspond à environ 72, 62 et 72 mAh par phase. L'écart entre B et les témoins est d'un seul pas de jauge, soit environ 10 mAh : aucun surcoût des réveils n'est discernable. B et A2 commencent sous la plage de comparaison prévue de 60–85 %. Le panneau était indiqué allumé au départ et lors des lectures après réveil ; ces lectures ne prouvent pas son état pendant la suspension. La commande d'inhibition avait échoué au premier essai car logind traitait encore la suspension ; une nouvelle tentative bornée a permis de poursuivre cette campagne.

## Diagnostic de l'IRQ du 14 décembre : expérimental

Un noyau 7.3.7 expérimental active `CONFIG_PM_DEBUG` et `CONFIG_PM_SLEEP_DEBUG`, et expose `/sys/power/pm_wakeup_irq`. Il a été démarré temporairement ; son image et son menu ne sont pas validés pour flash. Le chargeur RTC habituel refuse cette empreinte de noyau ; le module RTC a été chargé avec un chargeur temporaire vérifiant l'identité du noyau, l'empreinte du module et l'heure.

Entre 17 h 01 et 20 h 01, écran confirmé éteint au départ, six réveils RTC sur six ont rapporté l'IRQ 299, nommée `pm8xxx_rtc_alarm` dans `/proc/interrupts`. Le panneau était indiqué allumé après chacun des réveils. La batterie est passée de 73 à 64 % et le MSOC brut de 186 à 163, soit environ 236 mAh ou 79 mA en moyenne selon l'hypothèse de capacité ci-dessus. Ce n'est pas une mesure intégrée du courant.

Une autre observation, après une veille interrompue au branchement USB, rapportait l'IRQ 134, nommée `cc-state-change`. Les numéros d'IRQ sont propres à ce démarrage et ne doivent pas être codés en dur. Une lecture sous l'utilisateur Mobian a confirmé l'accès à l'interface et à `/proc/interrupts` sans privilèges sur ce boot.

Limite importante : le noyau expose la première IRQ enregistrée, ce qui ne prouve pas l'absence d'une autre cause simultanée. Le réveil par Marche et les événements simultanés restent à qualifier. Il n'y a pas de correctif écran validé et il serait prématuré de supprimer son allumage en se fondant uniquement sur cette valeur.

## Observation du signal de reprise, 15 décembre

Une observation passive, sans changement de la politique d'écran, a capturé une suspension RTC avec le panneau éteint au départ. Au signal `PrepareForSleep(false)`, l'observateur a lu l'IRQ 299 et le panneau était encore indiqué éteint ; le premier état `On` a été lu environ 53 ms après cet échantillon. Une IRQ tactile supplémentaire a été comptée, sans nouvel événement de contact ni appui Marche observé dans la fenêtre capturée. Ces données ne prouvent pas qu'aucun contact n'était déjà actif ni qu'aucune cause simultanée n'existait.

Un moniteur du bus de session a aussi capturé le signal Phosh `WakeUpScreen`. Son horodatage utilise une autre horloge que l'observateur du panneau : la capture ne démontre pas à elle seule l'ordre exact ni une causalité. Phosh et le démon GSD possèdent tous deux des chemins de réactivation de l'affichage ; aucun filtre n'a été activé. Les observateurs temporaires ont été arrêtés.
