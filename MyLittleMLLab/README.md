# RetailForecast AI

**Anticiper les ventes pour mieux décider.**

Projet pédagogique autour de la compétition Kaggle [Store Sales - Time Series Forecasting](https://www.kaggle.com/competitions/store-sales-time-series-forecasting). Il prévoit les ventes quotidiennes par magasin et famille de produits sur l'horizon historique de 16 jours fourni par la compétition, du 16 au 31 août 2017.

> Cette démonstration utilise des données de 2013 à 2017. Elle ne prédit pas les ventes actuelles et ne constitue pas un système de réapprovisionnement.

## Installation locale

Depuis `MyLittleMLLab`, avec Python 3.13 (testé avec 3.13.5), dans un environnement virtuel activé :

```powershell
python -m pip install -r requirements.txt
python -m pip install -e .
```

Les fichiers de la compétition doivent être placés dans `data/ma_competition/` :
`train.csv`, `test.csv`, `sample_submission.csv`, `stores.csv`, `oil.csv`,
`holidays_events.csv` et `transactions.csv`. Les données restent locales et ne
sont pas incluses dans Git.

## Exécution

```powershell
python -m retailforecast.pipeline train
python -m retailforecast.pipeline submission --output submissions/submission.csv
python -m retailforecast.analysis
python -m pytest -q -p no:cacheprovider
streamlit run app.py
```

Le premier entraînement compare une baseline saisonnière hebdomadaire, une
régression Ridge et un HistGradientBoostingRegressor sur trois fenêtres
chronologiques de 16 jours. Il enregistre le modèle local dans
`models/retailforecast/` et les résultats dans `reports/`.

Les deux premières fenêtres servent au choix, la troisième au contrôle. Les tests d’intégration nécessitent le modèle et la soumission. Pour recalculer les sorties existantes, ajouter `--overwrite` aux commandes train et submission après sauvegarde. Sur processeur multicœur, utiliser par exemple `$env:OMP_NUM_THREADS=4` avant les commandes PowerShell. Redémarrer Streamlit après changement de modèle ou de données.

La génération du CSV n'envoie rien à Kaggle. Toute soumission externe reste manuelle
et nécessite l'accord de l'équipe.

## Structure

- `src/retailforecast/pipeline.py` : chargement, variables temporelles,
  backtest, entraînement, inférence et contrôle CSV.
- `notebooks/` : ateliers pédagogiques et notebook EDA.
- `tests/` : tests sur la chronologie et les prévisions récursives.
- `app.py` : application Streamlit en français.
- `docs/` : QUID, décisions, résultats, limites et préparation orale.
- `reports/` : résultats locaux et prédictions de validation.
- `models/` : modèle entraîné local, exclu de Git.
- `data/` : fichiers Kaggle locaux, exclus de Git.

## Vérifications

10 tests réussis sur les fichiers locaux. Le serveur a répondu sur /_stcore/health. AppTest a parcouru les sept pages et vérifié les filtres, les graphiques et le contenu du CSV transmis au bouton pour le magasin 44, GROCERY I. Une session Streamlit locale a aussi récupéré par HTTP le fichier fourni par le bouton et relu ses 16 lignes et 5 colonnes. La navigation du diaporama et les liens ont été contrôlés par script.

## Documents du projet

- [Diaporama hors ligne](docs/SOUTENANCE.html) à ouvrir dans un navigateur. Utiliser les flèches.

- [État initial et plan priorisé](docs/AUDIT.md)
- [QUID](docs/QUID.md)
- [EDA et décisions tirées des données](docs/ANALYSE_DONNEES.md)
- [Décisions de modélisation](docs/DECISIONS.md)
- [Résultats réels](reports/RESULTATS.md)
- [Limites](docs/LIMITES.md)
- [Guide utilisateur](docs/GUIDE_UTILISATEUR.md)
- [Explication du code](docs/EXPLICATION_CODE.md)
- [Présentation orale](docs/PRESENTATION_ORALE.md)
- [Questions individuelles](docs/QUESTIONS_ORAL.md)
