# Contrôles et analyse complémentaire

Fichier | Lignes | Cases vides | Doublons de lignes complètes
---|---:|---:|---:
train | 3000888 | 0 | 0
test | 28512 | 0 | 0
stores | 54 | 0 | 0
holidays_events | 350 | 0 | 0
oil | 1218 | 43 | 0
transactions | 83488 | 0 | 0
sample_submission | 28512 | 0 | 0

## Période du 1er janvier 2013 au 12 juin 2017

- 54 magasins × 33 familles chaque jour observé. Jours absents du train complet : ['2013-12-25', '2014-12-25', '2015-12-25', '2016-12-25']. Aucune imputation en zéro.
- Zéros 32.0%, médiane 10.0, maximum 124717. Garder les pics, stabiliser par log(1 + ventes).
- Total moyen quotidien en 2013 puis 2016 : 385767 et 790834. Adapter le niveau sur les dernières semaines.
- Autocorrélation du total à 1, 7 et 28 jours : 0.764, 0.843, 0.774. Tester des profils par jour de semaine. Les tendances communes gonflent les corrélations.
- Magasins extrêmes par jour : n° 52 (781) et n° 44 (36572). Familles : BOOKS (3.9) à GROCERY I (202264). Conserver un historique distinct par couple. Ouvertures récentes et unités différentes limitent les comparaisons.
- Moyenne par ligne avec promotion 1148.7, sans 161.1. Tester le nombre annoncé et le comparer au niveau habituel. Sélection des articles et période confondent cet effet.
- Total moyen les 15 et fins de mois 637943, autres jours 628885. Tester un indicateur de paie, sans présumer du jour effectif du salaire.
- 6 événements nationaux déplacés, 6 reports effectifs. Jours nationaux retenus 755456 contre 623191 ailleurs. Utiliser uniquement les dates effectives, sans multiplier les lignes. Les fêtes locales nécessitent une correspondance géographique.
- Corrélation de Pearson des totaux avec pétrole -0.70, transactions 0.67 sur dates communes. Écarter ces valeurs futures inconnues, même si corrélées.
- Séisme du 16 avril 2016. Moyenne journalière du 2 au 15 avril 793003, du 16 au 29 922942. Deux périodes de deux semaines, sans contrôle des autres facteurs. Prévoir une revue humaine lors de chocs, sans variable anticipant le séisme.

Source du contexte et des transferts : [Kaggle, données](https://www.kaggle.com/competitions/store-sales-time-series-forecasting/data).