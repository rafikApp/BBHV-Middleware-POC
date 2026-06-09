# M2 BDIA — Projet Architectures & Middlewares : Cas d'Étude BBHV

## Description

Ce projet est une **Preuve de Concept (POC)** d'architecture microservices pour l'entreprise **BBHV** (leader dans le domaine des véhicules à hydrogène). Il démontre deux propriétés critiques d'un système de supervision de flotte :

1. **Résilience** — les véhicules continuent à sauvegarder leurs données localement (SQLite) en cas de coupure réseau, puis les resynchronisent automatiquement dès le retour de la connectivité.
2. **Performance / Faible Latence** — la consultation des données en temps réel est servie depuis un cache Redis, garantissant des temps de réponse quasi-instantanés.

---

## Architecture Technique

```
┌─────────────────────┐        ┌───────────────┐        ┌──────────────────┐
│  vehicule_producteur│──────▶ │  Apache Kafka │──────▶ │backend_logistique│
│  (x5 processus)     │        │  (Streaming)  │        │  (Consommateur)  │
│  + SQLite (offline) │        └───────────────┘        └────────┬─────────┘
└─────────────────────┘                                          │
                                                                 ▼
                                                         ┌──────────────┐
                                                         │    Redis     │
                                                         │   (Cache)    │
                                                         └──────┬───────┘
                                                                │
                                              ┌─────────────────┴──────────────────┐
                                              │                                    │
                                     ┌────────▼────────┐                  ┌────────▼────────┐
                                     │ api_consultation │                  │   dashboard.py  │
                                     │   (FastAPI)      │                  │  (Streamlit UI) │
                                     └─────────────────┘                  └─────────────────┘
```

### Technologies utilisées

| Technologie       | Rôle                                                                 |
|-------------------|----------------------------------------------------------------------|
| **Apache Kafka**  | Middleware de streaming pour l'ingestion asynchrone des données      |
| **Redis**         | Cache distribué pour la mise à disposition temps réel                |
| **FastAPI**       | API REST de consultation des états véhicules                         |
| **Streamlit**     | Dashboard de monitoring en temps réel                                |
| **SQLite**        | Tampon local embarqué dans le simulateur véhicule (mode déconnecté)  |
| **Docker**        | Infrastructure Kafka + Zookeeper + Redis + Kafka-UI                  |

---

## Structure du projet

```
Partie_2/
├── docker-compose.yaml       # Infrastructure : Kafka, Zookeeper, Redis, Kafka-UI
├── requirements.txt          # Dépendances Python
├── vehicule_producteur.py    # Simulateur de flotte (5 véhicules, multi-processus + SQLite)
├── backend_logistique.py     # Consommateur Kafka → écriture Redis + CSV historique
├── api_consultation.py       # API FastAPI de consultation (lecture Redis)
├── dashboard.py              # Dashboard Streamlit (monitoring temps réel)
├── start_project.sh          # Script de démarrage automatisé (Linux/macOS)
└── start_project.bat         # Script de démarrage automatisé (Windows)
```

---

## Prérequis

- **Docker Desktop** (installé et démarré)
- **Python** 3.8+
- **pip**

---

## Installation et Lancement

### Démarrage automatique (recommandé)

**Sur Windows** — double-cliquer sur `start_project.bat`.

**Sur Linux / macOS** :

```bash
chmod +x start_project.sh
./start_project.sh
```

Le script installe automatiquement les dépendances, démarre Docker, attend que Kafka soit prêt, puis ouvre les 4 composants dans des terminaux séparés.

---

### Démarrage manuel (composant par composant)

**Étape 1 — Installer les dépendances Python :**

```bash
pip install -r requirements.txt
```

**Étape 2 — Démarrer l'infrastructure Docker :**

```bash
docker-compose up -d
```

Attendre ~15 secondes que Kafka soit prêt.

**Étape 3 — Lancer les composants dans 4 terminaux séparés :**

```bash
# Terminal 1 — Simulateur de flotte
python vehicule_producteur.py

# Terminal 2 — Backend logistique
python backend_logistique.py

# Terminal 3 — API REST
uvicorn api_consultation:app --reload

# Terminal 4 — Dashboard
streamlit run dashboard.py
```

---

## Ports exposés

| Service       | URL / Port                          |
|---------------|-------------------------------------|
| Dashboard     | http://localhost:8501               |
| API FastAPI   | http://localhost:8000               |
| Kafka-UI      | http://localhost:8080               |
| Kafka Broker  | localhost:9092                      |
| Redis         | localhost:6379                      |
| Zookeeper     | localhost:2181                      |

---

## Description des composants

### `vehicule_producteur.py` — Simulateur de flotte
Lance **5 processus** en parallèle, chacun simulant un véhicule hydrogène (`V-HYDRO-001` à `V-HYDRO-005`). Chaque véhicule envoie périodiquement sa position (lat/lon) et son niveau H2 vers Kafka. En cas d'indisponibilité de Kafka, les données sont sauvegardées dans une base **SQLite locale** (`vehicule_local.db`), puis renvoyées automatiquement à la reconnexion.

### `backend_logistique.py` — Service logistique
Consomme les messages du topic Kafka `donnees-vehicule`, met à jour l'état de chaque véhicule dans **Redis** (clé `vehicule:<id>`), et consigne les données dans un fichier CSV (`historique_trajets.csv`).

### `api_consultation.py` — API REST (FastAPI)
Expose deux endpoints :
- `GET /` — statut de l'API
- `GET /vehicule/{vehicle_id}` — état temps réel d'un véhicule (position, niveau H2, alerte ravitaillement si H2 < 20 %)

Les données sont lues directement depuis **Redis** pour une latence minimale.

### `dashboard.py` — Interface de monitoring (Streamlit)
Affiche en temps réel (refresh toutes les secondes) le niveau H2, la position sur carte et le statut système du véhicule `V-HYDRO-001`.

---

## Scénarios de Test

### Scénario A — Test de Résilience (mode "Tunnel")

**Objectif :** prouver qu'aucune donnée n'est perdue lors d'une coupure réseau.

```bash
# 1. Simuler une panne Kafka
docker kill kafka

# → Les véhicules affichent : ⚠ OFFLINE : Donnée sécurisée (dans SQLite)

# 2. Rétablir le réseau
docker start kafka

# → Les véhicules affichent : ✅ Synchro terminée (N messages renvoyés)
```

> **Note :** le message OFFLINE peut mettre quelques secondes à s'afficher, le temps que le système détecte l'arrêt complet de Kafka.

### Scénario B — Test de Performance (temps réel)

**Objectif :** prouver la faible latence de lecture via Redis.

1. Ouvrir le Dashboard : http://localhost:8501
2. Observer les métriques (Latitude, Niveau H2) se mettre à jour en temps réel, synchronisées avec le terminal du simulateur.

---

## Dépendances Python (`requirements.txt`)

```
kafka-python
redis
fastapi
uvicorn
requests
streamlit
pandas
```

---

## Auteurs

- **Rafik RHARMAOUI**
- **Wassim ENNAJI**

*M2 BDIA — Projet Architectures & Middlewares*
