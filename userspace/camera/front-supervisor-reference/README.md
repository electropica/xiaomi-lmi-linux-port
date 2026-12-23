# Lanceur supervisé de la caméra avant : référence expérimentale

Ce dossier publie la logique et les dépendances principales du lanceur expérimental utilisé pour les essais supervisés du pop-up : `essai_supervise.py`, le backend Hall/moteur, le confinement de l'application et les contrôles de visibilité. Le lanceur est prévu pour un noyau et un DTB expérimentaux précis, une application isolée et des helpers à des chemins déterminés ; il ne constitue **pas** un service installé ni un lanceur prêt à l'emploi.

Les données de calibration et la configuration propres au téléphone ne sont pas publiées. Leurs empreintes ont été remplacées par `REDACTED_…` dans les deux fichiers concernés : ces contrôles échouent volontairement. Les binaires, données personnelles et fichiers de calibration sont absents. Ne pas supprimer ni contourner ces contrôles pour faire bouger le moteur : une intégration réelle demande une procédure de qualification, des données adaptées à l'appareil et une revue du matériel.

```sh
python3 -B essai_supervise.py --plan
python3 -m unittest discover -s . -p 'test_*.py'
```

Le mode plan ne commande pas le matériel ; les 39 tests passent en simulation. Des cycles réels supervisés ont été observés sur une candidate, mais les simulations et observations ne prouvent pas la sécurité en cas de panne, blocage ou coupure. La caméra ne doit pas être installée sur la seule foi de ce dossier. Le code est conservé comme référence, avec ses chemins et contraintes historiques, afin de préparer une intégration revue et reproductible.
