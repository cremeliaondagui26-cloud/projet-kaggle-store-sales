# Suivre une prévision dans le code

1. Dans `src/retailforecast/pipeline.py`, load_training_tables lit les observations, les magasins et les annexes. validate_training_data vérifie clés, dates et ventes. load_forecast_inputs contrôle le test et son modèle de soumission.
2. run_backtest arrête toutes les séries le même soir. build_training_features reconstitue les journées. Dans chaque couple, shift(1) retire le jour à prédire avant la moyenne. Les jointures plusieurs-vers-un évitent de compter deux fois une fête locale et nationale.
3. _fit_candidate ajuste le modèle sur les seules lignes antérieures ou égales à la clôture. Les transformations de Ridge sont ajustées dans le même pipeline. Le boosting lit les catégories directement.
4. forecast_recursive place une série par colonne et une date par ligne. _feature_row lit la dernière ligne pour hier et la septième depuis la fin pour le même jour précédent. Après la prédiction, expm1 annule log1p et le résultat complète la matrice. Le 23 août utilise ainsi le 16 août prévu.
5. _rmsle compare les prévisions aux ventes mises de côté. select_model exclut la dernière coupure. train_release réajuste le gagnant et sauvegarde modèle, catégories, borne, dates et manifeste. load_release contrôle l’empreinte SHA-256 avant lecture. Charger uniquement ses propres fichiers joblib.
6. make_submission vérifie identifiants, ordre, taille et valeurs. app.py appelle le même moteur sur une colonne à la fois. Les caches évitent le rechargement et la session conserve le dernier résultat.
7. analysis.py complète le notebook et génère les figures. test_pipeline.py couvre les mécanismes isolés, test_delivery.py contrôle les fichiers réels et l’application.

Pour expliquer le projet au tableau, dessiner les jours 9, 16 et 23 août et distinguer la première vente observée des deux valeurs calculées.
