# Le boosting réduit l’erreur locale de 32,0 %

Sur les 28 512 observations du 31 juillet au 15 août 2017, la RMSLE passe de 0,6170 à 0,4197. Cette réduction relative ne mesure ni une précision de classification ni une économie financière. Aucun score Kaggle enregistré.

|Modèle et famille|Validation moyenne|Contrôle local|Gain en validation|Ajustement moyen|Atout|Limite|
|---|---:|---:|---:|---:|---|---|
|Semaine répétée, naïf saisonnier|0,5194|0,6170|0 %|0 s|Lisible|Reproduit les anomalies|
|Ridge, linéaire régularisé|0,8229|0,9033|−58,4 %|10,00 s|Effets additifs simples|Relations non linéaires mal décrites|
|Boosting, 60 arbres|0,4011|0,4388|22,8 %|14,77 s|Interactions|Moins bon sur les deux fenêtres que 100|
|**Boosting, 100 arbres**|**0,3956**|**0,4197**|**23,8 %**|**10,91 s**|Meilleur sur les deux fenêtres|Erreurs cumulées et explicabilité|

Moyenne arithmétique des RMSLE des blocs du 29 juin au 14 juillet et du 15 au 30 juillet. Gain = 1 − score moyen / référence moyenne. Durées de fit seules, sensibles à la charge de la machine. On ne peut conclure que davantage d’arbres accélèrent le calcul. Réajustement final au 15 août en 6,32 s sur 648 648 lignes. Voir [mesures brutes](model_comparison.csv).

![Scores et totaux journaliers](figures/scores.png)

Le modèle choisi passe de 0,3852 à 0,4059 puis 0,4197. La dégradation appelle à la prudence. Le choix reste meilleur que la référence à chaque date. Seulement trois blocs d’été et un contrôle déjà exploré dans les anciens rapports ne permettent pas d’écarter un surapprentissage saisonnier. La dernière fenêtre est exclue du choix dans le code. Une nouvelle période serait nécessaire pour un test entièrement inédit.

![Résidus et segments difficiles](figures/erreurs.png)

Le résidu logarithmique moyen (réel moins prévu) vaut −0,0145. Le total prévu atteint 13 625 669 contre 13 319 180 observés, soit environ 2,3 % de surestimation en volume agrégé. Les erreurs peuvent se compenser. Le 11 août est le jour le plus difficile (0,4492), suivi du 12 et du 13. Les magasins 50 et 19 atteignent 0,5695 et 0,5694. SCHOOL AND OFFICE SUPPLIES atteint 0,8287 contre 0,6742 pour GROCERY II. Vérifier localement les calendriers scolaires et promotions avant d’interpréter ces pics. La cause reste à établir.

La soumission historique contient 28 512 lignes, minimum 0 et maximum 13 847,31. Le test Kaggle ne contient aucune cible. Aucune soumission externe.
