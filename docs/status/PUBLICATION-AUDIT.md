# Travaux locaux encore à intégrer au dépôt

Cette liste distingue les comptes rendus publiés des éléments nécessaires pour reproduire les travaux. Elle ne constitue pas une garantie de fonctionnement du téléphone.

| Sujet | État dans le dépôt | Travail restant |
|---|---|---|
| Caméra avant et Snapshot | Les observations récentes figurent dans la [checklist](CAMERA-CHECKLIST.md). | Publier et vérifier les sources exactes, correctifs et dépendances de l'application expérimentale, dont le choix par caméra, le cycle d'arrière-plan et la rotation ; les recettes locales actuelles dépendent de chemins et de caches WSL propres à la machine. |
| Libcamera et arrêt de flux | La checklist décrit le candidat expérimental et ses limites. | Rassembler la source et les correctifs, les licences et une recette reproductible ; vérifier l'ABI et la stabilité avec PipeWire avant toute installation. |
| Rendu et saccades | Le problème et le test envisagé sont signalés dans la checklist. | La candidate permettant de désactiver la sous-surface GTK a été construite sans warning détecté mais n'a pas encore été testée sur le téléphone. Publier la recette et les résultats une fois vérifiés. |
| RetroArch et Doom | Une recette et des contrôles sont préparés localement, pas encore publiés. | Vérifier les dépendances, les droits et l'attribution des ressources de l'overlay, ainsi que l'assemblage de l'image. Le jeu personnel doit rester privé ; l'orientation automatique n'est pas validée. |
| Surveillance de batterie | Les observations et checklists sont publiées, mais la correspondance avec tous les scripts locaux récents n'est pas établie. | Comparer les versions et tests de la surveillance et du secours, identifier précisément la version utilisée sur le téléphone, puis publier les éléments reproductibles sans journaux privés. |
| Écran après réveil et écritures | Des [observations journald](../validation/journald-storage-2026-12-19.md) et constats de réveil existent. | Vérifier les outils et protocoles locaux les plus récents, distinguer les essais concluants des candidats non testés et documenter les dépendances. |

Les journaux, captures, clés, fichiers personnels, ROM et images construites ne sont pas nécessaires à cette publication. Les fichiers locaux expérimentaux ne sont pas considérés publiés tant que leur provenance et leurs dépendances ne sont pas vérifiées.
