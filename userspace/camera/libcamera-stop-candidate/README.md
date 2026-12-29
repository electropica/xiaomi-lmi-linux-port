# Candidate libcamera : arrêt des flux

**Later experiment:** `softisp-black-reconfigure.patch` resets the black-level measurement state when the software ISP is reconfigured. It addresses a possible stale exposure/gain state that could leave the black level at its maximum. The patched packages were installed, and rear preview survived several reopenings and a short recording. This is not proof that the observed black-screen cause was conclusively identified or eliminated; the patch applies after the locally retained front-LUT changes, not directly to pristine Debian source.

Ce patch expérimental regroupe les correctifs locaux de couleur et de rotation arrière ainsi que des adaptations de la gestion des messages et tampons à l'arrêt du traitement logiciel. Il vise la source **Debian libcamera 0.4.0-7**, avec ses patchs Debian déjà appliqués. Il reprend notamment les commits amont `72a890e11ada`, `9bc8b6a573a6`, `b72d78947557`, `ba4715ffedea`, `cd32e069ecf2` et `86ffaf936dc6`, ainsi qu'un test sélectif et une surcharge de compatibilité. Consulter les licences et mentions de la source Debian et de libcamera.

Le paquet candidat a été compilé, le test `message` est passé et les symboles exportés et dépendances contrôlés étaient conservés. Une comparaison de symboles n'établit pas toute la compatibilité ABI. Des captures arrière et quelques bascules supervisées ont fonctionné avec chargement isolé ; la fluidité et la qualité d'image restent insuffisantes. **Non installé durablement, non validé pour un usage quotidien.**

## Préparation de la source

Récupérer et vérifier auprès de Debian la source signée `libcamera_0.4.0-7.dsc` et ses archives, puis l'extraire avec `dpkg-source -x`. Empreintes SHA-256 des fichiers utilisés :

```text
4bea748710fdc0dec694e19e0a838f4329da5f8fc851725a8820848cbda46279  libcamera_0.4.0-7.dsc
32a0a2b91f03f16a191b8fbe48fdcf886e8153c367569301bfd1bf70ebb4dcc0  libcamera_0.4.0.orig.tar.bz2
e1e1a9a0726cf7e446926ac849018a02f9b497951062e1982be761a039ce6271  libcamera_0.4.0-7.debian.tar.xz
```

Depuis ce répertoire : `sh prepare-source.sh /chemin/source-debian-extraite /chemin/candidate`. Les dix fichiers d'entrée sont vérifiés et le patch appliqué sans fuzz. Cette préparation ne compile pas.

## Construire dans un environnement isolé ARM64

Installer au préalable les dépendances Debian indiquées dans `debian/control`, ainsi que les outils Debian de construction, Meson, Ninja et Python, puis lancer `bash build-source-arm64.sh /chemin/candidate /chemin/build-neuf`. La recette vérifie les dépendances, désactive la documentation pour le profil `nodoc`, construit des paquets locaux avec `-Werror`, lance le test `message` et refuse un journal contenant des warnings ou erreurs. Elle n'installe rien. Le [runner isolé](../../../build/arm64-build-env/README.md) traite une diversion libc historique dans une couche privée, puis compare les dépendances des paquets à une référence. Les dépendances JPEG et SDL supplémentaires de `cam` sont acceptées uniquement si les bibliothèques correspondantes sont effectivement liées ; toute autre différence bloque la validation.

Le build dans le nouvel environnement a réussi après deux reprises. Les signatures IPA, le test `message` et les symboles exportés par les deux bibliothèques ont été contrôlés ; les dépendances supplémentaires JPEG et SDL correspondent à des bibliothèques effectivement liées à `cam`. La recette corrigée **n'a pas encore été exécutée d'un seul bout dans un environnement vierge** et ne fige pas les dépendances système. Elle ne remplace ni la vérification complète de l'ABI ni une procédure d'installation et de retour arrière validée.
