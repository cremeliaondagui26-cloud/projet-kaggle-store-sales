# Décisions de conception

|Problème|Choix et justification|Résultat, limite et alternative|À défendre à l’oral|
|---|---|---|---|
|Les niveaux évoluent|Apprendre sur les 365 derniers jours calendaires, avec 28 jours de contexte|364 jours observés par série. Tester deux ans pour mieux couvrir Noël.|On privilégie le régime récent.|
|Jours manquants|Reconstituer la grille, décaler avant de calculer les moyennes|Le 25 décembre vaut zéro dans les retards seulement. Tester un indicateur d’absence.|Il faut retrouver le même jour de semaine.|
|Échelles très différentes|Ajuster log1p(sales) et borner les sorties log entre zéro et le maximum appris|Respect de la RMSLE, mais pics inédits plafonnés. Tester une perte en volume si son coût est connu.|Un gros rayon ne doit pas décider seul du score.|
|Disponibilité future|Utiliser les plans de promotion et les fêtes annoncées, écarter pétrole, transactions et événements|Hypothèse de plans connus en validation. À contrôler avec des versions datées des plans.|La caisse de demain est inconnue.|
|Saisonnalité|Jour, mois, année, jour du mois, sinus et cosinus annuels, week-end, paie et fin de mois|Les cycles rapprochent décembre de janvier. Redondances possibles à tester par retrait.|Le dimanche est différent du jeudi.|
|Mémoire des séries|Retards 1, 7, 14 et 28, moyennes 7 et 28 décalées, attributs du magasin et famille|On combine niveau récent et cycle. Tester la dispersion mobile pour les rayons instables.|On confronte hier aux semaines passées.|
|16 jours inconnus|Un modèle partagé récursif au lieu de 16 ajustements directs|Économique mais les erreurs se propagent. Essayer une estimation directe par horizon.|À J+8 la semaine précédente est déjà prévue.|
|Comparer sans fuite|Coupures communes et recalcul du prétraitement sur le passé|Deux blocs pour le choix et un contrôle déjà vu. Étendre à d’autres saisons.|Un mélange aléatoire placerait demain dans l’apprentissage.|
|Complexité|Ridge contre boosting sur histogrammes. Comparer 60 et 100 arbres|100 gagne sur chaque validation, 0,3956 en moyenne. Une forêt serait un autre témoin plus coûteux en mémoire potentielle.|Le modèle doit battre la semaine répétée.|

Ridge transforme les catégories en indicatrices, standardise les nombres et pénalise les gros coefficients (alpha 10, solveur LSQR). Une somme de contributions rend mal les interactions entre niveau, famille et promotion. Cette hypothèse explique potentiellement son échec, sans preuve par ablation.

Le boosting découpe les valeurs en intervalles et ajoute des arbres qui corrigent progressivement l’erreur en échelle logarithmique. Pas de 0,08, au plus 31 feuilles par arbre, pénalité L2 de 1, graine 42, arrêt anticipé désactivé pour éviter une validation interne aléatoire. Le bagging d’une forêt moyenne des arbres construits indépendamment sur des échantillons, le boosting les construit en série. Un modèle statistique par série rendrait plus lourde la gestion de 1 782 ajustements. Aucune performance n’est attribuée aux alternatives non testées.

Sources [Kaggle, évaluation et format](https://www.kaggle.com/competitions/store-sales-time-series-forecasting) et [description des variables](https://www.kaggle.com/competitions/store-sales-time-series-forecasting/data).
