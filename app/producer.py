import os
import json
import random
import time
from kafka import KafkaProducer
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()
KAFKA_BROKER = os.getenv("KAFKA_BROKER", "localhost:9092")
KAFKA_TOPIC = os.getenv("KAFKA_TOPIC", "orders.events")

producer = KafkaProducer(
    bootstrap_servers=KAFKA_BROKER,
    value_serializer=lambda v: json.dumps(v).encode('utf-8'),
    key_serializer=lambda k: str(k).encode('utf-8')
)

SKUS = ['SKU1', 'SKU2', 'SKU3', 'SKU4', 'SKU5']
PAYMENT_METHODS = ['card', 'paypal', 'bank']

order_id = 1000
while True:
    order = {
        "order_id": order_id,
        "customer_id": random.randint(1, 5),
        "status": "PLACED",
        "items": [
            {"sku": random.choice(SKUS), "qty": random.randint(1, 3), "unit_price": round(random.uniform(10, 50), 2)}
            for _ in range(random.randint(1, 3))
        ],
        "payments": [
            {"amount": round(random.uniform(20, 100), 2), "method": random.choice(PAYMENT_METHODS), "status": "PAID", "paid_at": datetime.now().isoformat()}
        ],
        "status_history": [
            {"old_status": None, "new_status": "PLACED", "changed_at": datetime.now().isoformat()}
        ],
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat()
    }
    producer.send(KAFKA_TOPIC, key=order["order_id"], value=order)
    print(f"Produced order event: {order['order_id']}")
    order_id += 1
    time.sleep(2)
