# M2 BDIA - Projet Architectures & Middlewares : Cas d'Étude BBHV

Ce projet implémente la Partie 2 (Expérimentation) du contrôle continu. Il s'agit d'une Preuve de
Concept (POC) de l'architecture Microservices proposée pour l'entreprise BBHV (Leader Voiture
Hydrogène).

L'objectif est de démontrer deux propriétés essentielles du système identifiées dans l'analyse :

1. La Résilience des communications (Mode déconnecté/Tunnel) via un tampon SQLite local.
2. La Performance et Faible Latence pour la consultation des données via un cache Redis.

## 🏗 Architecture Technique

Le projet met en œuvre 3 technologies clés :
Apache Kafka : Middleware de streaming pour l'ingestion asynchrone des données véhicules.
Redis : Cache distribué pour la mise à disposition temps réel des données (Stocks/État).
FastAPI : Framework pour les services métiers et l'API de consultation.
_(SQLite est utilisé comme tampon local embarqué dans le véhicule)_.

## ⚙ Prérequis

```
Docker Desktop (installé et lancé).
Python 3.8+.
```
## 🚀 Installation et Lancement (Une seule commande)

Nous avons automatisé le déploiement pour faciliter le test.

Sur Windows
Double-cliquez simplement sur le fichier start_project.bat.

```
Le script va installer les dépendances, lancer Docker, attendre Kafka et ouvrir les 4 fenêtres
nécessaires (Véhicules, Backend, API, Dashboard).
```
Sur Mac / Linux
Ouvrez un terminal et lancez :

```
chmod +x start_project.sh
./start_project.sh
```
## 🖥 Lancement Manuel (Si besoin)

Si vous préférez lancer les composants un par un :

1. Infrastructure :


```
pip install -r requirements.txt
docker-compose up -d
```
2. Composants (dans 3 terminaux séparés) :
    Terminal 1 : python vehicule_producteur.py
    Terminal 2 : python backend_logistique.py
    Terminal 3 :
       API : uvicorn api_consultation:app --reload
       Dashboard : streamlit run dashboard.py

## 🧪 Scénarios de Test (Validation des Propriétés)

Scénario A : Test de Résilience (Le "Tunnel")
Objectif : Prouver qu'aucune donnée n'est perdue lors d'une coupure réseau.

1. Laissez tourner la flotte de véhicules.
2. Dans un terminal, simulez une panne brutale :

```
docker kill kafka
```
3. Observation : Les scripts véhicules détectent l'erreur et affichent ⚠ OFFLINE : Donnée
    sécurisée.

    <span style="color:red">Note importante :</span> Le message OFFLINE peut mettre quelques secondes à s'afficher en raison du délai nécessaire pour que le système détecte l'arrêt complet du service Kafka.
4. Rétablissez le réseau :

```
docker start kafka
```
5. Preuve : Les véhicules affichent ✅ Synchro terminée et renvoient toutes les données
    stockées. Le Backend reçoit tout l'historique.

Scénario B : Test de Performance (Temps Réel)
Objectif : Prouver la faible latence de lecture via Redis.

1. Ouvrez le Dashboard : [http://localhost:](http://localhost:) 8501
2. Expérience : Rafraîchissez la page ou regardez l'auto-update.
3. Preuve : Les valeurs (Latitude, Niveau H2) changent instantanément, synchronisées avec le
    terminal du simulateur.

## 📦 Structure des Fichiers

```
docker-compose.yml : Configuration de l'infrastructure Docker.
```

```
vehicule_producteur.py : Simulateur de flotte (Multi-processus + SQLite).
backend_logistique.py : Service logistique (Consommateur Kafka + Redis).
api_consultation.py : Code de l'API (FastAPI).
dashboard.py : Tableau de bord graphique (Streamlit).
start_project.bat : Script d'automatisation (Windows).
requirements.txt : Liste des librairies nécessaires.
```
## 👥 Auteurs

```
Rafik RHARMAOUI
Wassim ENNAJI
```

