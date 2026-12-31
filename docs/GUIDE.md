# Guide du dépôt

Ce guide aide à trouver une information sans lire tout l’historique. Pour une vue rapide des fonctions du téléphone, commencez par [l’accueil](../README.md).

## Je veux savoir…

| Question | Où regarder |
|---|---|
| Que fait le téléphone aujourd’hui ? | [Accueil](../README.md), puis [état Linux 7.4](kernels/linux-7.4/README.md). |
| Quels travaux concernent chaque noyau ? | [Index par noyau](kernels/README.md). |
| Que reste-t-il à valider sur le téléphone actuel ? | [Checklist Linux 7.4](kernels/linux-7.4/CHECKLIST.md). |
| Quels essais batterie ont été faits auparavant ? | [Checklist batterie historique](status/BATTERIE-CHECKLIST-2026-12-03.md). |
| Où en est la caméra avant ? | [Essai du capteur et du moteur](validation/lmi-front-camera-motor-image-2026-12-06.md). |
| Puis-je reconstruire et installer l’image ? | [État du port 7.4](status/LINUX-7.4-PORT.md). La chaîne complète n’est pas encore confirmée reproductible. |
| Comment sont organisés les fichiers ? | [Architecture technique](architecture/ARCHITECTURE.md). |

## Comment lire les résultats

- **Observé** : un fonctionnement ou un événement a été constaté dans les conditions indiquées.
- **Estimé** : une valeur est calculée à partir d’une jauge ou d’un modèle ; ce n’est pas forcément une mesure électrique indépendante.
- **Candidat** ou **expérimental** : travail préparé ou testé partiellement, sans garantie d’installation ni de fonctionnement général.
- **Historique** : résultat conservé pour comprendre les essais précédents. Un test sous Linux 7.3, 7.2 ou 4.19 ne valide pas Linux 7.4.

Une réussite sous une image temporaire ne prouve pas qu’elle est installée définitivement. De même, un échec ancien ne prouve pas que le problème persiste sur le noyau actuel.

## Les dossiers principaux

| Dossier | Contenu |
|---|---|
| [`docs/status/`](status/) | États et bilans ; certains fichiers détaillés contiennent aussi des jalons historiques. |
| [`docs/validation/`](validation/) | Comptes rendus d’essais datés, avec leurs conditions et limites. |
| [`kernel/`](../kernel/) | Correctifs, configurations et diagnostics du noyau. |
| [`userspace/`](../userspace/README.md) | Interface, applications, caméra, audio, réseau et gestion d’énergie. |
| [`build/`](../build/README.md) | Recettes et notes de construction ou de démarrage ; vérifier le noyau visé avant utilisation. |
| [`historical/`](../historical/) | Travaux anciens conservés pour référence. |

Les journaux, recettes et validations détaillées décrivent souvent un moment précis du projet. En cas de contradiction, vérifiez la date, le noyau et l’image concernés, puis revenez à l’accueil et à la checklist.
