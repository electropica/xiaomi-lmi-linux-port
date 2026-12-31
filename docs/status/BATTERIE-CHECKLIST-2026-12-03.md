# Batterie : essais réalisés et prochaines pistes

> **Historique jusqu’à Linux 7.3.7** : les résultats et priorités ci-dessous doivent être réévalués sous 7.4. Voir [l’état du noyau actuel](../kernels/linux-7.4/README.md).

Mise à jour : 17 décembre 2026. Inventaire des archives accessibles, sans garantie que tous les essais historiques aient été retrouvés. Une case cochée signifie « essai réalisé », pas « problème résolu ». Les résultats sur appareil, les estimations et les hypothèses sont distingués.

**Changement de noyau :** les essais réalisés avant 7.3 sont historiques et ne valident pas le noyau actuel. Leurs résultats restent utiles pour guider les vérifications, mais leur statut ne doit pas être interprété comme un test réussi sur 7.3.

## Résultats récents et priorités

### Ordre des prochains essais

| Priorité | Test et question | Build nécessaire ? | État / règle de décision |
|---|---|---|---|
| 1 | Exploiter la capture du 15 décembre : chronologie du premier réveil RTC et signal Phosh | Noyau de diagnostic `PM_DEBUG` démarré temporairement | Fait : IRQ RTC disponible au signal logind, panneau éteint puis indiqué allumé environ 53 ms après la lecture. `WakeUpScreen` a été capturé sur une autre horloge ; causalité et absence de cause simultanée non démontrées. |
| 2 | Réveil écran : qualifier Marche, tactile et événements simultanés autour du réveil | Pas de nouveau noyau si celui de diagnostic reste démarré | Première capture passive RTC réalisée ; les cas d'interaction et les causes simultanées restent à tester. Ne pas supprimer l'allumage en cas de doute. Une IRQ tactile n'est pas nécessairement un contact. |
| 3 | S5A : comparer `AUTO` et `FAST` | DTB et menu expérimentaux temporaires ; aucune recompilation noyau pour changer le mode | Terminé : `FAST` ≈ 79 / `AUTO` ≈ 113 / second témoin `FAST` ≈ 102 mA estimés. Aucun gain AUTO visible ; variabilité et températures différentes empêchent une attribution précise. Conserver FAST et ne pas répéter à l'identique. [Détails](../validation/s5a-mode-2026-12-15.md). |
| 4 | S6A : comparer `AUTO` et `FAST` | DTB expérimental ; essai réalisé | AUTO : 15 crans sur 2 h, environ 77 mA estimés ; témoins FAST antérieurs environ 79 et 103 mA, conditions différentes. Gain non établi. Rail partagé avec UFS : stabilité prolongée non prouvée. [Détails](../validation/s6a-audio-2026-12-17.md). |
| 5 | Référence LineageOS : compteur de charge sur une durée connue | Non si lecture locale disponible | Refaire uniquement avec deux bornes fiables sans câble ; l'ancien résultat à un point ne suffit pas. |
| 6 | Audio : comparer la veille sans lecture volontaire et après lecture | Pas de nouveau noyau pour les premières phases | Témoin FAST réalisé : 158 → 142 crans en environ 2 h, 23 → 17 °C ; préparation audio automatique au démarrage. Phase après lecture en cours : ne pas anticiper son résultat. Sons d’événements coupés temporairement pendant les mesures. |
| 7 | Capacité apprise : vérifier la proposition existante | Inventaire sans build ; exposition potentiellement avec correctif noyau | [Brouillon SDAM et tests synthétiques](../../kernel/diagnostics/gauge-counter-review/README.md) déjà préparés, non compilés ni testés sur appareil. Vérifier la branche Lineage réellement utilisée, le fournisseur, les unités et la persistance ; ne pas écrire ni recalibrer la jauge. |

Les comparaisons Wi-Fi/avion, les arrêts `udisks2` et `switcheroo-control`, et l'essai UFS `auto_hibern8` ont déjà été réalisés : ne pas les refaire à l'identique sans changement ciblé. Après chaque modification pertinente, garder le témoin et indiquer les essais rendus à nouveau nécessaires.

### Résultats du 14 au 15 décembre

| État | Test | Noyau / build | Résultat et amélioration observée | À refaire ? |
|---|---|---|---|---|
| [x] | Coût des réveils RTC, 14 décembre : 1 / 12 / 1 par heure | 7.3.7, sans nouveau build | MSOC brut perdu : 7 / 6 / 7 crans ; environ 72 / 62 / 72 mAh estimés. Écart inférieur à la résolution de la jauge ; phases B et A2 débutées sous 60 %. | Pas à l'identique ; seulement si la politique d'écran, radio ou RTC change. |
| [x] | Comparaison RTC 1 / 12 / 1 puis surveillance, nuit du 14 au 15 | 7.3.7 diagnostic `PM_DEBUG` temporaire | 8 / 8 / 7 crans ; 21 IRQ RTC relevées, écran indiqué allumé après chaque réveil. Toute la période : 180 → 115 crans en 9 h 11, ≈ 73 mA estimés. | Pas à l'identique sans correction ; les IRQ incluent les reprises et ne mesurent pas l'énergie. |
| [x] | IRQ de réveil : RTC et branchement USB, 14 décembre | `PM_DEBUG` temporaire ; aucun flash | 6/6 réveils RTC rapportent `pm8xxx_rtc_alarm` ; un branchement rapporte `cc-state-change`. L'interface donne la première IRQ et ne prouve pas l'absence de causes simultanées. | Tester Marche et les événements simultanés avant utilisation dans un filtre écran. |

Les estimations ci-dessous utilisent toutes le MSOC brut sur 255 crans et la même capacité apprise de 2 617 mAh. Elles ne constituent pas une mesure électrique indépendante.

| État | Test | Noyau / build | Résultat et amélioration observée | À refaire ? |
|---|---|---|---|---|
| [x] | Journée du 3 décembre, 06 h 33–18 h, 80 → 34 % | 7.2.12 | 205 → 87 crans en 11 h 26 : **≈ 106 mA**. Témoins et essais de services. | Non à l'identique ; conserver comme référence historique. |
| [x] | Tranche comparable du 3 décembre, 40 → 34 % | 7.2.12 | 101 → 87 crans en 1 h 24 : **≈ 102 mA**. | Non à l'identique. |
| [x] | Nuit du 4 au 5 décembre, tranche 40 → 34 % | 7.3.7 | 101 → 85 crans en 3 h 01 : **≈ 55 mA**. Wi-Fi et Bluetooth non bloqués aux bornes, comme dans la comparaison archivée ; autres conditions non entièrement appariées. | Non à l'identique ; analyser les changements effectifs entre noyaux. |
| [x] | Nuit du 6 au 7 décembre, portion 91 → 76 % | 7.3.7 expérimental caméra | 234 → 195 crans en environ 6 h : **≈ 67 mA**. Le réveil manuel a déclenché à tort une extinction par le garde de secours ; il ne s'agit pas d'un crash noyau démontré. | Ne pas relancer l'ancien garde. |
| [x] | Journée du 7 décembre, 06 h 54–16 h 56, 77 → 59 % | 7.3.7, après redémarrage | 198 → 150 crans en environ 10 h 02 : **≈ 49 mA** ; dix suspensions supplémentaires réussies sur cette plage, sans échec au compteur. Dernière borne après rebranchement déjà en charge : exclue du calcul. | Non à l'identique ; chercher la cause de l'écart avec 7.2. |
| [x] | Nuit du 7 au 8 décembre, 20 h 55–06 h, 100 → 75 % | 7.3.7 | 255 → 193 crans en environ 9 h 05 : **≈ 70 mA** ; 11 suspensions réussies, zéro échec compté. La jauge affichait encore 100 % à 242 crans ; le palier initial complique l'interprétation. | Comparer les périodes de niveau de charge proche avant de décider d'un essai. |
| [x] | Journée du 8 décembre, 06 h 11–17 h 13, 78 → 54 % | 7.3.7 | 199 → 138 crans en 11 h 02 : **≈ 57 mA** ; température 18 → 13 °C. 13 suspensions réussies sur la campagne complète, essai court et réveil au rebranchement compris ; zéro échec compté. La borne suivante était déjà en charge et est exclue du calcul. | Pas de répétition identique sans nouvelle hypothèse ; comparer les conditions et changements. |
| [x] | Journée du 9 décembre, 06 h 16–18 h, 82 → 54 % | 7.3.7 ; classification RTC corrigée | 210 → 137 crans en environ 11 h 44 : **≈ 64 mA** ; température 15 → 10 °C ; 13 suspensions réussies et zéro échec compté. | Pas de répétition identique sans nouvelle hypothèse. |
| [x] | Nuit du 9 au 10 décembre, 18 h 50–05 h 52, 57 → 34 % | 7.3.7 ; classification RTC corrigée | 146 → 85 crans en environ 11 h 02 : **≈ 57 mA**, soit environ **626 mAh estimés**. La lecture après rebranchement est exclue du calcul. | Pas de répétition identique sans nouvelle hypothèse. |
| [x] | Témoins et arrêts séparés `udisks2` et `switcheroo-control`, 11 décembre | 7.3.7 ; aucun nouveau build | Phases de 1 h 30 : témoin A **9 crans**, `udisks2` arrêté **9**, témoin B **10**, `switcheroo-control` arrêté **10**, témoin C **9**. Services inactifs aux bornes de leurs phases, restaurés et actifs au retour ; aucun gain net discernable à cette résolution. | Seulement si activité ou fonctionnement du service change de manière ciblée ; les lectures aux bornes n'établissent pas l'absence de toute réactivation entre elles. |
| [x] | Comparaison UFS A/B/A, 9–12 décembre | 7.3.7 : correctif de références d'horloges présent, retiré temporairement, puis présent | Avec : 146 → 85 crans en 11 h 02, **≈ 57 mA** (13 → 17 °C). Sans : 167 → 101 en 6 h 55, **≈ 98 mA** (22 → 14 °C). Avec : 162 → 106 en 7 h 01, **≈ 82 mA** (18 → 19 °C). Bornes en décharge et miroirs cohérents ; réveils RTC inclus. | La tendance favorise le correctif, mais les témoins varient de 25 mA et les conditions diffèrent ; ne pas attribuer précisément tout l'écart à UFS. |
| [x] | Réveil anticipé au retour du 7 décembre | Script de journée corrigé | Arrêt normal du relevé sans extinction ; service inactif au retour. | Refaire uniquement si le script ou les règles de réveil changent. |

Dans les captures de début et fin des deux derniers essais UFS, les comptes `enable` et `prepare` de trois horloges `gcc_ufs_phy_*_symbol_*` passent de **966 à 973 sans correctif**, contre **2 à 2 avec correctif**. Ce sont des comptes de références noyau relevés au réveil, et les temps depuis démarrage diffèrent : ils appuient l'effet attendu sur les références sans mesurer l'alimentation matérielle en veille ni les mA attribuables à UFS.

Le 13 décembre, une trace de deux minutes sur le noyau corrigé rapporte `UFS_SLEEP_PWR_MODE` et `UIC_LINK_HIBERN8_STATE` à la suspension, puis une sortie de Hibern8 sans erreur à la reprise. La suspension est comptée réussie et la trace ne signale aucune perte. Cela décrit les états du pilote aux transitions, sans mesure électrique ni garantie sur chaque instant de la veille.

Une seconde trace de deux minutes le 13 décembre montre les callbacks d'entrée et de reprise des composants MDSS, DPU et DSI, terminés avec `err=0` ; la suspension est comptée réussie et aucune perte de trace n'est signalée. Cela ne démontre ni l'extinction électrique du panneau et des rails ni leur consommation. L'instance de trace a été retirée après l'essai.

Une trace de 30 minutes le même jour montre les événements noyau de désactivation puis de réactivation de `vreg_l5a_0p875`, `vreg_l9a_1p2` et `vreg_l11c_3p3` autour de la suspension ; le rail UFS `vreg_l17a_3p0` présente aussi ces événements. Plusieurs sont partagés : le résumé des régulateurs observé au réveil ne permet pas d'attribuer la transition à un client ni de mesurer leur courant. Aucune perte de trace signalée ; sortie RTC réussie. Ne pas généraliser à partir d'une capture antérieure sans ces événements.

Le 13 décembre, deux traces PSCI montrent une demande `0x4100c244` qui couvre environ deux minutes de s2idle. Le compteur `S2idle` du domaine CPU passe de 26 à 27, sans nouveau rejet dans la fenêtre ; les traces ne contiennent pas le code de retour du firmware et ne mesurent pas la résidence électrique. Par ailleurs, les neuf réveils nocturnes examinés s'accompagnent chacun d'un message d'initialisation du firmware Wi-Fi ; une réassociation est aussi observée après un réveil. Le coût énergétique des réveils et de ces relances reste à mesurer, sans confondre cela avec les essais Wi-Fi activé/coupé déjà réalisés.

Le 13 décembre, l'essai `auto_hibern8` à 10 ms a duré une heure sur batterie : **142 → 133 crans**, soit environ **92 mA estimés**, sans gain visible face aux témoins récents à 150 ms (81–82 mA). La valeur d'origine de 150 ms a été restaurée et relue ; un test d'écriture/lecture de 1 Mio a réussi. Le secours était armé avant modification. La lecture de `auto_hibern8` peut réveiller le contrôleur UFS et ne doit pas être répétée dans le collecteur de veille.

Ces observations montrent une baisse nette de la décharge estimée dans plusieurs relevés après le passage à 7.3. Elles n'identifient pas encore la modification responsable : noyau, DTB, services et état de la jauge peuvent différer. La capacité apprise n'est pas une mesure certifiée de la batterie.

**Priorité actuelle :** comparer les images/DTB et les captures de veille 7.2 et 7.3, notamment UFS et horloges, interruptions et services ; exploiter les tests déjà faits avant d'en proposer de nouveaux. L'absence de gain observé sur un facteur en 7.2 reste informative, mais ne prouve pas automatiquement son effet en 7.3.

La journée du 7 décembre et la nuit suivante affichent une proportion de suspension voisine (99,87 % et 99,86 % selon les horloges système). Les radios étaient non bloquées et les mêmes services contrôlés actifs aux bornes. La température de la batterie était de 18 → 19 °C le jour et 24 → 17 °C la nuit ; le niveau initial et le palier de jauge diffèrent également. Les interruptions relevées incluent reprises et collecte et n'attribuent pas l'écart à un périphérique.

**Sécurité des relevés autonomes :** sur erreur, le script de journée ne possède plus de garde indépendant d'extinction ; le seuil de 10 % n'est contrôlé qu'aux réveils RTC. Une panne ou un blocage peut donc empêcher l'arrêt au seuil. Ne pas annoncer une protection garantie.

La campagne du 11 décembre s'est terminée à 18 h à 29 % ; le téléphone a été rebranché plus tard. Le contrôle automatique du seuil n'était plus actif après la fin de la campagne : ne pas le présenter comme une protection jusqu'au rebranchement.

**Classification RTC :** le 9 décembre, l'horloge du RTC était mesurée environ 8–9 secondes en avance sur l'heure système. Une ancienne version comparait l'alarme RTC à cette dernière et a arrêté un relevé à tort. La version expérimentale compare l'alarme à l'heure du RTC ; deux réveils courts, puis les réveils programmés d'une journée et d'une nuit ont été observés. Le comportement lors d'un réveil manuel anticipé reste à confirmer ; ce correctif ne règle pas à lui seul l'écart des horloges.

Sources locales : `work/day-sleep-20261201/RESULTATS-JOURNEE-20261203.md`, `work/day-sleep-20261201/COMPARAISON-VEILLE-737-20261205.md`, `work/day-sleep-20261201/results-night-baseline-20261206/`, `work/day-sleep-20261201/results-day-baseline-20261207/` et `work/ufs-single-factor-ab-20261205/COMPARAISON-NUITS.md` (captures privées, hors dépôt public).

## Historique des essais réalisés avant la mise à jour 7.3

Ces lignes conservent les résultats obtenus sur les configurations de l’époque. Elles ne constituent pas une validation du noyau 7.3.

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

## Détail historique : campagne du 3 décembre

| État | Test du 3 décembre | Build | Résultat |
|---|---|---|---|
| [x] | Témoins intercalés et arrêt de la pile audio, d'Avahi puis de vnStat | Aucun nouveau build | Témoins : 11 / 10 / 10 / 10 crans MSOC ; audio : 10 ; Avahi : 10 ; vnStat : 11. Aucun gain net discernable. Deux suspensions comptées par phase ; services restaurés. |

## Checklist des prochaines pistes

Comparer chaque facteur à un témoin avant et après, idéalement 1 à 2 h par phase dans des conditions de batterie et de température proches. Journaliser durée monotone, MSOC et miroir, charge, température, état réel du facteur et preuve de suspension. Ne pas appliquer automatiquement les manipulations risquées.

| État | Test à faire et intérêt | Build nécessaire ? | Résultat attendu / limite |
|---|---|---|---|
| [x] | Exploiter les résultats de la campagne du 3 décembre et vérifier la restauration des services | Non | Fait : aucun gain net discernable ; services restaurés. |
| [x] | Vérifier les bornes de veille de la journée du 7 décembre | Non | Compteur de suspensions réussies 1 → 11 sur la plage de comparaison, puis 12 au retour ; aucun échec compté. Ces compteurs ne mesurent pas la résidence matérielle profonde. Réexaminer après changement du noyau ou du RTC. |
| [ ] | Affiner la référence LineageOS avec compteur de charge local avant et après, sans charge entre les bornes | Non si lecture disponible localement | Établir un courant moyen comparable ; indiquer l'incertitude et l'effet du réveil. Ne pas reprendre comme preuve le calcul à partir d'un seul point affiché. |
| [ ] | Rechercher activité UFS et écritures en veille dans les captures ; comparer politiques Android/Mobian | Non pour l'analyse | Séparer réveils, collecte et accès périodiques ; aucun gain présumé. |
| [x] | UFS : essai ciblé `auto_hibern8` à 10 ms, 13 décembre | Non | Essai sur batterie pendant une heure : pas de gain visible ; retour à 150 ms confirmé. Ne pas répéter à l'identique sans nouvelle hypothèse. |
| [x] | UFS : examiner la fuite potentielle de références d'horloges et le [correctif amont](https://patch.msgid.link/20260909053944.2827968-1-nitin.rawat@oss.qualcomm.com) | Correctif présent sur le noyau 7.3.7 de référence ; build séparé pour l'essai sans correctif | Comparaison A/B/A et comptes de références documentés plus haut. La tendance favorise le correctif ; son gain électrique propre n'est pas isolé. Ne pas confondre avec `auto_hibern8`. |
| [ ] | PCIe : examiner une mise en veille ciblée du pont Wi-Fi et du périphérique, sans forcer le modem | Potentiellement oui | Uniquement après démonstration que le modem et la liaison restent stables. Comparer à témoin ; risque AER, perte de réseau ou redémarrage. Ne pas reproduire le forçage global. |
| [ ] | Modem : rechercher une vraie mise hors tension réversible, différente de `auto`/D3hot et du mode avion | Pas si mécanisme éprouvé ; sinon probablement oui | Comparaison contrôlée avec témoin seulement après plan de retour. Risque perte appels et modem ; ne pas assimiler mode avion à arrêt matériel. |
| [ ] | Audio : après résultats en cours, examiner états DAPM et alimentation du codec aux transitions | Non pour l'observation ; correctif éventuel oui | Déterminer si l'arrêt des services change réellement l'état du codec. Rail `vreg_s4a_1p8` partagé et `always-on` : ne pas le couper ni attribuer son compteur au seul audio. |
| [ ] | Écran : observer l'état réel panneau, DSI et domaine graphique écran éteint | Non pour les lectures disponibles ; correction éventuelle oui | Tester une seule modification réversible si une anomalie est prouvée. Risque écran noir ; prévoir récupération. |
| [ ] | Événements de réveil : IRQ tactiles, chargeur, capteurs, RTC et autres sources | Non si compteurs disponibles | Identifier les réveils réellement corrélés aux transitions ; les compteurs d'IRQ incluent aussi la reprise. Ne pas désactiver à l'aveugle l'entrée ou le réveil USB. |
| [ ] | Capteurs et processeurs auxiliaires : comparer leur état et l'activité réelle en veille | Non pour inventaire ; arrêt ciblé seulement si interface sûre, sinon build | ADSP/GPU signalés éteints dans un ancien inventaire : ne pas inférer leur état actuel. Tester un seul facteur, retour par redémarrage, sous supervision. |
| [x] | Vérifier l'applicabilité de la correction NPU historique sur le noyau actuel | Non pour l'inventaire du 13 décembre | La politique historique ciblait trois clients devfreq et `/dev/msm_npu` sur le noyau 4.19. Sur le 7.3 actif, seuls GPU et UFS apparaissent dans `/sys/class/devfreq`, `/dev/msm_npu` et le hook NPU recherché sont absents. L'ancien réglage n'est donc pas directement applicable ; cela ne prouve pas l'état électrique de tout accélérateur. |
| [ ] | Comparer DT et pilotes exacts Mobian/Lineage pour domaines RPMh, rails partagés, horloges et contrôleurs | Non pour revue ; correctif potentiel oui | Hypothèses seulement jusqu'à test : compteurs firmware nuls ou absents et absence d'événement de trace ne prouvent pas un état électrique. Aucun vote ni rail forcé. |
| [ ] | Jauge : vérifier disponibilité d'un compteur de charge cumulé et cohérence MSOC/capacité | Oui pour la proposition de pilote | `charge_counter` absent sur 7.3. [Propositions de revue SDAM et capacité apprise](../../kernel/diagnostics/gauge-counter-review/README.md), non compilées et non testées sur appareil ; l'accès SRAM Gen4 du compteur reste à porter. Une lecture 1 Hz ne mesure pas directement le courant durant la suspension. |

La valeur 2 617 mAh est une capacité apprise Android, pas une capacité physique certifiée. Avec cette hypothèse, un cran de MSOC sur 255 représente environ 10,3 mAh ; un essai d'une heure a donc une résolution grossière d'environ 10 mA par cran, avant erreurs et non-linéarité. Les petites différences entre phases ne constituent pas une preuve de gain.

Référence générale : [gestion runtime PM Linux](https://docs.kernel.org/power/runtime_pm.html), [états de veille Linux](https://docs.kernel.org/admin-guide/pm/sleep-states.html).
