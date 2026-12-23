# Travaux locaux encore à intégrer au dépôt

Cette liste distingue les comptes rendus publiés des éléments nécessaires pour reproduire les travaux. Elle ne constitue pas une garantie de fonctionnement du téléphone.

| Sujet | État dans le dépôt | Travail restant |
|---|---|---|
| Caméra avant et Snapshot | Les observations figurent dans la [checklist](CAMERA-CHECKLIST.md) ; la [source et la recette ARM64](../../userspace/camera/snapshot-lmi-20261222/README.md), la [logique simulée](../../userspace/camera/front-visibility-simulation/README.md) et le [lanceur de référence](../../userspace/camera/front-supervisor-reference/README.md) sont publiés. | Exécuter la recette sur un environnement vierge. Intégrer le lanceur après qualification : ses données privées sont absentes et ses empreintes correspondantes volontairement caviardées. Valider la sûreté et le fonctionnement complet. |
| Libcamera et arrêt de flux | Le [patch, la préparation et la recette ARM64](../../userspace/camera/libcamera-stop-candidate/README.md) sont publiés ; la source est vérifiée par comparaison à la candidate compilée. | Exécuter la recette sur un environnement vierge, vérifier l'ABI et la stabilité avec PipeWire avant toute installation. |
| Rendu et saccades | Le problème figure dans la checklist ; le patch de comparaison GTK est publié avec le candidat Snapshot. | La variante a été construite sans warning détecté mais n'a pas encore été testée sur le téléphone. Valider la recette autonome et publier les résultats matériels. |
| RetroArch | Une recette générique expérimentale et l'attribution des commandes tactiles sont publiées, sans jeu. | Construire et vérifier une image complète, les dépendances et le lancement. L'orientation automatique n'est pas validée. |
| Surveillance de batterie | Une [copie expérimentale et ses simulations](../../userspace/power/experimental-sleep-rescue/README.md) sont publiées ; la correspondance avec la version réellement utilisée n'est pas établie. | Comparer les versions, identifier précisément celle du téléphone, publier l'observateur nécessaire et vérifier les limites du système avant toute intégration. |
| Écran après réveil et écritures | Des [observations journald](../validation/journald-storage-2026-12-19.md) et constats de réveil existent. | Vérifier les outils et protocoles locaux les plus récents, distinguer les essais concluants des candidats non testés et documenter les dépendances. |

Les journaux, captures, clés, fichiers personnels, ROM et images construites ne sont pas nécessaires à cette publication. Les fichiers locaux expérimentaux ne sont pas considérés publiés tant que leur provenance et leurs dépendances ne sont pas vérifiées.
