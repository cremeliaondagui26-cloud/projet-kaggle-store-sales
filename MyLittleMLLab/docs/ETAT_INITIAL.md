# Audit initial et plan priorisé

Audit effectué le 17 décembre 2026 à partir du dépôt local et des fichiers de
données disponibles. Les résultats contenus dans `runs/J6_competition/` ont été
identifiés comme issus de la démonstration fictive du notebook : ils ne sont pas
utilisés comme scores de la compétition.

## Tableau d'audit

| Élément | État observé avant le pipeline | Décision |
|---|---|---|
| Données Kaggle | Les sept CSV sont présents localement et exclus par `.gitignore`. | Conservés hors Git. |
| Données train | 3 000 888 lignes, 6 colonnes, dates 2013-01-01 à 2017-08-15; aucune valeur manquante ou série-date dupliquée. | Utilisées pour l'EDA, le backtest et l'entraînement. |
| Cible et univers | 54 magasins, 33 familles, soit 1 782 séries. | Contrôlés par le pipeline. |
| Données test | 28 512 lignes, 16 dates du 2017-08-16 au 2017-08-31; IDs uniques et sample aligné. | Réservées à l'inférence finale, jamais à l'entraînement ni au choix du modèle. |
| Notebook atelier | `AML_06_atelier.ipynb` était toujours réglé sur `DEMO=True`, classification, `cible`, accuracy et split aléatoire. | Conservé; le nouveau pipeline métier est séparé et ne valide pas artificiellement C1. |
| Journaux d'expérience | `experiences.csv` et `journal_QUID.json` contiennent les scores de l'exemple fictif `DEMO_FICTIVE`. | Exclus des résultats Store Sales. |
| Notebook EDA | Le notebook récupéré contient une première exploration temporelle, familles, promotions et données annexes. L'EDA n'expliquait pas encore plusieurs variables et événements. | Complété par les mesures documentées dans `ANALYSE_DONNEES.md`. |
| Pipeline Store Sales | Aucun pipeline de validation temporelle ou modèle métier n'existait initialement. | Ajout de baseline, modèles, backtest, artefact et contrôle de soumission. |
| Application | Pas d'application Streamlit ni de dépendances Plotly/Streamlit initialement installées. | Application locale ajoutée; aucune publication externe. |
| Documentation/tests | Pas de README métier, QUID ou tests dédiés au pipeline Store Sales. | Documentation et tests ciblés ajoutés. |
| Git | La branche active est `main`; notebooks et journaux comportaient des modifications locales non commitées. | Ces changements ont été préservés. Aucun push n'a été fait. La page GitHub montrée par l'équipe indique que le dépôt est public. |

## Plan priorisé et état

1. **QUID, données et métrique — fait** : documenter l'univers réel, les
   variables disponibles et le statut historique.
2. **Baseline et validation temporelle — fait** : baseline saisonnière, trois
   fenêtres sans chevauchement de 16 jours, Ridge et gradient boosting.
3. **Vérification anti-fuite — fait** : calcul récursif; les valeurs futures
   réelles ne sont pas lues pendant la prévision.
4. **Artefact d'inférence et CSV — code ajouté** : le modèle final est entraîné
   et une commande contrôle un candidat local. Aucun fichier n'a été envoyé à
   Kaggle.
5. **Application locale — code ajouté, smoke test à terminer** : tableau de
   bord, exploration, prévisions historiques, comparaison, promotions,
   méthodologie et limites.
6. **EDA complémentaire et soutenance — documentation initiale faite** : les
   observations sont décrites; les graphiques complémentaires et la revue
   pédagogique restent à vérifier avec le professeur.
7. **Dépôt Git/GitHub — en attente** : ne pas pousser de données ni publier le
   modèle; confirmer la visibilité publique avec l'équipe avant toute action.
