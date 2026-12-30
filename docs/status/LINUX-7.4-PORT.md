# Linux 7.4 : port en cours

Le POCO F2 Pro démarre sur Linux 7.4.0 avec le DTB du port précédent. Le stockage UFS et le bureau ont été observés après une correction expérimentale du report de sonde OPP. Cette observation ne valide pas les autres configurations ni la consommation en veille.

Le Wi-Fi a été reconnecté après relance du pilote une fois son firmware disponible ; une reprise automatique a ensuite été vérifiée au redémarrage. Le collecteur batterie fonctionne et le visualiseur 0.1.14 se lance. Ces constats ne remplacent pas une campagne de décharge.

Les deux capteurs caméra sont détectés et les aperçus arrière et avant ont été observés. Le superviseur a été adapté aux empreintes du noyau ; la fermeture a toutefois laissé une garde Hall bloquée. Un correctif de nettoyage a passé des simulations et reste à vérifier sur l'appareil. La position et la sécurité mécanique ne se déduisent pas des seules simulations.

Le DTB hérité provoque des avertissements lors de sa décompilation. Sa compatibilité complète avec 7.4, la stabilité de la vidéo, le réveil USB et la veille restent à vérifier. Les images et changements noyau restent expérimentaux ; aucune image flashable n'est publiée ici.
