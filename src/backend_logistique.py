import json
import redis
import time
from kafka import KafkaConsumer

KAFKA_TOPIC = "donnees-vehicule"
KAFKA_SERVER = "localhost:9092"
REDIS_HOST = "localhost"
REDIS_PORT = 6379
CSV_FILE = "historique_trajets.csv"


try:
    r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)
except Exception as e:
    print(f"Erreur Redis: {e}")


print("BACKEND LOGISTIQUE : Démarrage...")

consumer = None
while consumer is None:
    try:
        consumer = KafkaConsumer(
            KAFKA_TOPIC,
            bootstrap_servers=KAFKA_SERVER,
            group_id='groupe-logistique-1',  
            auto_offset_reset='earliest',    
            enable_auto_commit=True,         
            value_deserializer=lambda x: json.loads(x.decode('utf-8')),
            reconnect_backoff_ms=1000        
        )
        print("Connecté à Kafka !")
    except Exception:
        print("En attente de Kafka...")
        time.sleep(2)


print("En écoute des messages...")

while True:
    try:
        for message in consumer:
            data = message.value
            vehicle_id = data.get("vehicle_id")
            redis_key = f"vehicule:{vehicle_id}"
            r.set(redis_key, json.dumps(data))

            with open(CSV_FILE, "a") as f:
                f.write(f"{data['vehicle_id']},{data['timestamp']},{data['lat']},{data['h2_level']}\n")
            print(f" REÇU (Backend) -> ID: {data['id']} | H2: {data['h2_level']}%")
            
    except Exception as e:
        print(f"Perte de connexion Kafka ({e}). Tentative de reconnexion automatique...")
        time.sleep(2)