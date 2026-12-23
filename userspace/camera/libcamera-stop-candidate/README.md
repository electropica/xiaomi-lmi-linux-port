# Candidate libcamera : arrêt des flux

Ce patch expérimental regroupe les correctifs locaux de couleur et de rotation arrière ainsi que des adaptations de la gestion des messages et tampons à l'arrêt du traitement logiciel. Il vise la source **Debian libcamera 0.4.0-7**, avec ses patchs Debian déjà appliqués. Il reprend notamment les commits amont `72a890e11ada`, `9bc8b6a573a6`, `b72d78947557`, `ba4715ffedea`, `cd32e069ecf2` et `86ffaf936dc6`, ainsi qu'un test sélectif et une surcharge de compatibilité. Consulter les licences et mentions de la source Debian et de libcamera.

Le paquet candidat a été compilé, le test `message` est passé et les symboles exportés et dépendances contrôlés étaient conservés. Une comparaison de symboles n'établit pas toute la compatibilité ABI. Des captures arrière et quelques bascules supervisées ont fonctionné avec chargement isolé ; la fluidité et la qualité d'image restent insuffisantes. **Non installé durablement, non validé pour un usage quotidien.**

## Préparation de la source

Récupérer et vérifier auprès de Debian la source signée `libcamera_0.4.0-7.dsc` et ses archives, puis l'extraire avec `dpkg-source -x`. Empreintes SHA-256 des fichiers utilisés :

```text
4bea748710fdc0dec694e19e0a838f4329da5f8fc851725a8820848cbda46279  libcamera_0.4.0-7.dsc
32a0a2b91f03f16a191b8fbe48fdcf886e8153c367569301bfd1bf70ebb4dcc0  libcamera_0.4.0.orig.tar.bz2
e1e1a9a0726cf7e446926ac849018a02f9b497951062e1982be761a039ce6271  libcamera_0.4.0-7.debian.tar.xz
```

Depuis ce répertoire : `sh prepare-source.sh /chemin/source-debian-extraite /chemin/candidate`. Les dix fichiers d'entrée sont vérifiés et le patch appliqué sans fuzz. Cette préparation ne compile pas et ne reconstruit pas les paquets : la recette de build autonome, la vérification complète de l'ABI et la procédure d'installation restent à finaliser.
