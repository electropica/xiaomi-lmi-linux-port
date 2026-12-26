# Environnement de test Debian ARM64

Ces scripts expérimentaux préparent un chroot Debian trixie ARM64 et lancent, à la demande de l'opérateur, les recettes Snapshot ou libcamera sans dépendre des anciens caches WSL. Ils ne contactent pas le téléphone et n'installent pas les produits construits. L'environnement télécharge des paquets et utilise plusieurs gigaoctets ; l'émulation ARM64 peut être lente.

Sur un hôte Linux avec `debootstrap`, `debian-archive-keyring`, `unshare` et le support `binfmt_misc`/QEMU ARM64 activé, vérifier le plan puis créer un répertoire neuf sur un système de fichiers Linux :

```sh
sudo bash bootstrap.sh --plan /chemin/absolu/chroot-neuf
sudo bash bootstrap.sh --execute /chemin/absolu/chroot-neuf
```

La seconde commande télécharge Debian et les dépendances de build : elle ne compile pas le projet. Si elle échoue, le répertoire partiel est conservé pour diagnostic ; ne pas le réutiliser comme environnement complet.

Chaque build a besoin d'un identifiant neuf. Les sources sont téléchargées et vérifiées, les dépendances Cargo sont récupérées pour Snapshot, puis les scripts du dépôt construisent dans le chroot :

```sh
sudo bash run-build.sh /chemin/absolu/chroot-neuf snapshot essai-snapshot-1
sudo bash run-build.sh /chemin/absolu/chroot-neuf libcamera essai-libcamera-1
```

Les résultats sont sous `chroot-neuf/work/<identifiant>/output` ; les logs sont à conserver en cas d'échec. Ne pas relancer avec le même identifiant : en choisir un autre après diagnostic. Les recettes rejettent les warnings détectés dans leurs journaux de construction. Elles ne préservent pas encore le cache entre essais.

La recette libcamera désactive la génération de documentation pour le profil `nodoc`. Dans le chroot de test, une diversion historique du chargeur libc peut provoquer des warnings `dpkg-shlibdeps` : le runner vérifie son état, travaille dans une couche privée temporaire de la base dpkg et compare les dépendances des six paquets à une référence précédente. La base du chroot reste inchangée. Les dépendances JPEG et SDL de l'outil `cam` sont acceptées si leurs bibliothèques sont effectivement liées au binaire ; toute autre différence interrompt la validation.

Pour l'échec libcamera déjà survenu lors de la génération de documentation, `resume-libcamera.sh /chemin/chroot identifiant-libcamera` reprend les objets du build concerné. Cette reprise est spécifique à cette erreur et à la référence de dépendances documentée ; elle ne remplace pas un diagnostic d'autres échecs.

Si cette première reprise a échoué sur des répertoires `Documentation` non vides, `resume-libcamera-doc.sh /chemin/chroot identifiant-libcamera` supprime uniquement les trois répertoires HTML générés après contrôle de leurs chemins, puis réutilise les objets compilés. Elle ne modifie pas les données du téléphone.

Le bootstrap a été exécuté sur WSL avec une intervention pour rétablir `/proc` et `/sys`, depuis corrigée dans le script. Snapshot a ensuite été construit avec succès ; libcamera a été construit après reprises et revue des dépendances. Les dernières corrections n'ont pas encore été rejouées d'un seul bout dans un chroot vierge. Les paquets système ne sont pas figés : ils peuvent évoluer ou disparaître, donc cette recette n'assure pas une reproduction octet pour octet. Comparer les versions et valider ABI, signatures et comportement matériel avant tout déploiement.
