# Journal des décisions

Précision de traçabilité. La charte initiale mentionnait le temps comme dernier critère à scores proches. Le code a départagé les variantes d’une même famille selon la moyenne de validation, plus reproductible que le chronométrage. La charte finale reflète cette règle. Les deux critères favorisent ici Boost 15. Aucun score du test local ne participe à ce calcul.

## Quel historique utiliser ?
Le niveau du réseau évolue et un 25 décembre manque chaque année. Une interpolation donnerait une précision artificielle sur les fermetures. Nous avons comparé des profils de quatre et huit semaines et utilisé 56 jours complets pour les variables. Le premier essai avec huit blocs d’apprentissage remontait au Noël absent. Sept blocs de 16 jours fournissent 199 584 exemples par entraînement. Le premier bloc de cibles commence le 21 février 2017. La période reste courte. Une alternative serait de représenter les fermetures explicitement.
À l’oral, expliquer pourquoi une date absente ne vaut pas zéro.

## Comment regarder 16 jours devant soi ?
Une approche récursive réemploierait les estimations dès la première semaine, avec propagation d'erreur. Nous utilisons une seule fonction partagée entre les horizons et lui donnons le rang du jour. À chaque départ, nous gelons 56 jours d’historique. Par exemple pour le mercredi 30 août, le dernier mercredi connu reste le 9 août. Les valeurs des 16 et 23 août sont inconnues. Recalculer les lags sur tout le fichier avant de découper aurait pu les révéler.

Chaque couple a son dernier jour comparable, ses moyennes de logarithmes des 4 et 8 mêmes jours, ses niveaux sur 7 et 28 jours, sa dispersion et sa proportion de zéros sur 28 jours. Jour de semaine, week-end, échéance de paie, fête nationale effective et horizon représentent le calendrier. Les indicatrices de jours permettent à Ridge de distinguer lundi et dimanche sans leur imposer une distance. Le week-end est redondant mais permet aux arbres une coupure directe. La régularisation stabilise Ridge. Le mois n’est pas estimable sur un cycle annuel avec sept blocs.

Le nombre d’articles en promotion est transformé par log(1+x), avec la moyenne des promotions des 28 derniers jours transformée pareillement. Les calendriers de promotions passées sont supposés connus comme le plan du test. Cette hypothèse doit être vérifiée pour un pilote. Ne pas utiliser les transactions ni le pétrole réalisés. Les fêtes déplacées sont exclues au jour initial et les dates Transfer sont incluses. Un test d’appartenance évite les doublons de jointure. Aucun événement imprévu rétrospectif n’entre dans les variables.

L’historique par couple décrit le niveau du magasin et de la famille sans traiter leur numéro comme une grandeur. Les types et clusters de stores.csv et les fêtes locales restent à tester avec des fenêtres plus longues. Aucune étude d’ablation ne prouve l’apport isolé de chaque variable.
À l’oral, décrire les informations disponibles au soir du 15 août.

## Comment faire un choix équitable ?
Un tirage aléatoire mélangerait passé et futur. Les départs de validation sont les 13 juin, 29 juin et 15 juillet. Chaque bloc dure 16 jours et contient 28 512 cibles. Tous les couples partagent la coupure. Les fenêtres déjà terminées deviennent disponibles à l’origine suivante. Standardisation et apprentissage sont refaits uniquement sur les sept blocs antérieurs. Aucun arrêt anticipé sur échantillon aléatoire. Le test local va du 31 juillet au 15 août et ne sert pas au choix. Le modèle de soumission intègre ensuite ce bloc. Le test Kaggle ne contient pas les cibles.

La RMSLE s’obtient en élevant au carré chaque différence de log(1 + volume), puis en prenant la moyenne et sa racine. Le classement utilise la moyenne des trois RMSLE. Ce score ne dit rien du coût unitaire d’une rupture. Le volume moyen absolu des erreurs complète le diagnostic. Une validation plus longue incluant Noël est préférable avant déploiement.
À l’oral, distinguer la répétition de trois examens blancs du dernier contrôle.

## Faut-il plus de complexité ?
|Candidat | Mécanisme et intérêt | Résultat et faiblesse |
|---|---|---|
|Semaine | Répéter sept jours connus deux fois et les deux premiers jours. Aucun ajustement | 0,52076. Reproduit les pics |
|Profils | Moyenne des log-ventes du même jour sur 4 ou 8 semaines, retour par exp(x) moins 1 | 8 semaines gagne avec 0,42167. Lent face à un changement |
|Ridge | Somme pondérée de variables standardisées, pénalité sur les grands coefficients. Alpha 10 ou 1 000 | 1 000 gagne avec 0,40955. Sans interactions explicites les effets s’additionnent |
|Boosting par histogrammes | Regrouper les valeurs en intervalles et ajouter des arbres qui corrigent progressivement les erreurs. 80 étapes de taille 0,1, pénalité L2 de 2 et plafond de 15 ou 31 feuilles | 15 feuilles donne 0,39426. Extrapolation difficile et surapprentissage possible |

Les deux modèles appris minimisent l’erreur quadratique sur log(1 + ventes). Inversion par expm1 et plancher zéro. Cela peut sous-estimer les gros volumes. Le bagging d’une forêt moyenne des arbres entraînés en parallèle sur des échantillons différents. Le boosting corrige les erreurs en séquence. Nous avons limité le coût et le nombre d’essais en utilisant une seule famille d’arbres, sans dépendance supplémentaire à XGBoost ou CatBoost. Aucune supériorité sur ces alternatives non testées n’est établie.

La règle inscrite au QUID privilégie les familles simples à 0,002 près. Dans la même famille le score moyen départage les variantes. Boost 15 gagne, avec moins de dispersion et des arbres plus petits. Le gain de validation de 24,3 % est une baisse relative d’erreur. Le test augmente à 0,44629 et reste meilleur que 0,61704. Boost 31 y atteint 0,44045, sans remettre le choix en jeu. L’écart de validation entre les deux reste trop faible pour proclamer une supériorité universelle. Temps mesurés dans [le bilan](../reports/RESULTATS.md).
À l’oral, défendre le protocole plutôt que le meilleur chiffre isolé.
