# Batterie : essais réalisés et prochaines pistes

État au 3 décembre 2026. Inventaire des archives accessibles, pas garantie que tous les essais historiques aient été retrouvés. Une case cochée signifie « essai réalisé », pas « problème résolu ». Les résultats sur appareil, les estimations et les hypothèses sont distingués. Ne pas contacter le téléphone pendant la campagne en cours.

## Essais réalisés

| État | Test et date | Build pour ce test | Résultat et amélioration constatée | À refaire ? |
|---|---|---|---|---|
| [x] | Référence LineageOS, nuit du 12 au 13 novembre | Non | 82 → 81 % affichés en 10 h 32 ; compteur aux bornes affecté par la charge. Trop peu précis pour établir des mA ou un facteur d'écart fiable. | Oui : bornes fiables |
| [x] | Mobian, éveillé écran éteint, Wi-Fi actif puis avion, novembre | Non | Environ 141 contre 138 mA relevés : différence non significative. Pas de gain Wi-Fi établi. | Après changement radio |
| [x] | Nuit Mobian, 12 novembre | Non | 69 → 46 % en 5 h 47, environ 3,97 points/h. État de suspension et conditions précises à revalider dans les captures ; estimation d'environ 104 mA avec 2 617 mAh, pas mesure directe. | Après correction |
| [x] | Veille témoin, Bluetooth bloqué, pilote Wi-Fi retiré, puis combinaison, 27–28 novembre | Non pour la comparaison ; noyau expérimental en service | Témoins ≈ 102–113 mA estimés ; Bluetooth ou Wi-Fi seuls ≈ 102 mA estimés. Combinaison ≈ 245 mA dans une seule phase : anomalie non attribuée et non répétée. Le retrait du pilote a entraîné un risque de panic dans d'autres essais : ne pas reproduire aveuglément. | Après correction radio sûre |
| [x] | UFS : délai de clock gating 150 → 50 ms, 29 novembre | Non | 9 crans MSOC/h contre 10–11 en témoins : pas de gain établi à la résolution de la jauge. | Après changement UFS |
| [x] | Modem PCIe : contrôle runtime `on` / `auto` / `on`, 30 novembre | Non | D0 → D3hot confirmé côté système ; 12 / 11 / 11 crans MSOC par heure. Aucun gain net mesurable. Ce test n'établit pas une coupure physique complète du modem. | Après changement modem réel |
| [x] | Logger arrêté puis PCIe `auto`, témoins intercalés, nuit du 1er au 2 décembre | Non | Archives locales : 229→216, 216→204, 204→192, 192→180, 180→168 crans MSOC sur cinq phases successives. Pas d'amélioration nette au regard de la résolution. Un état runtime ne prouve pas l'extinction électrique. | Après changement ciblé |
| [x] | `fwupd` et `power-profiles-daemon` arrêtés séparément, 2 décembre | Non | Environ 10 crans MSOC/h à chaque phase et aux témoins : aucun gain discernable. | Après modification des services |
| [x] | Témoins et arrêts séparés audio, Avahi, vnStat, 3 décembre | Non | Témoins 11, 10, 10, 10 crans MSOC/h ; audio 10, Avahi 10, vnStat 11. Aucun gain net discernable ; chaque facteur testé une seule fois. | Après changement significatif ou mesure plus précise |
| [x] | Vérification hors appareil des balises CPU–DDR du DTB archivé | Non | Les huit CPU portent les balises `3` / `3`, soit `QCOM_ICC_TAG_ACTIVE_ONLY`, malgré les `0` de la source archivée. Ne pas réappliquer ce changement sur ce DTB ; l'écart source/DTB reste à expliquer. | Vérifier à nouveau après changement de DTB |
| [x] | Mise en veille et réveils RTC | Oui : pilote RTC et menus candidats antérieurs | Réveils programmés utilisés sur plusieurs campagnes. Ne prouvent pas à eux seuls la résidence matérielle profonde. Les réveils USB ont connu des régressions : validation distincte nécessaire. | Après changement RTC ou noyau |
| [x] | PCIe global forcé / retrait de pilote, 2 décembre | Oui pour le noyau diagnostique ; réglage global testé | Erreurs AER, perte du modem ou panic selon l'essai. Aucun gain exploitable ; ne pas relancer cette manipulation à l'identique. | Non à identique |

Sources locales : `work/battery-diagnostic-kernel-20261124/RESULTAT-NUIT-20261128.md`, `work/battery-multitest-20261129-results/`, `work/modem-ab-results-20261130/`, `work/night-results-20261202/`, `docs/status/MOBIAN-2026-12-02.md`, `work/battery-comparison-20261112/lineage/RESULTAT-NUIT-20261113.md`.

### Répétitions identifiées dans les archives examinées

Les phases sont regroupées ci-dessous quand les bornes sont disponibles. Deux demi-heures consécutives d'une même phase ne sont pas deux répétitions indépendantes. Les témoins de dates différentes peuvent avoir été réalisés avec des noyaux ou conditions différents : ne pas les considérer interchangeables sans vérification.

| Test répété | Date | Nombre et résultats des phases retrouvées | À refaire ? |
|---|---|---|---|
| Témoin de veille, campagne radios | 27–28 novembre | Deux témoins : 217→206 et 162→152 crans MSOC, soit respectivement 11 et 10 crans en environ 1 h. Les phases Bluetooth, Wi-Fi et combinaison sont chacune un essai distinct. | Après correction ou changement significatif, avec témoin apparié. |
| Témoin de veille, campagne UFS | 29 novembre | Trois témoins d'environ 1 h : 11, 10 et 10 crans MSOC. Une phase clock gating à 9 crans ; une phase au rythme de réveil différent à 10 crans. | Pas la même comparaison sans changement de la politique UFS. |
| Témoin modem PCIe `on`, autour de `auto` | 30 novembre | Deux témoins `on` : 12 et 11 crans MSOC ; un essai `auto` : 11 crans. Durées environ 1 h chacune. | Seulement si une modification change effectivement l'état ou l'alimentation du modem. |
| Témoin de veille, logger et PCIe | Nuit du 1er au 2 décembre | Trois témoins : 229→216, 204→192, 180→168 ; logger arrêté : 216→204 ; PCIe `auto` : 192→180. Chaque phase regroupe deux demi-heures. | Après changement ciblé ; pas de gain net établi ici. |
| Témoin entre essais de services | 2 décembre | Témoins intercalés autour des phases `fwupd` et `power-profiles-daemon` : environ 10 crans/h ; nombre et bornes exacts à compléter depuis les journaux. | Après changement prouvé des services ou de leur activité. |
| Veille avec réveil RTC | Plusieurs campagnes, dont 27–28 novembre et 1er–2 décembre | Répétitions documentées, nombre total non encore établi ; la fréquence de réveil et le noyau peuvent différer. | Après modification du noyau, du RTC ou du réveil. |

Cette liste ne prétend pas compter tous les essais historiques : compléter dates et répétitions au fur et à mesure du dépouillement des archives, sans inventer de phases manquantes.

### Refaire après un changement ?

| Test réalisé | À refaire ? | Déclencheur précis |
|---|---|---|
| Référence LineageOS | Oui, une fois | Bornes du compteur fiables sur batterie ; la mesure passée ne suffit pas. |
| Éveillé, Wi-Fi actif / avion | Pas maintenant | Changement vérifié de pilote, firmware ou politique radio ayant un effet en état éveillé. |
| Nuit témoin Mobian | Oui, après correction matérielle ou de veille | Quantifier le gain final avec conditions et bornes comparables, pas répéter sans changement. |
| Bluetooth / Wi-Fi / combinaison | Pas à l'identique | Seulement si une modification ciblée change effectivement la gestion d'alimentation radio et que le chemin est sûr. Combinaison précédente anormale mais retrait du pilote risqué. |
| UFS clock gating | Pas maintenant | Modification effective du pilote ou de la politique UFS ; le test `auto_hibern8` est une autre hypothèse. |
| Modem PCIe on / auto | Pas maintenant | Nouveau pilote ou méthode prouvée modifiant l'alimentation physique ; D3hot seul ne suffit pas. |
| Logger et PCIe auto | Pas maintenant | Changement vérifié de l'observateur ou de la gestion du pont PCIe ; comparer seulement le facteur modifié. |
| fwupd et power-profiles-daemon | Pas maintenant | Version ou configuration de service modifiée et activité suspecte observée. |
| Réveils RTC | Après modification du noyau, du RTC ou des règles de réveil | Vérifier les bornes, le nombre de réveils et l'absence d'allumage intempestif. |
| Forçage PCIe global / retrait du pilote | Non à l'identique | Réexaminer seulement avec un correctif ciblé et un plan de récupération ; les anciens essais ont produit des incidents. |

## Dernière campagne analysée

| État | Test du 3 décembre | Build | Résultat |
|---|---|---|---|
| [x] | Témoins intercalés et arrêt de la pile audio, d'Avahi puis de vnStat | Aucun nouveau build | Témoins : 11 / 10 / 10 / 10 crans MSOC ; audio : 10 ; Avahi : 10 ; vnStat : 11. Aucun gain net discernable. Deux suspensions comptées par phase ; services restaurés. |

## Checklist des prochaines pistes

Comparer chaque facteur à un témoin avant et après, idéalement 1 à 2 h par phase dans des conditions de batterie et de température proches. Journaliser durée monotone, MSOC et miroir, charge, température, état réel du facteur et preuve de suspension. Ne pas appliquer automatiquement les manipulations risquées.

| État | Test à faire et intérêt | Build nécessaire ? | Résultat attendu / limite |
|---|---|---|---|
| [x] | Exploiter les résultats de la campagne du 3 décembre et vérifier la restauration des services | Non | Fait : aucun gain net discernable ; services restaurés. |
| [ ] | Vérifier les bornes de veille : journaux suspend/resume, réveils, durée et démarrages | Non si les journaux existent | Distinguer décharge en s2idle et temps éveillé. `s2idle` ne prouve pas à lui seul un effondrement matériel profond. |
| [ ] | Affiner la référence LineageOS avec compteur de charge local avant et après, sans charge entre les bornes | Non si lecture disponible localement | Établir un courant moyen comparable ; indiquer l'incertitude et l'effet du réveil. Ne pas reprendre comme preuve le calcul à partir d'un seul point affiché. |
| [ ] | Rechercher activité UFS et écritures en veille dans les captures ; comparer politiques Android/Mobian | Non pour l'analyse | Séparer réveils, collecte et accès périodiques ; aucun gain présumé. |
| [ ] | UFS : étudier séparément `auto_hibern8` et sa valeur effective, puis essai ciblé avec retour arrière si supporté | Pas si réglage fiable accessible ; sinon oui | Test distinct du clock gating déjà essayé ; vérifier unités et compatibilité, risque de stockage figé. Test supervisé avant toute phase longue. |
| [ ] | UFS : examiner la fuite potentielle de références d'horloges et le [correctif amont](https://patch.msgid.link/20260909053944.2827968-1-nitin.rawat@oss.qualcomm.com) | Oui pour corriger le pilote, après revue | La source locale active toutes les horloges dans `ufs_qcom_enable_lane_clks`, comme le code visé en amont. Une capture historique éveillée montre 12 474 références sur plusieurs horloges UFS ; une autre, après démarrage, en montre 1. Captures non appariées : effet en veille et lien causal non prouvés. Ne pas confondre avec l'essai `auto_hibern8`. |
| [ ] | PCIe : examiner une mise en veille ciblée du pont Wi-Fi et du périphérique, sans forcer le modem | Potentiellement oui | Uniquement après démonstration que le modem et la liaison restent stables. Comparer à témoin ; risque AER, perte de réseau ou redémarrage. Ne pas reproduire le forçage global. |
| [ ] | Modem : rechercher une vraie mise hors tension réversible, différente de `auto`/D3hot et du mode avion | Pas si mécanisme éprouvé ; sinon probablement oui | Comparaison contrôlée avec témoin seulement après plan de retour. Risque perte appels et modem ; ne pas assimiler mode avion à arrêt matériel. |
| [ ] | Audio : après résultats en cours, examiner états DAPM et alimentation du codec aux transitions | Non pour l'observation ; correctif éventuel oui | Déterminer si l'arrêt des services change réellement l'état du codec. Rail `vreg_s4a_1p8` partagé et `always-on` : ne pas le couper ni attribuer son compteur au seul audio. |
| [ ] | Écran : observer l'état réel panneau, DSI et domaine graphique écran éteint | Non pour les lectures disponibles ; correction éventuelle oui | Tester une seule modification réversible si une anomalie est prouvée. Risque écran noir ; prévoir récupération. |
| [ ] | Événements de réveil : IRQ tactiles, chargeur, capteurs, RTC et autres sources | Non si compteurs disponibles | Identifier les réveils réellement corrélés aux transitions ; les compteurs d'IRQ incluent aussi la reprise. Ne pas désactiver à l'aveugle l'entrée ou le réveil USB. |
| [ ] | Capteurs et processeurs auxiliaires : comparer leur état et l'activité réelle en veille | Non pour inventaire ; arrêt ciblé seulement si interface sûre, sinon build | ADSP/GPU signalés éteints dans un ancien inventaire : ne pas inférer leur état actuel. Tester un seul facteur, retour par redémarrage, sous supervision. |
| [ ] | Vérifier la correction NPU et ses votes dans la configuration actuellement démarrée | Non pour audit | Une amélioration historique n'établit pas l'état du noyau courant ; ne pas répéter un réglage déjà présent. |
| [ ] | Comparer DT et pilotes exacts Mobian/Lineage pour domaines RPMh, rails partagés, horloges et contrôleurs | Non pour revue ; correctif potentiel oui | Hypothèses seulement jusqu'à test : compteurs firmware nuls ou absents et absence d'événement de trace ne prouvent pas un état électrique. Aucun vote ni rail forcé. |
| [ ] | Jauge : vérifier disponibilité d'un compteur de charge cumulé et cohérence MSOC/capacité | Non | Un compteur exploitable améliorerait les mAh ; lecture 1 Hz ne mesure pas directement le courant durant la suspension. |

La valeur 2 617 mAh est une capacité apprise Android, pas une capacité physique certifiée. Avec cette hypothèse, un cran de MSOC sur 255 représente environ 10,3 mAh ; un essai d'une heure a donc une résolution grossière d'environ 10 mA par cran, avant erreurs et non-linéarité. Les petites différences entre phases ne constituent pas une preuve de gain.

Référence générale : [gestion runtime PM Linux](https://docs.kernel.org/power/runtime_pm.html), [états de veille Linux](https://docs.kernel.org/admin-guide/pm/sleep-states.html).
