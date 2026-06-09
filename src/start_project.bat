@echo off
echo ========================================================
echo      LANCEMENT DU PROJET BBHV (Kafka + Redis + Python)
echo ========================================================

echo.
echo [1/4] Installation des dependances Python...
pip install kafka-python redis fastapi uvicorn requests streamlit pandas watchdog

echo.
echo [2/4] Demarrage de l'infrastructure Docker (Kafka, Redis)...
docker-compose up -d

echo.
echo [3/4] Attente de la disponibilite de Kafka (15 secondes)...
timeout /t 15

echo.
echo [4/4] Lancement des scripts Python...

echo   - Lancement du Vehicule (Producteur)...
start "BBHV - Flotte Vehicules" cmd /k "python vehicule_producteur.py"

echo   - Lancement du Backend Logistique...
start "BBHV - Backend Logistique" cmd /k "python backend_logistique.py"

echo   - Lancement de l'API Server...
:: Utilisation de "python -m" pour eviter les erreurs de PATH
start "BBHV - API Server" cmd /k "python -m uvicorn api_consultation:app --reload"

echo   - Lancement du Dashboard...
:: Utilisation de "python -m" pour eviter les erreurs de PATH
start "BBHV - Dashboard" cmd /k "python -m streamlit run dashboard.py"

echo.
echo ========================================================
echo      TOUT EST LANCE ! 
echo      Accedez au dashboard ici : http://localhost:8501
echo ========================================================
pause