# Quand utiliser ces prévisions ?

**Usage sous conditions.** Le prototype aide à préparer le planning du 16 au 31 août 2017. Il ne permet pas de commander aujourd’hui. Les volumes mélangent pièces et poids. Les ventes observées peuvent être plafonnées par une rupture de stock. Une vente nulle ne prouve donc pas une demande nulle.

### Avant les jours de pointe
Vérifier le plan promotionnel et la capacité de réception avec le responsable de rayon. Comparer les volumes au même jour des semaines précédentes. En cas de fermeture, de séisme ou de rentrée exceptionnelle, revoir la prévision manuellement. Sans stock disponible, délais, conditionnements, commandes en cours et coûts, impossible de déduire une quantité à commander ou une probabilité de rupture.

### Avant un pilote réel
Exiger les 56 derniers jours complets, le calendrier local validé et les promotions réellement connues à la date du calcul. Suspendre les séries nouvelles ou incomplètes. Tester plusieurs saisons et un magasin pilote en parallèle du processus existant. Une sous-estimation peut entraîner des ventes perdues, une surestimation du gaspillage. Définir les coûts avec les responsables et comparer aux décisions habituelles.

### Surveillance
Actualiser les données chaque jour. Recalculer les prévisions après modification des promotions et proposer un réentraînement hebdomadaire après validation. Suivre la part de zéros, les distributions de promotions, les résidus par rayon et la RMSLE des blocs terminés. Une dérive correspond à un changement durable du comportement ou des entrées. En cas de perte du gain sur deux blocs successifs, revenir au contrôle manuel et diagnostiquer avant de republier. Cette règle est proposée, aucun suivi en production n’est installé.

Le test porte sur 16 jours proches des fenêtres de validation. Les historiques d’apprentissage se recouvrent, les scores sont liés. L’EDA initiale a décrit tout le train avant cette étude. Le bloc final est réservé pour la sélection des modèles mais il ne constitue donc pas une expérience entièrement aveugle.
