# Caméras : état connu et essais restants

## Ce qui a déjà été observé

- Caméra arrière : aperçu et photos possibles ; aperçu parfois noir après fermeture ou suppression, certaines images déformées. Causes non établies.
- Caméra avant expérimentale sous 7.3.7 : un cycle supervisé sortie/rentrée a été confirmé normal ; une scène reconnaissable a été capturée. L’image était sombre et verdâtre ; une capture a expiré. Le choix de l’objectif et l’aperçu ont été vus dans Snapshot.
- La fermeture de l’application n’a pas arrêté immédiatement un superviseur lors d’un essai ; celui-ci a arrêté l’application et rentré le module à sa limite de 45 secondes. Ce n’est pas une preuve de rentrée immédiate ni de sûreté en cas de panne.
- Sur une copie locale du superviseur expérimental, des simulations reproduisent deux situations à risque : la récupération peut déclarer le module rentré sur la seule lecture Hall sans vérifier l’arrêt du moteur, ou demander une descente sans arrêt préalable confirmé. La possibilité que le matériel réel présente ces états n’est pas établie ; ne pas utiliser ces simulations comme justification d’un mouvement réel. Une vérification d’arrêt du pilote ne suffirait pas non plus à prouver la position physique.
- Le choix de résolution a été vu dans une version de Snapshot. Un paquet révisé a été construit ; son installation actuelle et les caractéristiques d’un fichier enregistré restent à vérifier. Les anciennes capacités relevées ne contenaient pas de champ fréquence : ne pas inventer de nombre d’images par seconde.
- Dans une copie locale du candidat Snapshot 48, le réglage `video-quality` alimente un filtre de capacités du pipeline ; l’interface précise qu’il affecte aussi l’aperçu et les photos. Si les capacités demandées ne correspondent pas, le code reprend celles publiées par la caméra et écrit un avertissement. Cette lecture ne prouve ni l’identité du paquet installé ni la résolution effectivement enregistrée.

Détails et limites : [essai avant, moteur et image](../validation/lmi-front-camera-motor-image-2026-12-06.md). Les observations ponctuelles ne garantissent pas le fonctionnement du build actuellement démarré.

Dot a également préparé des candidats Snapshot et des bancs synthétiques pour la vidéo et l’aperçu : [bilan et limites](../validation/dot-snapshot-camera-2026-12-17.md). Ils restent à revoir et ne sont pas validés sur le téléphone.

## Prochains essais et critères

| État | Sujet | Vérification et critère | Build pour tester | À refaire après |
|---|---|---|---|---|
| [ ] | Version réellement utilisée | Identifier noyau, DTB et paquet Snapshot installés, ainsi que l’application lancée ; distinguer paquet construit et installé | Non | Nouveau build ou mise à jour |
| [ ] | Arrière : aperçu et photos | Ouvrir, prendre plusieurs photos, fermer et rouvrir ; examiner les fichiers, orientation et déformation | Non | Pilote, DTB, libcamera, Snapshot |
| [ ] | Arrière : suppression | Après suppression d’une photo, vérifier que l’aperçu et la photo suivante fonctionnent ; consigner un écran noir s’il revient | Non | Application, galerie, PipeWire |
| [ ] | Sélection des objectifs | Quand la pile avant est présente, vérifier sélection arrière/avant, aperçu correspondant et retour à l’arrière | Selon candidat installé | Capteur, mécanisme, Snapshot |
| [ ] | Rétraction à la fermeture | Sous supervision, vérifier quand le module rentre après fermeture ; comparer au délai maximal existant, sans présumer une rentrée immédiate | Selon candidat installé | Superviseur ou application |
| [ ] | Défaillances du superviseur | Simuler d’abord hors téléphone arrêt, délai dépassé, erreur Hall et requêtes simultanées ; état inconnu et arrêt doivent être explicites | Non pour simulation ; selon correction | Pilotes ou superviseur |
| [ ] | Veille et redémarrage avec caméra | Définir d’abord la reprise et le retour arrière, puis vérifier sous supervision la position et l’état après fermeture/veille/redémarrage | Selon correctif | Toute modification du mécanisme |
| [ ] | Fidélité de l’avant | Scène identifiable, exposition et couleur à plusieurs éclairages ; comparer aperçu et fichier, sans attribuer d’emblée au tuning | Non si caméra disponible | Capteur, libcamera, tuning |
| [ ] | Choix de résolution vidéo | Chaque choix réellement proposé doit correspondre à une capture exploitable ; distinguer choix demandé, format négocié et fichier final | Selon paquet installé | Snapshot, GStreamer, PipeWire |
| [ ] | Fréquence et codec vidéo | Mesurer durée, dimensions, codec et fréquence moyenne à partir du fichier avec un outil adapté ; ne pas annoncer un FPS fixe non exposé | Non si outils présents | Encodeur ou pipeline |
| [ ] | Enregistrement et stockage | Enregistrement court puis plus long, lecture audio/vidéo, espace restant et comportement d’erreur ; ne pas effacer de données personnelles | Non | Encodeur, stockage, application |
| [ ] | Stabilité et protection de la caméra arrière | Vérifier que les deux caméras restent accessibles après bascule ; relever les erreurs et l’état des rails partagés sans les forcer | Selon candidat installé | DTB, régulateurs, pilotes |

Les essais d’erreurs mécaniques commencent en simulation ; ne pas obstruer le mécanisme pour provoquer une panne. Une lecture d’état ou un test court ne démontre pas à lui seul la sûreté en cas de blocage matériel, de perte d’alimentation ou d’erreur de capteur.
