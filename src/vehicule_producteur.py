import time
import json
import random
import sqlite3
import multiprocessing
from kafka import KafkaProducer


KAFKA_TOPIC = "donnees-vehicule"
KAFKA_SERVER = "localhost:9092"
DB_FILE = "vehicule_local.db"


def init_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tampon_offline (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            vehicle_id TEXT, -- On ajoute l'ID du véhicule ici
            message TEXT
        )
    ''')
    conn.commit()
    conn.close()

def save_local(vehicle_id, message):
    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        cursor.execute('INSERT INTO tampon_offline (vehicle_id, message) VALUES (?, ?)', (vehicle_id, json.dumps(message),))
        conn.commit()
        conn.close()
        print(f"⚠️  OFFLINE [{vehicle_id}] : Donnée sécurisée.")
    except Exception as e:
        print(f"Erreur SQLite: {e}")

def get_local_messages(vehicle_id):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('SELECT id, message FROM tampon_offline WHERE vehicle_id = ?', (vehicle_id,))
    rows = cursor.fetchall()
    conn.close()
    return rows

def clear_local_messages(ids):
    if not ids: return
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    placeholders = ','.join(['?'] * len(ids))
    cursor.execute(f'DELETE FROM tampon_offline WHERE id IN ({placeholders})', ids)
    conn.commit()
    conn.close()


def send_to_kafka(producer, data):
    future = producer.send(KAFKA_TOPIC, data)
    future.get(timeout=1)


def simuler_vehicule(vehicle_id):
    producer = None
    msg_counter = 0
    lat = 48.85 + random.uniform(-0.1, 0.1)
    lon = 2.35 + random.uniform(-0.1, 0.1)
    h2_consumption = random.uniform(0.5, 2.0)
    h2_level = 100.0
    print(f"Démarrage du véhicule {vehicle_id}...")

    while True:
        msg_counter += 1
        lat += random.uniform(-0.001, 0.001)
        lon += random.uniform(-0.001, 0.001)
        h2_level -= h2_consumption
        if h2_level <= 0: h2_level = 100.0

        data = {
            "id": msg_counter,
            "vehicle_id": vehicle_id,
            "lat": lat,
            "lon": lon,
            "h2_level": round(h2_level, 2),
            "timestamp": time.time()
        }

        try:
            if producer is None:
                producer = KafkaProducer(
                    bootstrap_servers=KAFKA_SERVER,
                    value_serializer=lambda v: json.dumps(v).encode('utf-8'),
                    request_timeout_ms=500
                )
            offline_rows = get_local_messages(vehicle_id)
            if offline_rows:
                ids_sent = []
                for row_id, msg_json in offline_rows:
                    send_to_kafka(producer, json.loads(msg_json))
                    ids_sent.append(row_id)
                clear_local_messages(ids_sent)
                print(f" {vehicle_id} : Synchro terminée ({len(ids_sent)} msg).")
            send_to_kafka(producer, data)
            print(f" {vehicle_id} : H2={data['h2_level']}%")
        except Exception:
            if producer:
                producer.close()
                producer = None
            save_local(vehicle_id, data)

        time.sleep(random.uniform(1.0, 3.0))

if __name__ == "__main__":
    init_db()
    NB_VOITURES = 5 
    process_list = []
    print(f" Lancement de la flotte de {NB_VOITURES} véhicules...")
    for i in range(1, NB_VOITURES + 1):
        v_id = f"V-HYDRO-{i:03d}"
        p = multiprocessing.Process(target=simuler_vehicule, args=(v_id,))
        process_list.append(p)
        p.start()
    for p in process_list:
        p.join()