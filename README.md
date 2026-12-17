# RetailForecast AI
Anticiper les ventes pour mieux décider.

Démonstration locale pour les 54 magasins Favorita en Équateur. Un responsable choisit un rayon et prépare les réceptions du 16 au 31 août 2017. Les ventes combinent pièces et quantités pesées. La prévision ne constitue pas un ordre de commande.

**Point de départ** · [Charte QUID](docs/QUID.md) · [Audit](docs/AUDIT.md) · [Analyse](reports/EDA.md) · [Scores](reports/RESULTATS.md)

## Retrouver les fichiers

| Besoin | Emplacement |
|---|---|
| Ouvrir le tableau de bord | [app.py](app.py) et [guide utilisateur](docs/GUIDE_UTILISATEUR.md) |
| Comprendre les colonnes et les variables calculées | [Dictionnaire des données](docs/DICTIONNAIRE_DONNEES.md) |
| Explorer les données | [Notebook unique](notebooks/EDA_Store_Sales.ipynb) et [analyse](reports/EDA.md) |
| Comprendre le modèle | [Code](src/forecast.py), [explications](docs/EXPLICATION_CODE.md) et [décisions](docs/DECISIONS.md) |
| Vérifier les mesures | [Résultats](reports/RESULTATS.md), [journal](reports/experiments/experiences.csv) et [tests](tests/test_project.py) |
| Préparer la soutenance | [Diaporama](docs/oral/SOUTENANCE.html), [discours](docs/oral/PRESENTATION_ORALE.md) et [48 questions](docs/oral/QUESTIONS_ORAL.md) |

Le modèle **Boost 15** utilise huit semaines d’historique pour prévoir les seize jours directement. Sa RMSLE atteint 0,39426 en validation et 0,44629 au contrôle local. La semaine répétée obtient 0,61704 au contrôle.

## Reproduction sous Windows
Depuis la racine du dépôt, utiliser PowerShell et Python 3.13.5. Si les données et le modèle sont déjà en place, lancer directement la dernière commande Streamlit.

```powershell
# Seulement sur une nouvelle machine sans .venv
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Connectez-vous à [Kaggle](https://www.kaggle.com/competitions/store-sales-time-series-forecasting/data), acceptez vous-mêmes les conditions si demandé, puis décompressez l'archive dans data/raw/ sans sous-dossier supplémentaire. Les sept fichiers requis sont train.csv, test.csv, sample_submission.csv, stores.csv, transactions.csv, oil.csv et holidays_events.csv. Ni clé ni données à publier.

```powershell
.\.venv\Scripts\python.exe -m src.explore
.\.venv\Scripts\python.exe -m src.distributions
.\.venv\Scripts\python.exe -m src.train
.\.venv\Scripts\python.exe -m src.report
.\.venv\Scripts\python.exe -m src.journal
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Après activation du bon environnement, la commande courte est `streamlit run app.py`. Ouvrir http://127.0.0.1:8501 et garder le terminal ouvert. Ctrl+C arrête le serveur. Relancer la préparation après un changement de données, puis redémarrer Streamlit. Le notebook facultatif notebooks/EDA_Store_Sales.ipynb reprend l’EDA avec ses graphiques. Pour le réexécuter, installer ipykernel et choisir le noyau de la racine. Le pipeline fonctionne sans notebook.

## Sorties et vérifications
- [Journal des essais C3](reports/experiments/experiences.csv) et [journal QUID](reports/experiments/journal_QUID.json). Le script reconstitue la campagne initiale. Conserver une copie avant de relancer une expérience et noter les nouvelles hypothèses avant entraînement. Les interprétations rédigées pour cette campagne doivent être revues si les essais changent.
- models/final.joblib contient le modèle ajusté à l’origine du 16 août. Charger exclusivement un modèle généré localement.
- reports/scores.csv, fenetres.csv, erreurs.csv et figures/ sont recréés localement. Les temps dépendent du matériel. La sélection se fait avant lecture du test local.
- submissions/submission.csv contient 28 512 prévisions dans l’ordre du gabarit. Aucun envoi automatique. **Aucun score Kaggle enregistré.**
- Le test navigateur facultatif requiert Microsoft Edge et `python -m pip install playwright==1.66.0`. Lancer `python tests/browser_check.py` depuis la racine avec le bon environnement. Il ouvre un serveur temporaire sur 127.0.0.1:18551, contrôle le téléchargement et produit deux captures locales.
- Les sept tests Python passent après réorganisation. Le test navigateur est facultatif. En cas de modèle absent, relancer src.train.

## Comprendre et présenter
[Guide utilisateur](docs/GUIDE_UTILISATEUR.md) · [Code](docs/EXPLICATION_CODE.md) · [Décisions](docs/DECISIONS.md) · [Limites](docs/LIMITES.md) · [Questions](docs/oral/QUESTIONS_ORAL.md)

Les modules src et app.py sont spécifiques à Store Sales. L'assistance de Codex a servi à la conception, au code, aux tests et à la rédaction. Le binôme doit pouvoir refaire les calculs et discuter leurs limites.

Sources utilisées pour la [métrique officielle](https://www.kaggle.com/c/store-sales-time-series-forecasting) et la [description des variables et événements](https://www.kaggle.com/competitions/store-sales-time-series-forecasting/data). Les effectifs et scores ont été calculés localement.
