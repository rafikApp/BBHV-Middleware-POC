#!/bin/bash

echo "========================================================"
echo "     LANCEMENT DU PROJET BBHV (Kafka + Redis + Python)"
echo "========================================================"

echo ""
echo "[1/4] Installation des dépendances Python..."
pip install -r requirements.txt

echo ""
echo "[2/4] Démarrage de l'infrastructure Docker..."
docker-compose up -d

echo ""
echo "[3/4] Attente de Kafka (15s)..."
sleep 15

echo ""
echo "[4/4] Lancement des scripts..."

if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    gnome-terminal --title="Véhicule" -- python3 vehicule_producteur.py
    gnome-terminal --title="Backend" -- python3 backend_logistique.py
    gnome-terminal --title="API" -- uvicorn api_consultation:app --reload
    gnome-terminal --title="Dashboard" -- streamlit run dashboard.py
elif [[ "$OSTYPE" == "darwin"* ]]; then
    osascript -e 'tell app "Terminal" to do script "cd '$(pwd)'; python3 vehicule_producteur.py"'
    osascript -e 'tell app "Terminal" to do script "cd '$(pwd)'; python3 backend_logistique.py"'
    osascript -e 'tell app "Terminal" to do script "cd '$(pwd)'; uvicorn api_consultation:app --reload"'
    osascript -e 'tell app "Terminal" to do script "cd '$(pwd)'; streamlit run dashboard.py"'
else
    echo "OS non supporté automatiquement. Lancez les scripts manuellement."
fi

echo ""
echo "========================================================"
echo "     TERMINE ! Dashboard sur http://localhost:8501"
echo "========================================================"