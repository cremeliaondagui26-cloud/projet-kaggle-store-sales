# Du CSV à la prévision
1. **src/data.py** lit les dates et contrôle les tables. La clé métier est date × magasin × famille. L’id sert à remettre la réponse Kaggle dans le bon ordre.
2. **src/explore.py** complète le notebook. Les contrôles portent sur tous les fichiers, les comparaisons de niveaux s’arrêtent le 12 juin. Les chiffres diffèrent donc de l’EDA initiale sur tout le train.
3. **src/forecast.py** transforme les ventes par couple en grille de 56 jours. features reforme huit lignes de sept jours par série. Le reste de la division du numéro du jour par sept retrouve le bon jour dans chaque semaine. Le plan impose l’ordre des lignes. Seules les promotions et les clés du plan sont consultées. fit entraîne et predict revient à l’échelle des ventes. rmsle compare les lignes dans l’ordre après validation des dimensions.
4. **src/train.py** avance de 16 jours. Chaque bloc fournit des exemples au suivant, jamais à lui-même. choose lit seulement les trois colonnes de comparaison. Le dernier ajustement et la vérification après rechargement précèdent l’écriture de la soumission.
5. **src/report.py** calcule les erreurs de Boost 15. Un résidu positif signifie que le modèle prévoit trop peu. Pour chaque famille, la racine de la moyenne des erreurs logarithmiques au carré donne sa RMSLE.
6. **src/service.py** extrait une série, vérifie le plan et appelle la même fonction de calcul. Une promotion de scénario remplace le plan sur une copie. export produit des octets CSV lisibles par Excel.
7. **app.py** garde en mémoire un seul ensemble de données et le modèle local. Le bouton appelle generate, sans réentraînement. Les résultats restent associés au couple choisi.
8. **tests/** compare notamment l’application aux prédictions de la soumission. Le test de fuite remplace les ventes du futur par une valeur sentinelle uniquement en mémoire et exige des variables identiques. Le test navigateur télécharge réellement un fichier temporaire puis ferme le serveur de test.

Exercice en binôme : choisir un mercredi, retrouver dans train.csv les huit mercredis connus et expliquer pourquoi la ligne de la semaine suivante ne peut pas servir au calcul.
