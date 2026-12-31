# Linux 7.4 : port actuel

Le téléphone de test démarre sous Linux 7.4.0 avec un DTB hérité. Le port reste expérimental.

- **Démarrage et stockage :** Mobian a démarré après un correctif expérimental UFS/OPP.
- **Wi-Fi :** la reconnexion automatique après redémarrage a été observée.
- **Audio :** après correction de l’ordre de démarrage, deux signaux ont été entendus après redémarrage.
- **Caméras :** les aperçus avant et arrière ont été observés. La fermeture et la rentrée complète du module avant ont été confirmées ; la stabilité et la qualité vidéo restent à vérifier.
- **Batterie et RTC :** le collecteur fonctionne ; une alarme RTC a été observée téléphone éveillé. Le réveil depuis la veille est en cours de vérification.
- **À vérifier :** réveil USB, veille prolongée, autonomie et fiabilité quotidienne. Une compilation incrémentale propre ne constitue pas un audit complet des avertissements.

Voir le [bilan détaillé](../../status/LINUX-7.4-PORT.md) et la [checklist 7.4](CHECKLIST.md). Les [listes d’essais historiques](../linux-7.3/README.md) peuvent aider à préparer les validations, mais leurs résultats ne sont pas acquis sous 7.4. La recette complète de construction n’est pas encore validée comme autonome.
