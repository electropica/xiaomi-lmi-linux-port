# Snapshot : sélection avant et cadence vidéo — candidats expérimentaux

**Later result:** the `videorate` candidate aborted during a real 720p recording because a buffer duration was invalid. It was removed from the installed application; do not treat the synthetic pass as qualification. See the [H.264 candidate](../snapshot-iris-candidate/README.md).

Ces patchs sont conservés pour revue, pas comme recette d’installation autonome. Ils concernent la candidate Snapshot 48 utilisée sur le POCO F2 Pro sous Mobian.

- `selection-avant-candidat.patch` ajoute la coordination de la sélection avant et de la visibilité avec un superviseur externe. Le patch seul ne fournit pas ce superviseur ni les protections matérielles ; ne pas l’utiliser pour commander le mécanisme sans intégration complète.
- `limite-cadence-video-candidate.patch` ajoute une limite de 30 images/s sur la branche d’enregistrement, sans modifier volontairement l’aperçu ou la photo. Un test synthétique de `videorate` et le build de l’application ont réussi. L’effet réel sur les vidéos du téléphone reste à vérifier ; le patch ne prétend pas résoudre les couleurs.

L’ordre de préparation observé est : sources de la candidate Snapshot indiquée dans [le dossier précédent](../snapshot-lmi-20261222/), patch `rendu-sans-offload-candidate.patch`, patch de sélection, puis patch de cadence. Les dépendances exactes et l’intégration durable ne sont pas encore publiées comme recette complète ; une application à blanc ne remplace ni les tests ni la vérification des versions.

Pour l’état actuel et les limites des essais matériels, voir la [checklist caméra](../../../docs/status/CAMERA-CHECKLIST.md).
