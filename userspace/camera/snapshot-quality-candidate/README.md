# Snapshot 48 experimental patches

## État actuel

Une première version expérimentale de Snapshot 48 avec choix de résolution a été construite et installée sur le téléphone. Le choix de résolution a été vu dans les réglages, mais la résolution effective d’une vidéo enregistrée reste à vérifier. La caméra avant et son aperçu ont été vus lors d’un essai séparé et supervisé.

Une version suivante, `48.0.1-1+lmiqualityclose2`, a été compilée et empaquetée sur le PC. Elle **n’est pas installée ni testée sur le téléphone**. Son correctif supplémentaire et sa recette locale ne sont pas encore intégrés à ce dossier ; la compilation ne prouve pas le comportement du mécanisme ni la qualité de l’enregistrement.

Le superviseur utilisé pour l’essai commande lui-même la sortie et la rentrée du module. Il ne lit pas la nouvelle clé de position proposée dans la version suivante : ne pas considérer la gestion automatique du moteur comme acquise.

## Correctifs historiques présents ici

These patches target the upstream `gnome-snapshot` 48.0.1 source. They do not operate the pop-up motor and do not provide automatic motor lifecycle management.

- `snapshot48-camera-quality-experimental.patch` adds a resolution choice based on the active camera's advertised capabilities. The selected stream is shared, so the change can affect preview and photos as well as video.
- `snapshot-close-experiment.patch` asks the application to quit after an accepted window-close request. It is intended to address a supervised session where closing the window did not end the process before the timeout. The cause of that behavior is not yet established.

Both patches applied without fuzz to the 48.0.1 source archive and the generated GSettings schema passed strict validation. The initial GTK notify callback error was corrected before the first experimental package was built. The local build recipe depends on machine-specific paths and is not yet a portable reproducible recipe.
