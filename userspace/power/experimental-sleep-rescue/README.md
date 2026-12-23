# Surveillance après réveil anticipé : candidat expérimental

Cette copie de travail contient un candidat de surveillance de sécurité et son lanceur de référence de décembre. Après interruption d'une mesure, le candidat essaie de redemander la veille et de vérifier périodiquement la batterie au moyen d'une alarme privée ; il abandonne si ses conditions de sécurité ne sont pas réunies. Une demande d'extinction peut être faite à faible batterie sous certaines conditions.

**Ne pas lancer ces scripts sur un téléphone comme solution prête à l'emploi.** Le lanceur dépend notamment d'un observateur externe non inclus ; l'identité de la version utilisée sur le téléphone n'a pas été établie par cette publication. Les chemins de batterie, câble et RTC et la capacité effective de réveil doivent être qualifiés pour chaque appareil. Un seuil logiciel ne protège pas contre un blocage complet. Le code est fourni pour revue et simulation, pas comme garantie de protection nocturne.

```sh
python3 -m unittest discover -s . -p 'test_*.py'
```

Les 46 tests passent avec des doubles hors appareil. Le test ne déclenche ni veille ni extinction réelle ; il ne valide pas la reprise RTC physique, la détection du câble ou la sûreté du système complet. La suite actuelle doit être comparée à la version installée avant toute intégration à une recette.
