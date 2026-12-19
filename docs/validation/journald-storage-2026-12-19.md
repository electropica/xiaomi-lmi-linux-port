# Journal persistant et écritures : observations du 19 décembre 2026

Sur le POCO F2 Pro sous Mobian 7.3.7, trois fenêtres de 30 minutes ont relevé les secteurs écrits sur `sda` (secteur comptable : 512 octets). Ce sont des écritures au niveau bloc, pas une mesure de consommation électrique ni des écritures internes à la mémoire flash.

| Fenêtre | Journal | Écritures `sda` | `write_bytes` journald |
| --- | --- | ---: | ---: |
| A1 | persistant | 254,18 Mio | 278,82 Mio |
| B | temporairement en RAM | 4,38 Mio | 0 Mio |
| A2 | persistant | 174,00 Mio | 169,42 Mio |

Les compteurs processus et bloc décrivent des couches différentes : ils ne s'additionnent pas. A2 comprend six cycles et environ 1 min 38 s éveillé ; le temps éveillé d'A1 et B n'a pas été enregistré. Le redémarrage de journald, son âge et les variations d'activité limitent la comparaison. Le résultat désigne le chemin du journal persistant comme piste, sans établir le gain sur la batterie ni le mécanisme précis.

Sur une autre fenêtre persistante, les mêmes fichiers journal étaient présents aux captures, sans changement visible de taille ou d'allocation ; leur date de modification a changé. Des rotations entre les captures restent possibles. Une trace expérimentale, interrompue après le premier cycle, a enregistré sur le système de fichiers ext4 des opérations `ext4_writepages_result` pour les inodes des journaux système et utilisateur : respectivement 7 168 et 1 024 pages indiquées écrites, sans perte signalée dans cette courte trace. Ces événements ne prouvent pas le nombre d'octets physiquement écrits sur `sda` ni leur coût énergétique. La trace privée a été retirée.

Un essai suivant a été abandonné avant sa première veille : une condition d'inactivité n'a pas été satisfaite dans le délai. Le lanceur a ensuite été adapté pour journaliser les conditions et attendre davantage ; cette adaptation n'est pas encore validée matériellement.

Ne pas dégrader les journaux ou changer durablement leur stockage sur la base de ces observations. La prochaine étape est de valider la trace bornée et d'identifier le mécanisme avant de choisir une réduction réversible. L'alarme RTC et le seuil de batterie ne protègent pas d'un blocage complet en veille.
