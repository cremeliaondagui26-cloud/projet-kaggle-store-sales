# 48 questions à travailler à deux

## Cadrage

1. **Pourquoi cette compétition ?** Elle relie une prévision quotidienne à une décision compréhensible, préparer une réception. On peut rejouer exactement seize jours passés pour évaluer la méthode.
2. **Quel est le QUID ?** Prévoir les volumes, sur les couples existants, mesurer la RMSLE face à la semaine précédente et décider si le gain permet un essai supervisé.
3. **Pourquoi seize jours ?** Le test couvre le 16 au 31 août 2017 inclus. Nous reproduisons cette durée à chaque simulation.
4. **Que représente une ligne ?** Une date, un magasin et une famille. Ce n’est ni un ticket ni un produit individuel.
5. **Pourquoi 28 512 prévisions ?** 54 magasins × 33 familles × 16 jours.
6. **Pourquoi une régression ?** La sortie est un volume numérique, parfois fractionnaire si les produits sont pesés.
7. **Pourquoi éviter l’accuracy ?** Une quasi-égalité et une énorme erreur seraient deux échecs identiques si l’on exigeait une valeur exacte.
8. **Que mesure la RMSLE ?** L’écart quadratique moyen sur les logarithmes des volumes augmentés de un, suivi d’une racine. Plus bas est préférable.
9. **Pourquoi ajouter un ?** Pour transformer aussi les ventes nulles sans calculer le logarithme de zéro.
10. **Que signifie 0,44629 ?** C’est notre erreur logarithmique locale sur 28 512 lignes. Elle n’est ni un pourcentage ni un résultat du classement Kaggle.

## Données

11. **Pourquoi garder les zéros ?** Ils peuvent refléter une absence de ventes. Les enlever surestimerait les séries intermittentes.
12. **Quels jours manquent ?** Les quatre 25 décembre de 2013 à 2016. Leur absence ne démontre pas à elle seule une fermeture.
13. **Pourquoi 32 % ici contre 31,3 % dans le notebook ?** La première proportion s’arrête le 12 juin avant validation. La seconde porte sur tout l’historique.
14. **Quel indice de saisonnalité ?** Avant validation, la corrélation des totaux à sept jours atteint 0,843 contre 0,764 à un jour. Une tendance partagée joue aussi.
15. **Comment traitez-vous les promotions ?** Nombre annoncé transformé par log1p et niveau habituel sur 28 jours. Le calendrier du test est disponible.
16. **Peut-on conclure qu’une promotion cause une hausse ?** Non. Les articles et périodes sélectionnés peuvent déjà avoir une demande élevée.
17. **Comment traitez-vous les fêtes déplacées ?** Nous écartons les dates nationales transférées et retenons les dates effectives Transfer. Une seule indicatrice par jour évite les doublons.
18. **Pourquoi inclure les salaires ?** Nous testons le 15 et la fin du mois comme indices de calendrier. L’écart descriptif est faible et leur apport isolé reste inconnu.
19. **Pourquoi exclure le pétrole ?** Les cours réalisés à seize jours sont inconnus au départ. Leur corrélation négative ne suffit pas à justifier leur emploi.
20. **Pourquoi exclure les transactions ?** Le nombre de tickets d’une journée future ne sera connu qu’après cette journée.
21. **Et le séisme ?** Les volumes moyens des quatorze jours à partir du 16 avril 2016 dépassent les quatorze précédents. Nous n’utilisons pas une connaissance rétrospective du choc.
22. **Comment distinguer les magasins ?** Les historiques sont calculés séparément pour chaque couple. Le modèle apprend ensuite une fonction commune, sans supposer que le magasin 44 vaut deux fois le 22.

## Prévision et validation

23. **Pourquoi des retards ?** Les mêmes jours récents donnent un ordre de grandeur propre à chaque rayon.
24. **Quelle baseline ?** Répéter la dernière semaine connue deux fois, puis les deux premiers jours.
25. **Que se passe-t-il à J+8 ?** Le naïf reprend la même observation que pour J+1. Aucun résultat de la première semaine future n’est disponible.
26. **Pourquoi une moyenne mobile ?** Plusieurs observations réduisent l’influence d’un pic isolé. En contrepartie, le modèle réagit plus lentement.
27. **Pourquoi 56 jours ?** Cela donne huit occurrences de chaque jour et permet de comparer un profil court à un profil plus stable.
28. **Pourquoi sept blocs d’apprentissage ?** Huit blocs auraient fait entrer un Noël absent dans la première grille. Sept blocs complets représentent 199 584 exemples.
29. **Comment éviter la fuite temporelle ?** Chaque grille se termine la veille du départ. Le calcul est testé en changeant les cibles futures et en vérifiant que les variables restent identiques.
30. **Pourquoi éviter un découpage aléatoire ?** Il placerait des jours futurs de la même série dans l’entraînement et ne simulerait pas un lancement réel.
31. **Comment comparer les modèles ?** Même grille, mêmes journées, mêmes trois départs et même RMSLE. Nous comparons les moyennes et les dispersions.
32. **Pourquoi réutiliser un ancien bloc de validation ?** Au départ suivant ces ventes sont déjà observées. Elles deviennent des données légitimes.
33. **Le dernier test est-il totalement indépendant ?** Il est exclu de la sélection, mais l’EDA initiale a déjà résumé tout le train. Les périodes proches partagent aussi un contexte.
34. **Pourquoi ne pas utiliser la soumission pour évaluer ?** Les véritables ventes du test Kaggle ne figurent pas dans les CSV fournis.

## Choix et limites

35. **Pourquoi Ridge ?** Elle donne un repère linéaire régularisé, rapide, avec 0,40955 en validation pour alpha 1 000.
36. **Quelle différence entre bagging et boosting ?** Le bagging moyenne des arbres construits séparément. Le boosting ajoute chaque arbre pour réduire l’erreur des précédents.
37. **Quelle famille a gagné ?** Le boosting d’arbres de régression par histogrammes, qui combine niveau, calendrier et promotion avec des seuils.
38. **Que signifie 15 dans Boost 15 ?** Un maximum de quinze feuilles par arbre. Le modèle comporte 80 étapes de correction.
39. **Pourquoi pas un réseau neuronal ?** Nous disposions de variables tabulaires et d’un budget limité. Les arbres donnent un gain mesuré. Aucun test ne permet de classer un réseau non entraîné.
40. **Pourquoi pas Boost 31 ?** Son test est meilleur, mais sa validation moyenne et sa stabilité sont moins bonnes. Rechoisir après le test compromettrait son rôle.
41. **Comment obtient-on 27,7 % ?** Un moins 0,44629 divisé par 0,61704, exprimé en pourcentage. Il s’agit de la baisse de RMSLE locale.
42. **Le modèle généralise-t-il ?** Il conserve un gain sur les seize jours réservés, mais son erreur passe de 0,394 à 0,446. La généralisation annuelle reste inconnue.
43. **Y a-t-il surapprentissage ?** C’est possible. Sept configurations sur trois périodes proches peuvent favoriser une solution locale. Il faudrait davantage de saisons.
44. **Où se trompe-t-il le plus ?** Sur le test, le magasin 19 atteint 0,657, les fournitures scolaires 1,082 et le 11 août 0,504. Ces classements sont distincts.
45. **Comment fonctionne le bouton ?** Il filtre un couple, calcule les mêmes variables que l’entraînement, recharge le modèle en cache et renvoie seize volumes exportables.
46. **Pourquoi ne pas commander automatiquement ?** Nous ignorons les stocks, délais, livraisons attendues et coûts. Le responsable doit vérifier les journées signalées.
47. **Et si les habitudes changent ?** Suivre les distributions et les erreurs par rayon, suspendre les recommandations si le gain disparaît et revalider un modèle actualisé.
48. **Que feriez-vous avec davantage de temps ?** Tester des fenêtres de Noël et rentrée, isoler l’apport des variables par retrait successif, ajouter les fêtes locales et mesurer les coûts en pilote.
