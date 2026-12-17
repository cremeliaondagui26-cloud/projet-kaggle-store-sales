# Soutenance • RetailForecast AI

16 minutes de présentation, puis 4 minutes pour quatre questions individuelles. Répartition proposée, indépendante des contributions. A présente les diapositives 1 à 6, B les diapositives 7 à 11. Chacun dispose de 8 minutes. Ouvrir le [support local](SOUTENANCE.html) et Streamlit avant l’oral. Utiliser les flèches du clavier.

## 1. Quelles journées préparer en priorité ? • A • 1 min 00

**À montrer** — RetailForecast AI • Favorita, Équateur. Anticiper les ventes pour mieux décider

**Discours** — Placez-vous le soir du 15 août 2017. Le responsable doit préparer les deux prochains week-ends. Trop de produits frais peuvent finir à la poubelle. Une livraison insuffisante peut laisser un rayon vide. Notre première décision est de repérer les jours qui méritent son attention. Nous allons vérifier si les données permettent de faire mieux que reprendre son planning de la semaine passée.

**Question possible** — Quel utilisateur visez-vous ?

## 2. Le QUID fixe la règle de décision • A • 1 min 30

**À montrer** — 54 magasins × 33 familles × 16 jours. 28 512 ventes quotidiennes à prévoir

**Discours** — La question porte sur la vente quotidienne par famille et par magasin. L’univers comprend les 1 782 couples déjà connus de Favorita. Nous disposons de l’historique, du calendrier et des promotions annoncées. Notre indicateur est la RMSLE de Kaggle. Plus elle est faible, mieux c’est. Pour décider, nous demandons un gain moyen et au moins deux victoires sur trois contre la référence. À 0,002 du meilleur score, nous privilégions la famille la plus simple. Elle évite de retenir un modèle qui ne réussirait que sur une seule période.

**Question possible** — Pourquoi ce seuil de stabilité ?

## 3. Le dimanche concentre les ventes • A • 1 min 30

**À montrer** — 825 218 le dimanche contre 505 269 le jeudi. [Graphique](../../reports/figures/rythmes.png)

**Discours** — Sur les trois millions de lignes, les totaux de la semaine précédente ressemblent davantage à ceux du jour que le total de la veille. Montrez les deux barres du week-end. La corrélation à sept jours atteint 0,846. La tendance monte aussi, en partie peut-être parce que le réseau évolue. Nous retenons donc sept blocs récents de seize jours pour apprendre et la semaine précédente pour référence. Ces totaux regroupent des unités différentes, utiles pour comparer le rythme du réseau.

**Question possible** — Ce rythme vaut-il pour tous les rayons ?

## 4. Que savait-on la veille ? • A • 1 min 30

**À montrer** — Les promotions sont planifiées. Les passages en caisse restent inconnus. Médiane avec promotion 373 • sans promotion 3

**Discours** — Une opération commerciale peut être prévue à l’avance. Le nombre de tickets de demain arrive après les achats. Nous gardons la première information et écartons la seconde. La médiane change fortement avec les promotions, mais les produits comparés diffèrent. On ne peut promettre une hausse en lançant une promotion. Nous appliquons aussi les jours fériés nationaux à la date effective. Les événements imprévisibles comme le séisme ne doivent pas apparaître dans le calendrier du modèle.

**Question possible** — Que faire si la promotion est annulée ?

## 5. Les 16 jours partagent le même historique • A • 1 min 15

**À montrer** — Les mercredis 16 et 23 août utilisent le mercredi 9 août observé. 56 jours connus • profils sur 4 et 8 semaines

**Discours** — Pour le mercredi 16, nous disposons du 9. Pour le mercredi 23, le 16 appartient déjà au futur. Nous repartons donc du 9 et des mercredis précédents. La référence répète simplement la semaine. Le modèle apprend à combiner cette information avec le niveau récent et le contexte. Les moyennes s’arrêtent au 15 août. Un seul modèle prédit directement les seize jours en tenant compte de la distance à la date de départ.

**Question possible** — Pourquoi décaler avant la moyenne ?

## 6. Quatre périodes reproduisent la décision • A • 1 min 15

**À montrer** — Départs le 13 juin, le 29 juin, le 15 juillet et le 31 juillet. Trois validations, puis un contrôle local

**Discours** — À chaque date, tous les magasins s’arrêtent le même soir. Nous réapprenons sur le passé et prévoyons seize journées sans correction intermédiaire. Les trois premières périodes servent à choisir. La quatrième vérifie ce choix. Un ancien rapport contenait déjà cette période, donc nous ne la présentons pas comme un test aveugle. Le test Kaggle commence seulement le lendemain du contrôle. Ses ventes sont inconnues.

**Question possible** — Pourquoi éviter le tirage aléatoire ?

## 7. Les arbres améliorent la référence • B • 1 min 30

**À montrer** — RMSLE moyenne des trois validations • plus bas est préférable. Semaine 0,5208 | Profil 8 semaines 0,4217 | Ridge 1000 0,4095 | Boost 15 feuilles 0,3943

**Discours** — Ridge additionne des contributions régularisées. Le résultat améliore celui de la semaine répétée et des profils moyens. Le boosting ajoute de petits arbres qui corrigent progressivement les erreurs. Il peut distinguer une promotion habituelle d’une promotion exceptionnelle. Avec 80 étapes de correction, limiter chaque arbre à 15 feuilles donne une moyenne légèrement meilleure et plus stable qu’avec 31 feuilles.

**Question possible** — En quoi une forêt aléatoire diffère-t-elle ?

## 8. L’erreur baisse de 27,7 % au contrôle • B • 1 min 15

**À montrer** — 0,4463 pour le boosting contre 0,6170 pour la semaine répétée. [Graphique](../../reports/figures/ventes.png)

**Discours** — Nous calculons la différence entre les logarithmes de un plus les ventes prévues et observées. On élève les écarts au carré, on en prend la moyenne puis la racine. Le logarithme réduit le poids des très gros rayons. Le gain annoncé divise la réduction de cette erreur par l’erreur de la référence. La courbe des totaux montre que le modèle suit les pics sans en retrouver exactement la hauteur.

**Question possible** — Est-ce un score officiel Kaggle ?

## 9. Les fournitures scolaires restent difficiles • B • 1 min 30

**À montrer** — RMSLE de 1,082 pour les fournitures scolaires. [Graphique](../../reports/figures/family.png)

**Discours** — Le modèle sous-estime les ventes de 10,49 en moyenne par ligne. Ce chiffre global masque des erreurs qui se compensent. Montrez la famille scolaire et le magasin 19. Le 11 août est la journée la plus difficile du contrôle. Il faudrait vérifier les calendriers scolaires et les promotions avant d’en tirer une explication. Avec seulement quatre périodes d’été, nous ne pouvons pas garantir la même performance à Noël.

**Question possible** — Quel signe indique une surestimation ?

## 10. Démonstration au magasin 44 • B • 2 min 30

**À montrer** — BEVERAGES • 141 999 ventes prévues sur 16 jours. 26 août ≈ 12 113 | 27 août ≈ 12 113 | 19 août ≈ 11 351

**Discours** — 0–25 s. Ouvrir le tableau de bord et rappeler le cadre historique. 25–55 s. Explorer le magasin 44, BEVERAGES, puis repérer le rythme du dimanche. 55–100 s. Dans Prévisions, sélectionner le même couple et cliquer sur Générer les prévisions. Montrer la transition du 15 au 16 août et le total. 100–130 s. Lire les deux jours au maximum prévu et télécharger le CSV. 130–150 s. Ouvrir Aide à la décision et proposer de vérifier les créneaux de livraison. En cas de panne, présenter les trois valeurs de cette diapositive calculées dans la soumission locale.

**Question possible** — Le bouton relance-t-il un apprentissage ?

## 11. Une aide à la planification sous conditions • B • 1 min 15

**À montrer** — Vérifier les pics avec le magasin avant toute commande. Données récentes • stocks et délais • suivi des erreurs

**Discours** — Notre réponse au responsable est de regarder en priorité les 26 et 27 août pour cette famille. Les deux valeurs sont proches, leur classement exact importe peu. Pour commander, il manque les stocks et les livraisons attendues. Avant un pilote, nous demanderions des observations récentes et des versions datées des promotions. Nous surveillerions les erreurs par rayon et testerions une mise à jour hebdomadaire. La démonstration historique est exploitable. Le passage en production reste à valider.

**Question possible** — Quand faut-il revenir à la référence ?
