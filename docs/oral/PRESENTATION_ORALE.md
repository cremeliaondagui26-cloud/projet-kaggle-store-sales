# Soutenance de Claudia et Béatrice

[Ouvrir les 16 diapositives](SOUTENANCE.html). Utiliser les flèches pour naviguer, N pour les notes, Échap pour les fermer et F11 pour le plein écran. Les notes sont visibles sur l’écran projeté si vous les ouvrez. Gardez ce document sur un autre appareil pendant l’oral.

Claudia présente les diapositives 1 à 9 en 8 minutes. Béatrice présente les diapositives 10 à 16 en 8 minutes, dont 2 min 30 pour la démo. Réserver les 4 dernières minutes aux questions. La répartition concerne la prise de parole.

Avant l’oral, lancer `python -m streamlit run app.py` depuis la racine avec le bon environnement. Le lien de la diapositive 14 ouvre le port 8501. Les graphiques intégrés restent disponibles hors ligne.

## 1. RetailForecast AI

**Claudia · 30 s**

Bonjour, nous sommes Claudia et Béatrice. Imaginez que nous sommes le 15 août 2017 au soir. Pour les deux prochains week-ends, un responsable de supermarché doit prévoir les réceptions. Quels jours doit-il surveiller en priorité ? Nous allons montrer comment nous avons étudié cette question sur les données de Favorita, puis ce que nous pouvons réellement recommander.

**Question possible** — Pourquoi prévoir les ventes ? Elles aident à préparer le planning. Les quantités à commander dépendent aussi du stock.

## 2. Préparer les réceptions en magasin

**Claudia · 45 s**

Dans cette compétition Kaggle, nous prévoyons des volumes de ventes. Une ligne correspond à une date, un magasin et une famille de produits. Les boissons du magasin 44 forment donc une série à elles seules. En croisant 54 magasins et 33 familles, on obtient 1 782 séries. Multipliez ce nombre par les 16 dates du test et vous retrouvez nos 28 512 prévisions. Comme les produits peuvent être vendus au poids, on ne parle ni de chiffre d’affaires ni forcément de pièces.

**Question possible** — Pourquoi une régression supervisée ? La cible est numérique et nous disposons d’exemples historiques avec la réponse.

## 3. Le QUID fixe les règles du projet

**Claudia · 1 min**

Le QUID est notre charte. La question part d’une décision de planning. L’univers définit les couples déjà observés et les données dont nous disposons au départ. Notre indicateur est la RMSLE, utilisée par Kaggle. Plus sa valeur est faible, mieux c’est. Pour prendre la décision, nous comparons chaque candidat à une règle très simple, répéter la semaine dernière. Il faut gagner en moyenne et sur au moins deux périodes sur trois. Si plusieurs familles sont à moins de 0,002 du meilleur score, nous privilégions la plus simple. Ce seuil est une convention choisie pour notre projet.

**Question possible** — Pourquoi plusieurs périodes ? Pour réduire le risque de privilégier une méthode qui aurait réussi sur une seule période particulière.

## 4. Une vente nulle reste une observation

**Claudia · 45 s**

Le fichier train fournit les ventes et test les lignes à prévoir. Le gabarit de soumission impose les identifiants. Quatre autres fichiers décrivent les magasins, les transactions, les événements et les prix du pétrole. Regardez les deux camemberts. À gauche, une vente à zéro est enregistrée, donc nous la gardons. À droite, un prix absent est inconnu. Nous l’excluons du calcul des prix. Les quatre 25 décembre absents ne sont pas assimilés à des fermetures certaines.

**Question possible** — Pourquoi le notebook indique-t-il aussi 32 % ? Les 31,3 % couvrent tout le train. Les 32 % concernent uniquement la période précédant la validation.

## 5. Les grands volumes tirent la moyenne vers le haut

**Claudia · 1 min**

Sur le camembert, chaque part mesure la proportion de lignes dans une tranche de ventes. La moitié des lignes ne dépasse pas 11 alors que la moyenne atteint presque 358. Les grandes ventes tirent cette moyenne vers le haut. Nous gardons les pics et apprenons sur le logarithme de un plus les ventes. Avant validation, l’asymétrie passe de 7,48 à 0,42. À droite, les prix concernent le pétrole, seul prix fourni. Les deux concentrations reflètent notamment les cours plus élevés en 2013 et 2014. La boîte contient la moitié centrale des prix et son trait indique la médiane.

**Question possible** — Pourquoi ajouter un ? Le logarithme de zéro est indéfini, alors que log(1 + 0) vaut zéro.

## 6. Le lien entre pétrole et ventes dépend du calcul

**Claudia · 1 min**

Nous regroupons les ventes, les promotions et les transactions par jour avant de joindre le prix du baril. Cela évite de répéter les tickets d’un magasin pour chaque famille. En vert les valeurs évoluent plutôt ensemble, en orange elles évoluent en sens contraire. À gauche, ventes et pétrole semblent fortement liés. À droite, nous retranchons à chaque mesure celle du même jour de la semaine précédente. La relation devient presque nulle, même sur les mêmes dates. La tendance des deux séries peut donc expliquer une partie du lien initial. Les transactions sont corrélées aux ventes, mais elles ne sont connues qu’après les achats.

**Question possible** — Pourquoi conserver les promotions ? Le plan est fourni dans le test. En entreprise, il faudrait vérifier qu’il était effectivement connu à la date du calcul.

## 7. Le week-end concentre la demande

**Claudia · 1 min**

Le graphique porte sur les ventes du réseau avant le 13 juin 2017. On compare des moyennes par jour, car il y a cinq jours de semaine et deux jours de week-end. Nous passons de 565 408 à 789 583, soit 39,6 % de plus. L’autocorrélation mesure la ressemblance d’une série avec elle-même décalée. Elle atteint 0,843 à sept jours contre 0,764 à un jour. Cela nous incite à comparer les mêmes jours. Sur les quatre années complètes, décembre dépasse en moyenne de 35 % la référence annuelle. Une tendance de fond peut aussi jouer.

**Question possible** — Comment obtenez-vous l’indice 135 ? Chaque décembre est rapporté à la moyenne des douze moyennes journalières mensuelles de son année, puis on moyenne les quatre indices en base 100.

## 8. Quelle information connaît-on le 15 août ?

**Claudia · 1 min**

Nous construisons 19 informations par ligne. Par exemple, pour prévoir un mercredi, nous regardons le dernier mercredi connu et les quatre ou huit mercredis précédant le départ. On ajoute le niveau récent, les zéros et la variabilité. Prenons le 30 août. Si nous utilisions les ventes du 23, nous donnerions une réponse future au modèle. Au soir du 15, le dernier mercredi observable reste le 9. Nous figeons ainsi les mêmes 56 jours d’historique pour tous les horizons. Le calendrier et les promotions prévues changent selon le jour à prédire.

**Question possible** — Comment avez-vous contrôlé ce risque ? Un test change les ventes futures et vérifie que les entrées restent identiques. Il ne garantit pas la disponibilité réelle du programme promotionnel.

## 9. Chaque fenêtre avance de 16 jours

**Claudia · 1 min**

Le camembert décrit une seule fenêtre. Sept blocs de seize jours donnent 112 jours de cibles d’apprentissage. Nous évaluons ensuite les seize jours suivants. Voilà pourquoi 112 sur 128 donne 87,5 %. Les 56 jours sont le recul nécessaire pour calculer les variables de chaque bloc. Nous avançons ensuite de seize jours pour tous les magasins ensemble. Les trois premières périodes servent à choisir. La quatrième contrôle ce choix. Le test officiel n’a pas de ventes connues. Béatrice va maintenant vous montrer les méthodes comparées.

**Question possible** — Le test local est-il totalement aveugle ? Il est réservé pour la sélection des modèles mais la première EDA avait déjà décrit tout l’historique.

## 10. Deux modèles apprennent à partir des ventes

**Béatrice · 1 min 15**

Nous avons d’abord répété une semaine. Pour prévoir seize jours, on répète sept jours deux fois et les deux premiers une troisième fois. Un pic exceptionnel risque alors de se répéter. Les profils saisonniers lissent les ventes de quatre ou huit jours comparables sur l’échelle logarithmique. Ensuite nous avons entraîné deux modèles différents. Ridge apprend des coefficients et pénalise les valeurs trop fortes. Le boosting construit une suite d’arbres. Chaque arbre corrige en partie les erreurs précédentes. Il peut par exemple distinguer une promotion selon le niveau de ventes habituel. Nous testons deux tailles d’arbre en conservant 80 étapes. Le nombre 15 correspond au maximum de feuilles par arbre.

**Question possible** — Quelle différence avec le bagging ? Le bagging moyenne des arbres entraînés séparément. Le boosting les construit en séquence pour réduire les erreurs.

## 11. Sept configurations sur les mêmes périodes

**Béatrice · 45 s**

Ce journal rassemble les sept configurations, chacune évaluée quatre fois. Les hypothèses ont été reformulées après les essais à partir des mesures enregistrées. Regardez les deux dernières lignes. Autoriser 31 feuilles au lieu de 15 n’améliore pas la moyenne de validation. Boost 15 gagne face à la semaine répétée sur les trois fenêtres et varie moins que Boost 31. Nous avons donc figé notre choix avant de comparer les résultats du contrôle local.

**Question possible** — Avez-vous entraîné sept modèles différents ? Nous avons testé sept configurations de quatre approches, dont deux familles d’apprentissage automatique.

## 12. Boost 15 réduit la RMSLE de 24,3 % en validation

**Béatrice · 1 min**

Pour chaque ligne, nous comparons le logarithme de un plus le volume prévu à celui de un plus le volume réel. Nous élevons les écarts au carré, prenons leur moyenne puis la racine carrée. Un score de zéro serait parfait. Sur les trois validations, le score passe de 0,52076 à 0,39426. Cela donne une réduction de 24,3 %. Sur le test local, nous divisons 0,44629 par 0,61704 puis soustrayons le résultat à un. On obtient une baisse de 27,7 %. Nous ne pouvons pas en déduire une économie de 27,7 % sur les stocks.

**Question possible** — Est-ce un taux de précision ? Non, nous mesurons la diminution relative d’une erreur logarithmique par rapport à une référence.

## 13. Pourquoi garder Boost 15 ?

**Béatrice · 1 min**

Si nous choisissions Boost 31 en regardant le test, nous réutiliserions notre contrôle final pour sélectionner le modèle. Nous gardons donc Boost 15. Regardez les écarts autour du 1er août. Le modèle sous-estime le pic, puis surestime les ventes le 12 août. La courbe représente les totaux, alors que la RMSLE compare les lignes individuelles. Le biais moyen réel moins prévu est positif de 10,49 par ligne. Les erreurs se compensent parfois. Les fournitures scolaires méritent un contrôle particulier. Il faudrait vérifier le calendrier scolaire avant d’attribuer l’erreur à la rentrée.

**Question possible** — Où se trompe-t-il le plus ? Le magasin 19, les fournitures scolaires et le 11 août arrivent en tête de trois classements distincts.

## 14. Magasin 44, rayon boissons

**Béatrice · 2 min 30**

0–25 s. Ouvrir le tableau de bord et préciser que la démonstration concerne août 2017. 25–50 s. Dans Exploration, choisir le magasin 44 et BEVERAGES. Montrer les week-ends. 50–95 s. Dans Prévisions, cliquer sur Générer les prévisions. Montrer le passage du 15 au 16 août et le total sur seize jours. Le modèle sauvegardé calcule les prévisions sans réentraînement. 95–120 s. Identifier les deux pics des 26 et 27 août et télécharger le CSV. 120–150 s. Dans Aide à la décision, proposer de vérifier les créneaux de réception. Si le serveur est indisponible, utiliser la courbe issue des prévisions sauvegardées.

**Question possible** — Pourquoi la somme des points peut-elle différer légèrement du total ? Les volumes quotidiens affichés sont arrondis. Le total est calculé avant arrondi.

## 15. Quelles vérifications avant un usage réel ?

**Béatrice · 1 min**

Nos dates sont anciennes et les fenêtres de validation sont proches. Nous ne savons pas si le modèle serait performant à Noël. Une rupture peut limiter les ventes observées alors que la demande reste forte. Avant un pilote, nous demanderions les ventes récentes, les calendriers de promotions datés et les coûts des erreurs. Nous comparerions les résultats par rayon à la méthode actuelle du magasin. Si les comportements changent, l’erreur peut augmenter. Nous proposerions une réévaluation hebdomadaire et un contrôle humain si le gain disparaît sur deux périodes successives.

**Question possible** — Le modèle est-il en production ? Non. Nous avons testé une démonstration historique. Le pilote reste à réaliser.

## 16. Les 26 et 27 août

**Béatrice · 30 s**

Pour revenir à la décision du départ, nous conseillerions au responsable des boissons du magasin 44 de vérifier les réceptions des 26 et 27 août. Notre modèle améliore la référence sur le test local. Il aide à repérer les jours de vigilance. Le responsable doit ensuite confronter la prévision aux stocks et aux contraintes de livraison. Merci, nous sommes prêtes à répondre à vos questions.

**Question possible** — Quelle suite donner au projet ? Tester plusieurs saisons et mesurer les coûts réels avec un magasin pilote.

## Justificatifs
[QUID](../QUID.md), [analyse exploratoire](../../notebooks/EDA_Store_Sales.ipynb), [variables](../DICTIONNAIRE_DONNEES.md), [journal des essais](../../reports/experiments/experiences.csv), [scores et erreurs](../../reports/RESULTATS.md), [limites](../LIMITES.md). Les chiffres du diaporama sont un instantané des résultats du projet.
