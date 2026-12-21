# Caméras : état connu et essais restants

## Point récent : caméra avant et application expérimentale

- Un cycle supervisé du module avant a été observé : sortie et rentrée complètes. Dans l'application de test, le choix de l'objectif avant et son aperçu ont été vus. La rentrée après fermeture a d'abord pris environ dix secondes, puis a été observée plus rapide après modification de la configuration de suspension PipeWire. Ces observations ne valident pas la protection en cas de panne ou de perte d'alimentation.
- Une version isolée de Snapshot regroupant le choix de résolution par caméra et une tentative de gestion de l'arrière-plan a été compilée. Ses tests logiciels ont réussi ; elle n'a pas remplacé l'application installée. Une vidéo produite pendant l'essai fait 1 920 × 1 080 pixels et dure environ 3,6 secondes ; le choix de résolution demandé n'a pas été établi, donc cela ne valide pas le sélecteur.
- La rentrée lors du passage en arrière-plan **a échoué** : aucune demande n'a été enregistrée par le superviseur. L'arrêt manuel de la session a aussi révélé un défaut dans sa gestion d'une unité systemd disparue. Une rentrée contrôlée a ensuite été commandée et confirmée visuellement. La cause exacte du premier échec reste à confirmer.
- Une nouvelle candidate utilise aussi l'état de la vue d'ensemble de Phosh et corrige la gestion de l'arrêt de l'unité. Les contrôles préalables de sa recette passent ; **elle n'est pas encore compilée ni testée sur le téléphone**. Ce sont des correctifs expérimentaux, pas une solution validée pour le fonctionnement quotidien.

## Ce qui a déjà été observé

- Le 20 décembre, un menu **démarré temporairement** avec le noyau expérimental `605696…` et un DTB où le moteur et le Hall sont désactivés a exposé les deux capteurs : `s5k3t2` lié à `21-0056` et `ov13b10` à `21-0010`, avec deux nœuds PipeWire distincts. Aucune commande moteur ni capture n'ont été effectuées pendant ce contrôle. Un DTB lu après démarrage confirme les statuts des nœuds ; cela ne prouve pas l'état électrique du moteur.
- Un noyau expérimental ultérieur contenant des candidats moteur et Hall a été compilé sans warning détecté dans le journal complet. Des tests de syntaxe et des simulations ciblées passent, mais les courses réelles, la fraîcheur physique du Hall et l'arrêt électrique ne sont pas validés. Un menu de test Hall seul a été construit ; son démarrage et le test matériel ne sont pas encore confirmés. Ne pas employer ce résultat pour déclarer le pop-up prêt à l'usage.
- Sur la caméra **arrière uniquement**, un essai d'aperçu RGB en mémoire système a affiché une scène sans les bandes observées sur un témoin GL ; il ne valide pas toutes les scènes ni la fermeture/réouverture. Un niveau de noir expérimental a rendu une scène plus claire et moins verte ; ce réglage n'est pas une calibration et n'a pas été validé pour le capteur avant. Il n'a pas été installé durablement.
- La candidate expérimentale Snapshot 48 a été compilée et ses cinq contrôles Meson ainsi que dix tests Rust ont réussi. L'application a été exécutée de façon isolée sur la caméra arrière ; la sélection avant et les résolutions enregistrées n'ont pas été validées avec cette candidate.
- Caméra arrière : aperçu et photos possibles ; aperçu parfois noir après fermeture ou suppression, certaines images déformées. Causes non établies.
- Caméra avant expérimentale sous 7.3.7 : un cycle supervisé sortie/rentrée a été confirmé normal ; une scène reconnaissable a été capturée. L’image était sombre et verdâtre ; une capture a expiré. Le choix de l’objectif et l’aperçu ont été vus dans Snapshot.
- La fermeture de l’application n’a pas arrêté immédiatement un superviseur lors d’un essai ; celui-ci a arrêté l’application et rentré le module à sa limite de 45 secondes. Ce n’est pas une preuve de rentrée immédiate ni de sûreté en cas de panne.
- Sur une copie locale du superviseur expérimental, des simulations reproduisent deux situations à risque : la récupération peut déclarer le module rentré sur la seule lecture Hall sans vérifier l’arrêt du moteur, ou demander une descente sans arrêt préalable confirmé. La possibilité que le matériel réel présente ces états n’est pas établie ; ne pas utiliser ces simulations comme justification d’un mouvement réel. Une vérification d’arrêt du pilote ne suffirait pas non plus à prouver la position physique.
- Le choix de résolution a été vu dans une version de Snapshot. Le paquet natif révisé `48.0.1-1+lmiqualityclose2` a été trouvé installé ; les caractéristiques d’un fichier enregistré restent à vérifier. Les anciennes capacités relevées ne contenaient pas de champ fréquence : ne pas inventer de nombre d’images par seconde.
- Dans une copie locale du candidat Snapshot 48, le réglage `video-quality` alimente un filtre de capacités du pipeline ; l’interface précise qu’il affecte aussi l’aperçu et les photos. Si les capacités demandées ne correspondent pas, le code reprend celles publiées par la caméra et écrit un avertissement. Cette lecture ne prouve ni l’identité du paquet installé ni la résolution effectivement enregistrée.

Détails et limites : [essai avant, moteur et image](../validation/lmi-front-camera-motor-image-2026-12-06.md). Les observations ponctuelles ne garantissent pas le fonctionnement du build actuellement démarré.

Dot a également préparé des candidats Snapshot et des bancs synthétiques pour la vidéo et l’aperçu : [bilan et limites](../validation/dot-snapshot-camera-2026-12-17.md). La candidate décrite plus haut a été essayée sur l’arrière ; sa validation complète reste ouverte.

## Prochains essais et critères

| État | Sujet | Vérification et critère | Build pour tester | À refaire après |
|---|---|---|---|---|
| [ ] | Version réellement utilisée | Identifier noyau, DTB et paquet Snapshot installés, ainsi que l’application lancée ; distinguer paquet construit et installé | Non | Nouveau build ou mise à jour |
| [ ] | Arrière : aperçu et photos | Ouvrir, prendre plusieurs photos, fermer et rouvrir ; examiner les fichiers, orientation et déformation | Non | Pilote, DTB, libcamera, Snapshot |
| [ ] | Arrière : suppression | Après suppression d’une photo, vérifier que l’aperçu et la photo suivante fonctionnent ; consigner un écran noir s’il revient | Non | Application, galerie, PipeWire |
| [ ] | Sélection des objectifs | Quand la pile avant est présente, vérifier sélection arrière/avant, aperçu correspondant et retour à l’arrière | Selon candidat installé | Capteur, mécanisme, Snapshot |
| [ ] | Rétraction à la fermeture | Sous supervision, vérifier quand le module rentre après fermeture ; comparer au délai maximal existant, sans présumer une rentrée immédiate | Selon candidat installé | Superviseur ou application |
| [ ] | Arrière-plan et retour | Garder l'application ouverte, vérifier sous supervision la rentrée en arrière-plan puis la sortie et l'aperçu au retour ; vérifier aussi la fin d'un enregistrement | Candidate en attente de build | Application, Phosh ou superviseur |
| [ ] | Défaillances du superviseur | Simuler d’abord hors téléphone arrêt, délai dépassé, erreur Hall et requêtes simultanées ; état inconnu et arrêt doivent être explicites | Non pour simulation ; selon correction | Pilotes ou superviseur |
| [ ] | Veille et redémarrage avec caméra | Définir d’abord la reprise et le retour arrière, puis vérifier sous supervision la position et l’état après fermeture/veille/redémarrage | Selon correctif | Toute modification du mécanisme |
| [ ] | Fidélité de l’avant | Scène identifiable, exposition et couleur à plusieurs éclairages ; comparer aperçu et fichier, sans attribuer d’emblée au tuning | Non si caméra disponible | Capteur, libcamera, tuning |
| [ ] | Choix de résolution vidéo | Chaque choix réellement proposé doit correspondre à une capture exploitable ; distinguer choix demandé, format négocié et fichier final | Selon paquet installé | Snapshot, GStreamer, PipeWire |
| [ ] | Fréquence et codec vidéo | Mesurer durée, dimensions, codec et fréquence moyenne à partir du fichier avec un outil adapté ; ne pas annoncer un FPS fixe non exposé | Non si outils présents | Encodeur ou pipeline |
| [ ] | Enregistrement et stockage | Enregistrement court puis plus long, lecture audio/vidéo, espace restant et comportement d’erreur ; ne pas effacer de données personnelles | Non | Encodeur, stockage, application |
| [ ] | Stabilité et protection de la caméra arrière | Vérifier que les deux caméras restent accessibles après bascule ; relever les erreurs et l’état des rails partagés sans les forcer | Selon candidat installé | DTB, régulateurs, pilotes |

Les essais d’erreurs mécaniques commencent en simulation ; ne pas obstruer le mécanisme pour provoquer une panne. Une lecture d’état ou un test court ne démontre pas à lui seul la sûreté en cas de blocage matériel, de perte d’alimentation ou d’erreur de capteur.
