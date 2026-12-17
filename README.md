# RetailForecast AI
Anticiper les ventes pour mieux décider.

Démonstration locale pour les 54 magasins Favorita en Équateur. Un responsable choisit un rayon et prépare les réceptions du 16 au 31 août 2017. Les ventes combinent pièces et quantités pesées. La prévision ne constitue pas un ordre de commande.

**Point de départ** · [Charte QUID](docs/QUID.md) · [Audit](docs/AUDIT.md) · [Analyse](reports/EDA.md) · [Scores](reports/RESULTATS.md)

## Reproduction sous Windows
Utiliser PowerShell à la racine du dépôt. Environnement vérifié sous Python 3.14.7. Utiliser le Python de la racine pour éviter la confusion avec le kit pédagogique.

```powershell
# Seulement sur une nouvelle machine sans .venv
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Connectez-vous à [Kaggle](https://www.kaggle.com/competitions/store-sales-time-series-forecasting/data), acceptez vous-mêmes les conditions si demandé, puis décompressez l'archive dans MyLittleMLLab/data/ma_competition/ sans sous-dossier supplémentaire. Les sept fichiers requis sont train.csv, test.csv, sample_submission.csv, stores.csv, transactions.csv, oil.csv et holidays_events.csv. Ni clé ni données à publier.

```powershell
.\.venv\Scripts\python.exe -m src.explore
.\.venv\Scripts\python.exe -m src.distributions
.\.venv\Scripts\python.exe -m src.train
.\.venv\Scripts\python.exe -m src.report
.\.venv\Scripts\python.exe -m src.journal
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Après activation du bon environnement, la commande courte est `streamlit run app.py`. Ouvrir http://127.0.0.1:8501 et garder le terminal ouvert. Ctrl+C arrête le serveur. Relancer la préparation après un changement de données, puis redémarrer Streamlit. Le notebook facultatif notebooks/EDA_Store_Sales.ipynb reprend l’EDA sans ses sorties. Utiliser VS Code avec Jupyter et ipykernel ou l’environnement du kit. Le pipeline fonctionne sans notebook.

## Sorties et vérifications
- [Journal des essais C3](MyLittleMLLab/runs/J6_competition/experiences.csv) et [journal QUID](MyLittleMLLab/runs/J6_competition/journal_QUID.json). Le script reconstitue la campagne initiale. Conserver une copie avant de relancer une expérience et noter les nouvelles hypothèses avant entraînement. Les interprétations rédigées pour cette campagne doivent être revues si les essais changent.
- models/final.joblib contient le modèle ajusté à l’origine du 16 août. Charger exclusivement un modèle généré localement.
- reports/scores.csv, fenetres.csv, erreurs.csv et figures/ sont recréés localement. Les temps dépendent du matériel. La sélection se fait avant lecture du test local.
- submissions/submission.csv contient 28 512 prévisions dans l’ordre du gabarit. Aucun envoi automatique. **Aucun score Kaggle enregistré.**
- Le test navigateur facultatif requiert Microsoft Edge et `python -m pip install playwright==1.66.0`. Lancer `python tests/browser_check.py` depuis la racine avec le bon environnement. Il ouvre un serveur temporaire sur 127.0.0.1:18551, contrôle le téléchargement et produit deux captures locales.
- Résultat observé sur cette machine : sept tests réussis, deux tailles d’écran vérifiées et soumission identique après deux entraînements. En cas de modèle absent, relancer src.train.

## Comprendre et présenter
[Guide utilisateur](docs/GUIDE_UTILISATEUR.md) · [Code](docs/EXPLICATION_CODE.md) · [Décisions](docs/DECISIONS.md) · [Limites](docs/LIMITES.md) · [Questions](docs/QUESTIONS_ORAL.md)

Le dossier MyLittleMLLab conserve les ateliers initiaux. Les modules src et app.py sont spécifiques à Store Sales. L'assistance de Codex a servi à la conception, au code, aux tests et à la rédaction. Le binôme doit pouvoir refaire les calculs et discuter leurs limites.

Sources utilisées pour la [métrique officielle](https://www.kaggle.com/c/store-sales-time-series-forecasting) et la [description des variables et événements](https://www.kaggle.com/competitions/store-sales-time-series-forecasting/data). Les effectifs et scores ont été calculés localement.
