# Audit initial du 17 décembre 2026

|Périmètre inspecté | Constat | Suite par priorité |
|---|---|---|
|GitHub cremeliaondagui26-cloud/projet-kaggle-store-sales | main 8de2322, eda-store-sales 95c30dd. Notebook local non suivi avec sorties et requirements-j56.txt modifié par l'étudiante, première ligne invalide | Préserver ces deux fichiers. Isoler les commits et les dépendances du projet. |
|MyLittleMLLab | Cours, PDF, slides, ateliers AML 05 et 06, modèle Kaggle, mllab et api_j6 génériques. Aucun entraînement RMSLE spécifique trouvé | Garder le kit indépendant. Écrire le QUID |
|Deux environnements Python, racine 3.14.7 | pandas et matplotlib présents, Streamlit et scikit-learn absents à la racine | Installer et figer les dépendances dans le projet racine |
|data/ma_competition | Sept fichiers, sample_submission seul gabarit | Contrôler grille, clés et horizon |
|EDA_Store_Sales | Tendances, jours, familles, promotions et contrôles déjà faits | Compléter événements, magasins, retards et contexte |
|Évaluation | Aucun modèle sauvegardé, historique de scores ni soumission réelle trouvés | Comparer sur trois fenêtres puis réserver la dernière |
|Livraison | Ni appli magasin ni tests dédiés | Inférence, interface, tests et oral |
