# Snapshot 48 : candidate lmi expérimentale

Ce patch regroupe la source de l'application utilisée pendant les essais isolés : choix de qualité par caméra, adaptation de l'aperçu, communication avec le superviseur externe et rotation de 90° ciblée sur le capteur avant lmi. Il est basé sur Snapshot 48.0.1 ; il ne comprend ni le superviseur ni les pilotes, le noyau ou libcamera. Il **ne constitue pas une installation prête à l'emploi**.

La version compilée a affiché les deux aperçus et Julien a confirmé le sens de l'aperçu avant. Une courte vidéo portrait a été enregistrée ; l'image est sombre, l'aperçu saccadé et des erreurs GTK subsistent. Les comportements après panne ou perte d'alimentation ne sont pas validés. Aucun fonctionnement quotidien ou sûreté du moteur ne sont garantis.

## Reconstituer la source

Télécharger l'archive officielle `snapshot-48.0.1.tar.xz` depuis <https://download.gnome.org/sources/snapshot/48/> puis exécuter :

```sh
sh prepare-source.sh /chemin/snapshot-48.0.1.tar.xz /chemin/source-lmi
```

La recette vérifie le SHA-256 de l'archive et applique le patch sans fuzz. L'extraction reconstituée a été comparée à la source compilée, hors `src/config.rs` généré et fichier `.orig`. La préparation ne construit rien ; les scripts de build expérimentaux locaux reposent encore sur des dépendances et caches WSL non publiés. Snapshot est distribué sous GPL-3.0-or-later ; consulter la licence de l'archive officielle.

Le patch `rendu-sans-offload-candidate.patch` est une **option de diagnostic supplémentaire**, à appliquer après le patch principal. Il ajoute `LMI_DISABLE_OFFLOAD=1` pour comparer le rendu GTK sans sous-surface. Cette variante a été compilée et ses tests logiciels sont passés, mais son résultat matériel n'est pas encore établi. Aucune option ne valide à elle seule la qualité vidéo ou les performances.
