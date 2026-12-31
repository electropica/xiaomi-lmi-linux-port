# Téléphone au quotidien : ce qu’il reste à valider

> **Historique Linux 7.3.7** : les cases et résultats ci-dessous ne valident pas Linux 7.4. Pour l’état actuel, voir [Linux 7.4](../kernels/linux-7.4/README.md).

Cette liste concerne le téléphone de test sous Linux 7.3.7. Un fonctionnement observé une fois n’est pas une validation durable ; une case cochée signifie qu’un essai précis est documenté, pas que la fonction est entièrement fiabilisée. Les essais sous les anciens noyaux restent historiques.

**Légende :** « non » dans la colonne build signifie que l’essai peut être tenté avec les interfaces existantes ; une correction peut ensuite nécessiter un build. Un résultat manquant reste inconnu.

## Priorité 1 : pouvoir compter sur le téléphone

| État | Fonction et essai | Critère utile | Build pour tester | À refaire après |
|---|---|---|---|---|
| [ ] | Démarrage, redémarrage, extinction et choix de système | Plusieurs cycles complets, charge et données préservées, sans intervention inhabituelle | Non | Noyau, menu, initramfs ou partitions |
| [ ] | Charge et affichage | Branchements, débranchements et passage chargé/déchargé ; état, icône et courant cohérents | Non | Pilote chargeur, DTB, alimentation |
| [ ] | Veille et réveil | Sur batterie, réveil par Marche et USB, heure correcte et services disponibles ; absence de blocage sur durée choisie | Non si RTC disponible | Noyau, RTC, chargeur, écran, modem |
| [ ] | Batterie au quotidien | Décharge sur une journée et une nuit, conditions notées ; seuil et comportement batterie basse vérifiés sous surveillance | Non | Jauge, veille, alimentation ou services |
| [ ] | Appels et SMS | Appel entrant/sortant, micro et écouteur des deux côtés, SMS dans les deux sens, après veille | À vérifier selon modem | Modem, audio, SIM, veille |
| [ ] | Données mobiles et urgence | Connexion et reprise après veille ; disponibilité des appels d’urgence à vérifier avec les moyens appropriés | À vérifier selon modem | Modem, réseau, gestion d’énergie |
| [ ] | Wi-Fi et Bluetooth | Connexion, maintien, déconnexion/reconnexion et reprise après veille ; casque Bluetooth et micro | Non | Pilotes radio, firmware, audio, veille |
| [ ] | Sauvegarde et récupération | Vérifier une sauvegarde et un chemin de retour démarrable, sans effacement durant le contrôle | Non pour contrôle | Partitionnement, menu, mises à jour |

## Priorité 2 : fonctions visibles et multimédia

| État | Fonction et essai | Critère utile | Build pour tester | À refaire après |
|---|---|---|---|---|
| [ ] | Écran et tactile | Réveil, rotation, luminosité et gestes ; absence de blocage ou d’appui erroné | Non | DTB, écran, tactile, Phosh |
| [ ] | Tiroir et clavier | Ouvrir/fermer par geste, défiler puis lancer la bonne application ; clavier français, masquage | Non | Phosh, clavier, mises à jour |
| [ ] | Son et musique | Haut-parleur, écouteur, casque et micro ; pause/reprise, même morceau et playlist de plusieurs titres | Non | Pilote, profils audio, PipeWire |
| [ ] | Caméra arrière | Aperçu et photos à répétition, fermeture/réouverture et suppression ; contrôler images enregistrées et absence d’aperçu noir | Non | Noyau, libcamera, PipeWire, Snapshot |
| [ ] | Caméra avant et mécanisme | Ouverture et fermeture supervisées ; vérifier image, position rentrée et comportement à la fermeture de l’application | Candidat nécessaire si fonctionnalités absentes | Pilotes, DTB, superviseur, application |
| [ ] | Sécurité du pop-up | Simuler d’abord les erreurs Hall et d’application hors téléphone ; vérifier sous supervision la rentrée à la fermeture, à la veille et au redémarrage quand un arrêt sûr est établi | Selon correctif | Toute modification moteur/Hall/superviseur |
| [ ] | Vidéo et qualité | Chaque choix réellement proposé : enregistrer, lire et vérifier résolution, fréquence et durée du fichier ; repli si fréquence absente | Application candidate si choix absent | Snapshot, GStreamer, PipeWire, capteur |
| [ ] | Notifications et fonctions de base | Verrouillage, déverrouillage, alarme, notifications, heure et fuseau après veille/redémarrage | Non | Phosh, RTC, services de session |

## Priorité 3 : tenue dans le temps et reproductibilité

| État | Fonction et essai | Critère utile | Build pour tester | À refaire après |
|---|---|---|---|---|
| [ ] | Stabilité prolongée | Enchaîner les usages habituels et plusieurs veilles ; relever les plantages et journaux utiles | Non | Correctif noyau ou service lié |
| [ ] | Stockage et USB | Lecture/écriture puis vérification des données, transfert USB et reconnexion après veille | Non | UFS, alimentation, USB, DTB |
| [ ] | Applications et mises à jour | Installation, suppression et mise à jour ; versions et absence de doublons vérifiées | Non | Dépôts, Flatpak, image système |
| [ ] | Recette de build | Identifier sources, correctifs, config, DTB, firmware, modules, rootfs et outil de conditionnement ; reproduire puis vérifier les empreintes pertinentes | Oui, par l’opérateur | Tout changement d’entrée |
| [ ] | Récupération après échec | Documenter le menu et un retour vérifié avant essai à risque ; conserver les données nécessaires | Selon cas | Menu, partitionnement, noyau |

Pour les mesures de consommation et les expériences déjà effectuées, consulter la [checklist batterie détaillée](BATTERIE-CHECKLIST-2026-12-03.md). Les essais impliquant un mouvement ou une modification d’alimentation exigent un retour arrière concret et une supervision adaptée.

Pour les objectifs, le mécanisme pop-up et la qualité d’enregistrement, voir la [checklist caméras](CAMERA-CHECKLIST.md).
