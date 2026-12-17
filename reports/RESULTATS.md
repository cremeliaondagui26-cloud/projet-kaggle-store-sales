# Résultats locaux

Choix figé : **Boost 15**. Aucun score Kaggle disponible. Temps moyen de fit en secondes hors préparation et prédiction. Gain relatif sur la RMSLE moyenne de validation.

Modèle | Famille | Validation | Écart type | Test | Secondes | Gain | Atout | Limite
---|---|---:|---:|---:|---:|---:|---|---
Boost 15 | Arbres séquentiels | 0.39426 | 0.00637 | 0.44629 | 0.68020 | 24.3% | Interactions non linéaires | Extrapolation limitée
Boost 31 | Arbres séquentiels | 0.39456 | 0.00993 | 0.44045 | 0.76879 | 24.2% | Interactions non linéaires | Extrapolation limitée
Ridge 1000 | Régression linéaire | 0.40955 | 0.00761 | 0.49902 | 0.08723 | 21.4% | Rapide, coefficients partagés | Effets additifs
Ridge 10 | Régression linéaire | 0.41052 | 0.00737 | 0.49814 | 0.11480 | 21.2% | Rapide, coefficients partagés | Effets additifs
Profil 8 | Moyenne logarithmique | 0.42167 | 0.01853 | 0.52859 | 0.00000 | 19.0% | Lisse les pics | Réagit tard aux changements
Profil 4 | Moyenne logarithmique | 0.42505 | 0.00657 | 0.53977 | 0.00000 | 18.4% | Lisse les pics | Réagit tard aux changements
Semaine | Naïf saisonnier | 0.52076 | 0.00296 | 0.61704 | 0.00009 | 0.0% | Lisible, immédiat | Répète les anomalies

## Test du 31 juillet au 15 août 2017

Baisse de RMSLE face à la semaine répétée : 27.7%. Erreur absolue moyenne par ligne 80.16, biais moyen réel moins prévu 10.49. Les unités diffèrent entre familles.

![Ventes](figures/ventes.png)
![Scores](figures/modeles.png)
![Résidus](figures/residus.png)

**Magasin** · RMSLE minimale 3 (0.315), maximale 19 (0.657).

![Magasin](figures/store_nbr.png)

**Famille** · RMSLE minimale PRODUCE (0.163), maximale SCHOOL AND OFFICE SUPPLIES (1.082).

![Famille](figures/family.png)

**Jour** · RMSLE minimale 2017-08-05 (0.390), maximale 2017-08-11 (0.504).

![Jour](figures/date.png)

Le gain persiste sur la quatrième période mais le score se dégrade. Les écarts entre segments justifient un contrôle humain. Le test a été consulté après le choix. Passer à 31 feuilles sur ce seul résultat biaiserait la comparaison. Les fichiers locaux fenetres.csv et erreurs.csv détaillent les calculs. Relancer python -m src.report après entraînement pour reconstruire les figures.