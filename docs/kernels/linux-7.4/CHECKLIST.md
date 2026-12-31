# Linux 7.4 : checklist du téléphone de test

Une observation ponctuelle ne valide pas toute la fonction. Chaque nouvelle mesure doit préciser la configuration utilisée et ses conditions ; les anciennes cases cochées ne sont pas reportées automatiquement.

| État | Sujet | Déjà observé sur 7.4 | À vérifier |
|---|---|---|---|
| [ ] | Démarrage et stockage | Mobian démarre après correction expérimentale UFS/OPP. | Redémarrages et extinction fiables ; recette et modules reproductibles. |
| [ ] | Veille et RTC | Alarme reçue téléphone éveillé. | Réveil depuis la veille, durée réelle et reprise ; puis stabilité prolongée. |
| [ ] | Réveil USB | Non établi. | Réveil au branchement, écran et services après reprise. |
| [ ] | Batterie | Collecteur actif, application ouverte. | Décharge sur des périodes comparables et batterie basse sous surveillance. |
| [ ] | Wi-Fi | Reconnexion observée après redémarrage. | Maintien et reprise après veille. |
| [ ] | Audio | Deux signaux entendus après redémarrage. | Lecture prolongée, appels et reprise après veille. |
| [ ] | Caméra arrière | Aperçu observé. | Stabilité, orientation, photo et vidéo. |
| [ ] | Caméra avant | Aperçu observé ; rentrée complète du module confirmée. | Bascule répétée, fermeture, image et qualité vidéo. |
| [ ] | Téléphonie | Non établi dans ce bilan. | Appels, SMS, données mobiles et reprise après veille. |
| [ ] | Usage quotidien | Non établi. | Charge, Bluetooth, fiabilité et récupération après panne. |

Les détails connus figurent dans [l’accueil 7.4](README.md) ; les résultats précédents restent dans les [archives par noyau](../README.md).
