# Linux 7.4 : port en cours

Le POCO F2 Pro démarre sur Linux 7.4.0 avec le DTB du port précédent. Le stockage UFS et le bureau ont été observés après une correction expérimentale du report de sonde OPP. Cette observation ne valide pas les autres configurations ni la consommation en veille.

Le Wi-Fi a été reconnecté après relance du pilote une fois son firmware disponible ; une reprise automatique a ensuite été vérifiée au redémarrage. Le collecteur batterie fonctionne et le visualiseur 0.1.14 se lance. Ces constats ne remplacent pas une campagne de décharge.

Les deux capteurs caméra sont détectés et les aperçus arrière et avant ont été observés. Le superviseur a été adapté au noyau 7.4 et le nettoyage de la garde Hall a ensuite été vérifié sur l'appareil : après fermeture, la rentrée complète du module a été confirmée visuellement. Ces essais ne valident pas encore la stabilité et la qualité de la vidéo.

Le chargement tardif du DSP et l'ordre de démarrage audio ont été corrigés. Après redémarrage, deux signaux ont été entendus sur le téléphone. Cela ne valide pas tous les usages audio.

Le module RTC adapté au noyau 7.4 expose une horloge et une alarme a déclenché une interruption lorsque le téléphone était éveillé. Le réveil RTC depuis la veille reste à confirmer ; un essai est en cours.

Le DTB hérité provoque des avertissements lors de sa décompilation. Sa compatibilité complète avec 7.4, la stabilité de la vidéo, le réveil USB et la veille restent à vérifier. Les images et changements noyau restent expérimentaux ; aucune image flashable n'est publiée ici.
