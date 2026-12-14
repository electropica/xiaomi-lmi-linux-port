# Relevé nocturne et comparaison des réveils RTC

## Nuit du 13 au 14 décembre : relevé terminé

Sur le noyau 7.3.7 utilisé lors de la campagne, le téléphone a été relevé sur batterie entre 20 h 32 min 54 s et 6 h 00 min 04 s, heure de Paris. La capacité affichée est passée de 77 à 55 %, et le MSOC brut de 196 à 141 sur 255 ; le miroir était cohérent aux deux bornes. Le statut indiquait `Discharging` aux deux bornes.

En supposant une capacité utile de 2 617 mAh et une relation linéaire avec le MSOC, cela représente environ 564 mAh et 60 mA sur 9 h 27 min. Il s'agit d'une estimation fondée sur la jauge, pas d'une intégration du courant. Dix réveils RTC ont été relevés ; le dernier était prévu à 6 h. Le relevé s'est terminé normalement.

Après la fin du relevé, le téléphone a été rebranché vers 6 h 55 : il affichait 53 % et `Charging`. L'intervalle de 6 h à ce rebranchement n'est pas couvert par le relevé.

La moyenne est inférieure aux observations récentes d'environ 81–82 mA, mais les conditions et températures diffèrent : ce résultat ne démontre ni l'effet d'un correctif ni le coût des réveils RTC.

## Comparaison A/B/A du 13 décembre : interrompue

L'essai prévu devait comparer une phase avec un réveil à une phase avec des réveils toutes les cinq minutes, puis répéter le témoin. Il a commencé à 17 h 08 à 85 %. Le premier réveil RTC a eu lieu vers 18 h 08, avec un MSOC de 218 à 207, soit environ 113 mAh en une heure selon la même hypothèse de capacité.

Le script s'est arrêté après ce réveil : la commande destinée à maintenir une fenêtre de reprise de dix secondes a échoué. Les phases B et A2 n'ont pas eu lieu et aucun coût par réveil ne peut être calculé. Le panneau était indiqué allumé au départ ; son état pendant la suspension n'est pas établi par cette seule observation. Une nouvelle tentative avec diagnostic de l'erreur est à valider avant toute conclusion.
