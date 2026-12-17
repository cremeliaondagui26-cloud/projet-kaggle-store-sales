# Charte QUID • RetailForecast AI

## Question
Quel volume de ventes prévoir pour chaque magasin et famille, chacun des 16 prochains jours, afin de préparer le planning de réception et les contrôles de stock ?

## Univers
Une observation correspond à une date, un magasin et une famille en Équateur. Périmètre attendu de 54 × 33 séries quotidiennes. Au soir du 15 août 2017, seules les ventes passées, l'identité des séries, le calendrier et les promotions planifiées du 16 au 31 sont admis. On suppose le plan promotionnel figé à chaque origine historique. Exclure les transactions futures, le prix futur du pétrole et les événements imprévisibles.

## Indicateurs
Réduire la RMSLE, racine de la moyenne des carrés des écarts entre log(1 + prévision) et log(1 + vente). Zéro signifie concordance parfaite. Le logarithme limite le poids des très gros volumes et accepte les zéros. Un même écart absolu pèse davantage à faible niveau. Comparer à la répétition de la dernière semaine connue. Examiner aussi les résidus en volume, le coût de calcul et les séries difficiles.

## Décision avant expérience
Trois blocs consécutifs de 16 jours précèdent le dernier bloc réservé. Exiger une amélioration moyenne et au moins deux victoires sur trois face à la référence. À 0,002 ou moins du meilleur score moyen, préférer la famille la plus simple puis le meilleur score moyen dans cette famille. Ce seuil est une convention de projet. Examiner la dispersion et le temps de calcul. Geler le choix avant de tester du 31 juillet au 15 août. Si le gain disparaît, suspendre toute recommandation opérationnelle. Même en cas de succès, décision humaine et essai sur données récentes requis.

## Décision après expérience
Boost 15 gagne les trois comparaisons face à la semaine répétée. Sa RMSLE moyenne vaut 0,39426 contre 0,52076. Son écart type de 0,00637 est inférieur à celui de Boost 31 (0,00993). Il conserve un gain relatif de 27,7 % sur le test local (0,44629 contre 0,61704). Démonstration historique utilisable avec supervision. Aucune commande automatique. Le test reste court et le rayon fournitures scolaires atteint 1,082.

**Version orale.** Nous prévoyons seize jours de ventes sur les couples déjà observés. Nous faisons mieux que répéter la semaine dernière sur trois simulations puis sur un bloc réservé. Nous recommandons un contrôle des pics avant toute décision.
