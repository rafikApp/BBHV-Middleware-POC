from fastapi import FastAPI, HTTPException
import redis
import json

app = FastAPI()

r = redis.Redis(host="localhost", port=6379, decode_responses=True)

@app.get("/")
def accueil():
    return {"status": "API en ligne", "message": "Allez sur /vehicule/V-HYDRO-001 pour voir les données."}

@app.get("/vehicule/{vehicle_id}")
def get_vehicule_status(vehicle_id: str):
    data_str = r.get(f"vehicule:{vehicle_id}")
    if not data_str:
        raise HTTPException(status_code=404, detail="Véhicule inconnu ou pas encore connecté")
    data = json.loads(data_str)
    alerte = "OK"
    station_proche = None
    if data['h2_level'] < 20:
        alerte = "⚠️ CRITIQUE : Ravitaillement nécessaire"
        station_proche = {
            "nom": "Station BBHV-Paris-Sud",
            "lat": 48.82,
            "lon": 2.37,
            "stock_bouteilles": "DISPONIBLE"
        }
    return {
        "vehicule": vehicle_id,
        "position": {
            "latitude": data['lat'],
            "longitude": data.get("lon", 0)
        },
        "energie": {
            "niveau_h2": data['h2_level'],
            "unite": "%"
        },
        "statut_alerte": alerte,
        "source_donnee": "Cache Redis (Temps Réel)"
    }