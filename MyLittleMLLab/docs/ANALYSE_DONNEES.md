# Ce que les sept fichiers permettent de conclure

Complément au notebook EDA_Store_Sales. Reproduire avec `python -m retailforecast.analysis`. Les agrégats mélangent des unités et des produits au poids. Ils renseignent sur l’activité, sans fournir de quantités à commander.

|Fichier|Lignes|Constat et conséquence|
|---|---:|---|
|train|3 000 888|Du 01/01/2013 au 15/08/2017. 1 684 dates avec chacune 1 782 clés distinctes. Les quatre 25 décembre sont absents. Pour conserver le bon jour de semaine, les retards utilisent alors zéro par hypothèse, sans apprendre sur une cible inventée.|
|test|28 512|16 dates consécutives du 16 au 31 août, mêmes séries, promotions disponibles.|
|sample_submission|28 512|Identifiants dans l’ordre du test. Reprendre uniquement id et sales.|
|stores|54|Une ligne par magasin. Jointure plusieurs vers un.|
|oil|1 218|43 prix absents. Corrélation de Pearson avec le total journalier sur dates communes de −0,705. Les tendances peuvent l’expliquer et le prix futur est inconnu. Variable exclue.|
|transactions|83 488|Comptage observé après les achats. L’utiliser le jour prévu révélerait une partie de l’activité.|
|holidays_events|350|12 jours transférés neutralisés, 12 dates de transfert actives. Exclure les 5 jours travaillés et 56 événements dont certains imprévisibles. Appliquer le calendrier selon pays, province ou ville et dédupliquer.|

Aucun doublon de ligne dans ces fichiers. Seul oil présente des valeurs manquantes. La cible vaut zéro dans 31,3 % des lignes. Le 99e centile atteint 5 507 et le maximum 124 717. Garder les pics, vérifier les extrêmes avec le métier et ajuster sur log(1 + ventes).

![Évolution et saisonnalité](../reports/figures/rythmes.png)

La moyenne quotidienne du réseau passe de 385 767 en 2013 à 790 834 en 2016, puis 855 582 sur 2017 incomplet. Les ouvertures peuvent jouer. Privilégier la dernière année. Le dimanche atteint 825 218 contre 505 269 le jeudi. Les autocorrélations des totaux à 1, 7 et 14 jours valent 0,766, 0,846 et 0,822. Tester une semaine répétée et plusieurs retards, sans présumer que chaque série suit le réseau.

Les moyennes par ligne vont de 48,5 au magasin 52 à 1 117 au 44, de 0,071 pour BOOKS à 3 777 pour GROCERY I. Identifier magasin et famille dans un modèle commun. Avec promotion, la médiane vaut 373 contre 3 sans promotion. Garder le nombre d’articles concernés mais la composition des groupes diffère.

Les 15 et fins de mois donnent 645 966 par jour contre 636 963 autrement. Ce faible écart motive un indicateur de paie publique à vérifier par retrait de variable. Les jours fériés retenus donnent 13 975 par magasin contre 11 691 autrement. Le calendrier peut aider mais ces écarts bruts ne prouvent aucun effet propre.

Du 2 au 15 avril 2016, le total quotidien moyen atteint 793 003. Du 16 au 29 avril, à partir du séisme, il atteint 922 942 (+16,4 %). Les fenêtres couvrent chacune deux semaines. Elles ne permettent pas d’isoler la cause de la hausse. Prévoir une revue humaine lors d’un choc.

Source des définitions et du contexte [Kaggle, données Store Sales](https://www.kaggle.com/competitions/store-sales-time-series-forecasting/data).
