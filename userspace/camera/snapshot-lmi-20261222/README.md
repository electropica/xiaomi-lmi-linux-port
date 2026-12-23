# Snapshot 48 : candidate lmi expérimentale

Ce patch regroupe la source de l'application utilisée pendant les essais isolés : choix de qualité par caméra, adaptation de l'aperçu, communication avec le superviseur externe et rotation de 90° ciblée sur le capteur avant lmi. Il est basé sur Snapshot 48.0.1 ; il ne comprend ni le superviseur ni les pilotes, le noyau ou libcamera. Il **ne constitue pas une installation prête à l'emploi**.

La version compilée a affiché les deux aperçus et Julien a confirmé le sens de l'aperçu avant. Une courte vidéo portrait a été enregistrée ; l'image est sombre, l'aperçu saccadé et des erreurs GTK subsistent. Les comportements après panne ou perte d'alimentation ne sont pas validés. Aucun fonctionnement quotidien ou sûreté du moteur ne sont garantis.

## Reconstituer la source

Télécharger l'archive officielle `snapshot-48.0.1.tar.xz` depuis <https://download.gnome.org/sources/snapshot/48/> puis exécuter :

```sh
sh prepare-source.sh /chemin/snapshot-48.0.1.tar.xz /chemin/source-lmi
```

La recette vérifie le SHA-256 de l'archive et applique le patch sans fuzz. L'extraction reconstituée a été comparée à la source compilée, hors `src/config.rs` généré et fichier `.orig`. La préparation ne construit rien. Snapshot est distribué sous GPL-3.0-or-later ; consulter la licence de l'archive officielle.

## Construire dans un environnement ARM64 isolé

La recette `build-source-arm64.sh` ne dépend pas des chemins WSL du projet. Elle nécessite notamment Meson, Ninja, Git, Rust/Cargo avec Clippy, gettext, les outils GLib, `desktop-file-validate`, `xmllint`, et les paquets de développement GLib ≥ 2.75, GTK ≥ 4.16, libadwaita ≥ 1.7 et GStreamer (core, video et plugins-bad ≥ 1.20). Les versions réellement installées doivent satisfaire les contraintes de Meson et du fichier `Cargo.lock`.

Dans la source préparée, constituer d'abord le répertoire des dépendances Cargo avec accès réseau : `cargo vendor --locked vendor`. Puis, depuis ce répertoire de scripts, lancer `bash build-source-arm64.sh /chemin/source-lmi /chemin/build-neuf`. La compilation et les tests tournent ensuite hors réseau avec `-D warnings` et le résultat est placé dans un répertoire de staging, sans installation système. Voir la [documentation Cargo](https://doc.rust-lang.org/cargo/commands/cargo-vendor.html) pour le fonctionnement et la configuration de `cargo vendor`.

Cette recette a été adaptée d'un build précédent ; **elle n'a pas encore été exécutée de bout en bout dans un environnement vierge**. Elle ne fige pas les versions des dépendances système et ne garantit pas une reproduction octet pour octet. Il faut vérifier son résultat et les tests sur une machine de build avant tout déploiement.

Le patch `rendu-sans-offload-candidate.patch` est une **option de diagnostic supplémentaire**, à appliquer après le patch principal. Il ajoute `LMI_DISABLE_OFFLOAD=1` pour comparer le rendu GTK sans sous-surface. Cette variante a été compilée et ses tests logiciels sont passés, mais son résultat matériel n'est pas encore établi. Aucune option ne valide à elle seule la qualité vidéo ou les performances.
