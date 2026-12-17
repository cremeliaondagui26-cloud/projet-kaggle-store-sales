# 48 questions pour s’entraîner à deux

1. **Pourquoi cette compétition ?** Elle oblige à simuler une décision datée et permet de confronter un modèle à une règle compréhensible en magasin.

2. **Quel est votre QUID ?** Prévoir les ventes sur 16 jours pour 1 782 couples, minimiser la RMSLE et retenir un gain stable avant une démonstration supervisée.

3. **Pourquoi 16 jours ?** Le test va du 16 au 31 août 2017 inclus. Nous reproduisons cette durée à chaque coupure.

4. **Que représente une ligne ?** Les ventes d’une famille dans un magasin à une date. Le magasin 44 a 33 lignes par jour observé.

5. **Pourquoi des ventes décimales ?** Certains produits se vendent au poids. Arrondir systématiquement perdrait cette information.

6. **Pourquoi la RMSLE ?** Kaggle la demande et le logarithme réduit le poids des écarts sur les très gros volumes comme GROCERY I.

7. **Pourquoi ajouter un ?** Environ 31,3 % des ventes sont nulles. Le logarithme de 1 vaut zéro.

8. **Pourquoi exclure l’accuracy ?** On prédit une quantité continue. Manquer de 1 ou de 1 000 ne doit pas compter comme la même erreur.

9. **Que signifie 0,4197 ?** C’est la racine de l’écart quadratique moyen en échelle logarithmique sur le contrôle local.

10. **D’où vient le gain de 32 % ?** Un moins 0,4197 divisé par 0,6170, avec la division effectuée en premier. C’est une baisse de RMSLE.

11. **Quelle référence ?** Répéter les sept derniers jours connus pour chaque couple jusqu’à couvrir les seize jours.

12. **Pourquoi hebdomadaire ?** Sur les totaux du réseau, la corrélation à sept jours atteint 0,846 contre 0,766 à un jour.

13. **Pourquoi des retards ?** Hier renseigne sur le niveau récent. Sept, quatorze et vingt-huit jours permettent de retrouver le même jour de semaine.

14. **Comment calculer la moyenne mobile ?** Dans chaque série on décale d’abord les ventes d’un jour puis on moyenne les 7 ou 28 valeurs passées.

15. **Que fait-on le 23 août ?** Le retard à sept jours reprend la prévision du 16 août, puisque les observations s’arrêtent le 15.

16. **Pourquoi éviter une séparation aléatoire ?** Une vente de juillet pourrait être prédite par un modèle déjà ajusté sur août. La démonstration serait irréaliste.

17. **Quelles sont les coupures ?** 28 juin et 14 juillet pour comparer, 30 juillet pour le contrôle. Toutes les séries changent de bloc ensemble.

18. **Le contrôle est-il totalement indépendant ?** Le code l’exclut du choix mais l’ancien rapport montrait déjà cette période. Il faudrait une période nouvelle pour un test aveugle.

19. **Comment tester une fuite ?** Modifier la cible future et vérifier que les variables passées restent identiques. On vérifie aussi que retirer les ventes futures laisse les prédictions inchangées.

20. **Pourquoi reconstruire les 25 décembre ?** Sinon le septième enregistrement précédent pourrait tomber huit jours avant. Les zéros de contexte sont une hypothèse.

21. **Quel historique pour apprendre ?** 365 jours calendaires plus 28 jours pour initialiser les retards. Un Noël absent laisse 364 jours de cibles par série.

22. **Quelles promotions connaissez-vous ?** Le nombre de produits en promotion est fourni dans test. En validation, on suppose le plan historique connu à la clôture.

23. **Pourquoi éviter une conclusion causale ?** La médiane monte de 3 à 373 avec promotion mais les rayons et les dates diffèrent. On ne connaît pas la vente du même jour sans intervention.

24. **Pourquoi exclure les transactions ?** Le nombre de tickets de demain serait un indice sur les achats de demain, indisponible ce soir.

25. **Et le pétrole ?** La corrélation brute vaut −0,705 sur dates communes. Les tendances peuvent la produire et le prix futur est incertain.

26. **Comment gérer les jours déplacés ?** On retire les 12 dates signalées comme transférées et on garde les dates effectives selon la zone géographique.

27. **Pourquoi inclure les paies ?** Les 15 et fins de mois montrent un petit écart brut. L’indicateur est connu à l’avance, sa valeur ajoutée reste à isoler.

28. **Que révèle le séisme ?** La moyenne des deux semaines à partir du 16 avril 2016 dépasse les deux précédentes de 16,4 %. On ne peut attribuer tout l’écart au séisme.

29. **Pourquoi Ridge ?** C’est un témoin linéaire régularisé. Son score de 0,8229 en validation montre que cette formulation additive échoue face à la semaine répétée.

30. **Que fait alpha dans Ridge ?** Avec alpha 10 on pénalise les gros coefficients après standardisation. Cela limite la sensibilité aux variables corrélées.

31. **Quelle famille gagne ?** Le gradient boosting sur arbres de régression. Chaque nouvel arbre corrige une partie des erreurs restantes.

32. **Bagging ou boosting ?** Une forêt moyenne des arbres indépendants. Notre boosting ajoute des corrections successives avec un pas de 0,08.

33. **Pourquoi 100 arbres ?** La moyenne passe de 0,4011 avec 60 arbres à 0,3956 avec 100. Les deux blocs s’améliorent.

34. **Pourquoi ne pas essayer aussi XGBoost ?** Nous avons déjà un modèle d’arbres séquentiels. Comparer davantage de saisons serait plus informatif avant une autre bibliothèque.

35. **Peut-il surapprendre ?** Oui. Les blocs sont proches en été. Nous limitons les feuilles à 31 et conservons une période hors sélection.

36. **Comment savoir si le score est bon ?** Le gain se maintient sur les trois périodes. La valeur économique reste inconnue sans coûts de pertes ni stocks.

37. **Quelle famille surveiller ?** SCHOOL AND OFFICE SUPPLIES atteint 0,8287 sur le contrôle. Vérifier les dates de rentrée avant toute décision.

38. **Quel magasin pose problème ?** Le 50 atteint 0,5695 de RMSLE, proche du 19. Il faut examiner les séries locales.

39. **Que signifie un résidu négatif ?** Avec réel logarithmique moins prévu logarithmique, la prévision est trop haute. La moyenne vaut −0,0145.

40. **Comment fonctionne l’application ?** Streamlit charge le modèle local en cache puis reconstruit les retards sur le couple choisi, jour après jour.

41. **Que montre la démonstration ?** Pour le magasin 44 et GROCERY I, les 27 et 20 août dominent. Le responsable peut vérifier les capacités de réception.

42. **Pourquoi ne pas commander le total prévu ?** Il manque les stocks disponibles, livraisons attendues, délais et contraintes de lots.

43. **Que faire si les habitudes changent ?** Comparer chaque semaine les erreurs au naïf et la fréquence des zéros. Suspendre les recommandations dégradées et tester un réentraînement.

44. **Quelle différence entre les deux CSV ?** Le téléchargement magasin contient 16 lignes détaillées. La soumission contient 28 512 identifiants avec uniquement id et sales.

45. **Quel score Kaggle ?** Aucun score enregistré. Le fichier local respecte le format, les cibles officielles restent cachées.

46. **Avec davantage de temps ?** Ajouter des validations de décembre, retirer les promotions pour mesurer leur apport et comparer la récursion à des modèles directs.

47. **Peut-on déployer aujourd’hui ?** Les données s’arrêtent en 2017. Il faut des observations récentes, des plans datés, un pilote et une validation des droits.

48. **Comment vérifier le rôle de l’IA ?** Expliquer une prédiction à la main, lire le code et montrer les tests et les scores recalculés. L’assistance de Codex doit être signalée.
