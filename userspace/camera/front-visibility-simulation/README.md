# Gestion d'arrière-plan : logique et simulations

Ces modules expérimentaux contiennent la logique de suivi de visibilité, de transport et de journalisation utilisée dans une candidate de superviseur. Ils sont publiés pour examen et tests simulés ; **le lanceur réel, son backend matériel et les réglages propres au téléphone ne sont pas inclus**. Ce dossier ne permet donc pas de piloter le moteur ni d'installer la caméra.

```sh
python3 -m unittest discover -s . -p 'test_*.py'
```

Les 28 tests passent hors appareil. Un cycle de rentrée en arrière-plan puis de sortie au retour a été observé sur une candidate ; cela ne démontre ni l'absence de course ni la sûreté en cas de panne, de blocage ou de perte d'alimentation. Voir la [checklist caméra](../../../docs/status/CAMERA-CHECKLIST.md).
