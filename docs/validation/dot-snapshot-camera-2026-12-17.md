# Snapshot et caméra : recherches cloud de Dot

Ces résultats sont rapportés par Dot après des essais en environnement cloud, sans téléphone. Les archives ont été inventoriées et les bilans principaux lus ; leurs scripts et correctifs n’ont pas encore été revus ni reproduits indépendamment. Les candidats Rust ne sont ni compilés ni installés. Ils ne constituent pas une correction validée sur l’appareil.

## Candidats Snapshot

Dot a préparé quatre correctifs expérimentaux concernant :

1. la fermeture de l’application après finalisation d’un enregistrement ;
2. le choix de résolution et le traitement explicite des capacités absentes, vides ou incompatibles ;
3. l’application différée d’un changement de résolution après la capture ;
4. l’actualisation de la liste de résolutions lorsque l’objectif change.

Les rapports décrivent des vérifications d’application des patchs et de syntaxe, et des bancs à sources synthétiques utilisant notamment GTK, Adwaita et GStreamer. Certains bancs reproduisent la logique du candidat en Python : ils ne démontrent pas le comportement du code Rust de Snapshot, de PipeWire ou du matériel du téléphone. Les correctifs et leur ordre d’application doivent être revus ensemble avant tout build demandé à l’opérateur. Aucun ne valide la gestion du moteur pop-up.

## Aperçu arrière et photos

Dot a préparé un collecteur et des sondes expérimentales pour distinguer l’absence de trames, des trames noires et des trames figées ; les résultats décrits concernent des flux synthétiques. Pour l’aperçu noir après suppression, une distinction à vérifier sur l’application réelle est la suppression de la dernière photo, qui peut déclencher le retour automatique depuis la galerie, par rapport à la suppression d’une photo parmi plusieurs.

Des expériences séparées illustrent les effets possibles d’un pas de ligne RAW10 erroné et d’une orientation JPEG globale. Ce sont des **signatures synthétiques**, pas une preuve de la cause des photos déformées du téléphone. Le rapport de tri JPEG indique que le test Glycin n’a pas abouti dans le cloud : aucune conclusion Glycin ne doit en être tirée.

## Suite

Revoir les sources et les correctifs sur une copie isolée, identifier le paquet Snapshot actuellement utilisé, puis choisir un essai ciblé avec critère de réussite et retour arrière. Ne pas publier de photos personnelles, calibration, journaux privés ou images générées avec cette synthèse.
