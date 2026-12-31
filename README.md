# Mobian sur POCO F2 Pro

Ce projet adapte **Mobian et l’interface Phosh** au POCO F2 Pro / Redmi K30 Pro (`lmi`). Le téléphone de test démarre sous **Linux 7.4.0** ; le port reste expérimental et n’est pas une image prête à installer sur d’autres appareils. Les essais précédents restent à revalider avec ce noyau.

## Où en est le téléphone ?

Ces observations concernent le téléphone de test sous Linux 7.4 ; les détails et limites figurent dans le [bilan 7.4](docs/kernels/linux-7.4/README.md).

| Fonction | État observé |
|---|---|
| Écran, tactile et Wi-Fi | Fonctionnent sur le téléphone de test. |
| Son | Deux signaux ont été entendus après redémarrage ; les autres usages restent à vérifier. |
| Caméra arrière | Un aperçu a été observé ; la stabilité reste à confirmer. |
| Caméra avant | Un aperçu et la rentrée du module ont été observés ; la qualité vidéo et la fiabilité restent à confirmer. |
| Batterie et veille | Le collecteur et l’application batterie fonctionnent ; le réveil RTC depuis la veille reste à confirmer. |
| Réveil USB | À confirmer sur la configuration actuelle. |

Ces observations ne garantissent pas que chaque fonction marche sur tous les builds. Le téléphone a aussi connu un blocage pendant une veille prolongée ; la protection batterie dépend des réveils RTC et ne peut pas agir si le système est bloqué.

## Ce qu’on cherche à améliorer

1. **Batterie :** comprendre la consommation restante à partir des relevés et des essais déjà réalisés.
2. **Caméras :** fiabiliser l’aperçu arrière, la caméra avant et la rentrée du mécanisme, puis valider le choix de résolution vidéo.
3. **Fiabilité :** corriger les blocages, vérifier le réveil USB et préserver un retour fonctionnel.
4. **Build :** documenter les sources et correctifs réellement utilisés pour rendre le noyau 7.4 reproductible.

## Trouver une information

| Je cherche… | Document |
|---|---|
| Les travaux classés par version du noyau | [Index des noyaux](docs/kernels/README.md) |
| Les fonctions à valider pour utiliser le téléphone au quotidien | [Checklist d’usage quotidien](docs/status/USAGE-QUOTIDIEN-CHECKLIST.md) |
| Les essais batterie, leurs résultats et les prochaines pistes | [Checklist batterie](docs/status/BATTERIE-CHECKLIST-2026-12-03.md) |
| Les observations sur le téléphone avec Linux 7.3 | [État du téléphone en 7.3](docs/status/LINUX-7.3-HANDSET.md) |
| Le port actuel et ses limites | [État du port Linux 7.4](docs/status/LINUX-7.4-PORT.md) |
| Les essais de la caméra avant | [Caméra avant et mécanisme](docs/validation/lmi-front-camera-motor-image-2026-12-06.md) |
| Les essais restants des caméras et de la vidéo | [Checklist caméras](docs/status/CAMERA-CHECKLIST.md) |
| Les sources et correctifs noyau | [Développement du noyau](kernel/experimental/linux7/README.md) |
| Le menu de démarrage et le retour arrière | [Menu de démarrage](build/boot-menu/permanent/README.md) |
| L’organisation du projet | [Architecture](docs/architecture/ARCHITECTURE.md) |
| Les dossiers, les termes et les documents historiques | [Guide du dépôt](docs/GUIDE.md) |

## Anciens noyaux et anciens essais

Le projet est passé de **Linux 7.2.12 à 7.3.7, puis 7.4.0**. Les essais réalisés sur les noyaux précédents sont conservés comme historique : **ils ne valident pas le noyau actuel**. Ils restent utiles pour comprendre les problèmes déjà rencontrés et éviter de reprendre une piste sans raison.

Les anciens travaux Linux 4.19 sont sur la branche `archive/linux-4.19`. Les firmwares propriétaires, images générées et données personnelles ne sont pas publiés dans ce dépôt. Voir [NOTICE](NOTICE) et [LICENSE](LICENSE).
