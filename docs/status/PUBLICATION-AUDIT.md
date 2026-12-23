# Travaux locaux encore à intégrer au dépôt

Cette liste distingue les comptes rendus publiés des éléments nécessaires pour reproduire les travaux. Elle ne constitue pas une garantie de fonctionnement du téléphone.

| Sujet | État dans le dépôt | Travail restant |
|---|---|---|
| Caméra avant et Snapshot | Les observations figurent dans la [checklist](CAMERA-CHECKLIST.md) ; le [patch de source et sa préparation](../../userspace/camera/snapshot-lmi-20261222/README.md) et la [logique simulée de visibilité](../../userspace/camera/front-visibility-simulation/README.md) sont publiés. | Publier le lanceur matériel et une recette de build autonome : les scripts locaux dépendent encore de chemins et de caches WSL propres à la machine. Valider la sûreté et le fonctionnement complet. |
| Libcamera et arrêt de flux | Le [patch et la préparation de la source](../../userspace/camera/libcamera-stop-candidate/README.md) sont publiés et vérifiés par comparaison à la candidate compilée. | Finaliser la recette de build autonome, vérifier l'ABI et la stabilité avec PipeWire avant toute installation. |
| Rendu et saccades | Le problème figure dans la checklist ; le patch de comparaison GTK est publié avec le candidat Snapshot. | La variante a été construite sans warning détecté mais n'a pas encore été testée sur le téléphone. Publier une recette de build autonome et les résultats une fois vérifiés. |
| RetroArch et Doom | Une recette expérimentale et l'attribution des commandes tactiles sont publiées ; le jeu reste une entrée locale facultative. | Construire et vérifier une image complète, les dépendances et le lancement. L'orientation automatique n'est pas validée. |
| Surveillance de batterie | Une [copie expérimentale et ses simulations](../../userspace/power/experimental-sleep-rescue/README.md) sont publiées ; la correspondance avec la version réellement utilisée n'est pas établie. | Comparer les versions, identifier précisément celle du téléphone, publier l'observateur nécessaire et vérifier les limites du système avant toute intégration. |
| Écran après réveil et écritures | Des [observations journald](../validation/journald-storage-2026-12-19.md) et constats de réveil existent. | Vérifier les outils et protocoles locaux les plus récents, distinguer les essais concluants des candidats non testés et documenter les dépendances. |

Les journaux, captures, clés, fichiers personnels, ROM et images construites ne sont pas nécessaires à cette publication. Les fichiers locaux expérimentaux ne sont pas considérés publiés tant que leur provenance et leurs dépendances ne sont pas vérifiées.
