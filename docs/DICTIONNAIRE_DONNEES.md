# Dictionnaire des données · Store Sales

**Une ligne de ventes correspond à une date, un magasin et une famille de produits.** Les 54 magasins et 33 familles forment 1 782 séries. La cible `sales` mesure un volume vendu. Les prix de vente et les stocks disponibles ne figurent pas dans les fichiers.

Le soir du 15 août 2017, le modèle prévoit les 16 jours du 16 au 31 août. Il utilise les ventes passées, le calendrier et les promotions prévues. Les chiffres ci-dessous décrivent les sept CSV de `data/raw/` après lecture par [src/data.py](../src/data.py). Les plages observées ne constituent pas des limites métier.

## 1. Fichiers et clés

| Fichier | Lignes | Une ligne par… | Clé et usage |
|---|---:|---|---|
| `train.csv` | 3 000 888 | Jour, magasin et famille | `id` unique. Historique et évaluation locale |
| `test.csv` | 28 512 | Jour, magasin et famille | `id` unique. Plan des 16 jours à prévoir |
| `stores.csv` | 54 | Magasin | `store_nbr`. Description du réseau |
| `holidays_events.csv` | 350 | Événement et territoire | 312 dates distinctes. Plusieurs événements possibles par date |
| `oil.csv` | 1 218 | Date répertoriée | `date`. Analyse du prix du pétrole |
| `transactions.csv` | 83 488 | Jour et magasin renseignés | Couple `date`, `store_nbr`. Analyse de la fréquentation |
| `sample_submission.csv` | 28 512 | Prévision attendue | `id` identique au test, dans le même ordre |

Les sept fichiers ne contiennent aucun doublon de ligne complète. **Les 43 seules cellules vides sont dans `oil.dcoilwtico`.** Une date absente de la table est un autre cas. Les 25 décembre de 2013 à 2016 sont absents de l’historique. Le pipeline exige 56 jours complets avant chaque départ et refuse une fenêtre incomplète.

## 2. Colonnes des CSV

### Ventes et prévisions

Les colonnes communes à `train.csv` et `test.csv` ont le même sens. Seul `train.csv` contient les ventes observées.

| Colonne | Type après lecture | Sens, unité et valeurs observées | Disponibilité et usage |
|---|---|---|---|
| `id` | Entier | Identifiant de ligne de 0 à 3 000 887 dans train et de 3 000 888 à 3 029 399 dans test | Connu. Sert à ordonner la soumission |
| `date` | Date | Jour au format AAAA-MM-JJ. Train du 01/01/2013 au 15/08/2017 sur 1 684 dates. Test du 16 au 31/08/2017 | Connue. Détermine le calendrier et l’horizon |
| `store_nbr` | Entier catégoriel | Code du magasin, de 1 à 54 | Connu. Identifie la série avec `family` |
| `family` | Catégorie | Famille commerciale parmi 33, dont BEVERAGES pour les boissons | Connue. Sépare les historiques par rayon |
| `sales` | Décimal | Volume journalier de 0 à 124 717. Certains produits sont comptés en pièces, d’autres vendus au poids | Cible. Seules les ventes antérieures au départ servent à calculer les variables |
| `onpromotion` | Entier | Nombre d’articles de la famille en promotion dans ce magasin ce jour-là. De 0 à 741 dans train et de 0 à 646 dans test | Fourni pour les 16 jours. On suppose le plan connu au départ de chaque validation |

Dans `sample_submission.csv`, `id` est un entier et `sales` un décimal initialisé à 0,0. Ces zéros servent de gabarit. Le fichier produit `submissions/submission.csv` garde les deux colonnes dans cet ordre et remplace les zéros par les prévisions finies et non négatives.

### Magasins · `stores.csv`

Ces attributs sont disponibles pour décrire le réseau. Le modèle retrouve chaque historique par sa clé magasin-famille. Il ne reçoit pas directement les codes géographiques ou administratifs.

| Colonne | Type | Définition |
|---|---|---|
| `store_nbr` | Entier | Identifiant unique du magasin, commun aux ventes et transactions |
| `city` | Texte | Ville du magasin, 22 villes |
| `state` | Texte | Province du magasin, 16 provinces |
| `type` | Texte catégoriel | Catégorie commerciale codée de A à E. Aucune hiérarchie supposée |
| `cluster` | Entier catégoriel | Groupe de magasins similaires, 17 codes de 1 à 17 |

### Calendrier · `holidays_events.csv`

Le fichier couvre le 02/03/2012 au 26/12/2017. Le modèle retient uniquement les dates nationales annoncées et effectives.

| Colonne | Type | Définition et traitement |
|---|---|---|
| `date` | Date | Jour associé à l’événement. Les dates retenues sont dédupliquées |
| `type` | Texte catégoriel | `Holiday` = fête, `Transfer` = date de report, `Additional` = jour supplémentaire, `Bridge` = pont. `Work Day` = jour travaillé et `Event` = événement, tous deux exclus |
| `locale` | Texte catégoriel | Portée géographique. Seule `National` est retenue. `Regional` et `Local` sont exclues |
| `locale_name` | Texte | Nom du pays, de la province ou de la ville concernée |
| `description` | Texte | Libellé de l’événement, disponible pour l’interprétation |
| `transferred` | Booléen | Si vrai, la fête a été déplacée. On écarte cette ligne et on utilise la date effective de type `Transfer` |

### Pétrole et transactions

| Fichier | Colonne | Type | Définition et disponibilité |
|---|---|---|---|
| `oil.csv` | `date` | Date | Dates répertoriées du 01/01/2013 au 31/08/2017. La série ne couvre pas chaque jour civil |
| `oil.csv` | `dcoilwtico` | Décimal | Cours du pétrole WTI en dollars américains par baril, de 26,19 à 110,62 hors 43 valeurs manquantes. Prix futurs inconnus en situation réelle, variable exclue |
| `transactions.csv` | `date` | Date | Jour de comptage du 01/01/2013 au 15/08/2017, 1 682 dates distinctes |
| `transactions.csv` | `store_nbr` | Entier | Magasin où les achats sont enregistrés |
| `transactions.csv` | `transactions` | Entier | Nombre de transactions du magasin sur la journée, de 5 à 8 359 sur les lignes présentes. Connu après les achats, exclu de la prévision |

**Précautions de jointure.** Pour décrire les ventes, rattacher les magasins par `store_nbr`, le pétrole par `date` et les transactions par `date` et `store_nbr`. Une jointure sur les ventes répète le total de transactions sur 33 familles. Pour étudier la fréquentation, agréger d’abord les ventes par jour et magasin. Pour les fêtes, tester l’appartenance à un ensemble de dates évite de multiplier les lignes.

## 3. Les 19 variables du modèle

La fonction [features dans src/forecast.py](../src/forecast.py) calcule les variables par couple magasin-famille. Toutes sont transmises sous forme numérique. Les indicateurs valent 1 si la condition est vraie et 0 sinon. On note `L(x) = ln(1 + x)`. Les fenêtres historiques se terminent toutes la veille du premier jour à prévoir.

| Variable | Calcul | Information apportée |
|---|---|---|
| `last` | L(ventes) du dernier jour connu de même jour de semaine | Référence hebdomadaire |
| `w4` | Moyenne des L(ventes) des 4 derniers jours de même jour de semaine | Profil hebdomadaire récent |
| `w8` | Même calcul sur 8 semaines | Profil plus lissé |
| `recent` | Moyenne des L(ventes) sur 7 jours | Niveau récent |
| `level` | Moyenne des L(ventes) sur 28 jours | Niveau mensuel approximatif |
| `spread` | Écart type des L(ventes) sur 28 jours, avec diviseur 28 | Variabilité passée |
| `zeros` | Proportion de jours sans ventes sur 28 jours, de 0 à 1 | Fréquence des ventes nulles |
| `promo` | L(nombre d’articles en promotion le jour prévu) | Intensité prévue de la promotion |
| `usual` | L(moyenne du nombre d’articles en promotion sur 28 jours) | Niveau promotionnel habituel |
| `pay` | Jour prévu égal au 15 ou au dernier jour du mois | Indicateur approximatif de paie du secteur public |
| `holiday` | Jour prévu dans le calendrier national filtré | Fête ou pont retenu |
| `weekend` | Samedi ou dimanche | Effet de fin de semaine |
| `horizon` | Rang du jour prévu, de 1 à 16 | Distance depuis la clôture |
| `d0`, `d1`, `d2`, `d3`, `d4`, `d5` | Six indicateurs correspondant dans l’ordre à lundi, mardi, mercredi, jeudi, vendredi et samedi | Le dimanche, les six valent zéro |

**Exemple pour la soutenance.** Au soir du 15 août 2017, les mercredis 16 et 23 août ont pour dernier mercredi observé le 9 août. Ils partagent donc la même valeur de `last`. Leur `horizon` vaut respectivement 1 et 8 et leurs promotions peuvent différer. Le modèle prédit directement les deux dates sans utiliser les ventes du 16 pour prévoir le 23.

Ridge et Boost apprennent à prédire L(ventes). La fonction `predict` revient aux volumes avec `exp(z) − 1` et ramène les valeurs négatives à zéro. Les modèles de référence utilisent seulement `last`, `w4` ou `w8`.

## Sources et vérification

- [Kaggle Store Sales](https://www.kaggle.com/competitions/store-sales-time-series-forecasting/data) décrit les fichiers, les promotions et les fêtes transférées.
- [FRED, série DCOILWTICO](https://fred.stlouisfed.org/series/DCOILWTICO) précise l’unité du prix WTI.
- [Rapport d’analyse](../reports/EDA.md) et [charte QUID](QUID.md). Les plages ci-dessus couvrent les fichiers entiers. Les comparaisons historiques du rapport s’arrêtent au 12 juin 2017.
