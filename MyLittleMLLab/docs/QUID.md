## Q • Question
Quelles ventes quotidiennes prévoir sur 16 jours pour aider les responsables de Favorita en Équateur à anticiper les pics par famille et magasin ?

## U • Univers
54 magasins × 33 familles donnent 1 782 séries. À la clôture du 15 août 2017, on connaît les ventes passées, les magasins, les promotions planifiées fournies par Kaggle et le calendrier annoncé. On prévoit du 16 au 31 août sans transactions futures ni prix futurs du pétrole.

## I • Indicateurs
Minimiser la RMSLE, racine de la moyenne des carrés des écarts entre logarithmes de (1 + ventes) prévues et observées. Zéro est idéal. Le logarithme réduit le poids des gros volumes et le +1 accepte les zéros. La référence répète la dernière semaine connue.

## D • Décision
Comparer la RMSLE moyenne après les clôtures du 28 juin et du 14 juillet 2017 sur deux blocs disjoints de 16 jours. Exiger une amélioration moyenne et au maximum 5 % de dégradation par bloc, tolérance choisie pour la stabilité. Préférer le meilleur score admissible puis la simplicité à égalité. Réserver le 31 juillet au 15 août au contrôle final sans réglage. Ce bloc était déjà visible dans les anciens résultats. Une amélioration permet une démonstration, une mise en service exige des données récentes et une mesure des coûts terrain.

**À l’oral** — Nous aidons le responsable à repérer les journées chargées. Nous simulons ce qu’il savait à chaque clôture et vérifions si notre modèle fait mieux que répéter la semaine passée.

## Décision après expérimentation
Le boosting à 100 arbres gagne sur les deux fenêtres (0,3852 et 0,4059). Au contrôle local, son erreur atteint 0,4197 contre 0,6170 pour la référence. Nous le retenons pour une démonstration historique supervisée. Le magasin 50 et les fournitures scolaires demandent une vigilance particulière.
