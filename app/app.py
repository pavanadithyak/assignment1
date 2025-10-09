import os
from flask import Flask, jsonify, request
from sqlalchemy import text
from db import engine
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

@app.route('/health')
def health():
    # Check DB
    try:
        with engine.connect() as conn:
            conn.execute(text('SELECT 1'))
        db_ok = True
    except Exception:
        db_ok = False
    # Check Kafka (simple TCP check)
    import socket
    kafka_ok = False
    try:
        host, port = os.getenv('KAFKA_BROKER', 'localhost:9092').split(':')
        s = socket.create_connection((host, int(port)), timeout=2)
        s.close()
        kafka_ok = True
    except Exception:
        kafka_ok = False
    return jsonify({"db": db_ok, "kafka": kafka_ok, "status": "ok" if db_ok and kafka_ok else "fail"})

@app.route('/metrics')
def metrics():
    with engine.connect() as conn:
        total_orders = conn.execute(text('SELECT COUNT(*) FROM orders')).scalar()
        total_items = conn.execute(text('SELECT COUNT(*) FROM order_items')).scalar()
        last_event_ts = conn.execute(text('SELECT MAX(updated_at) FROM orders')).scalar()
    return jsonify({"total_orders": total_orders, "total_items": total_items, "last_event_ts": last_event_ts})

@app.route('/analytics/daily_gmv')
def daily_gmv():
    from_date = request.args.get('from')
    to_date = request.args.get('to')
    q = '''SELECT DATE(o.created_at) as day, SUM(oi.qty * oi.unit_price) as gmv
           FROM orders o JOIN order_items oi ON o.id = oi.order_id
           WHERE o.created_at BETWEEN :from_date AND :to_date
           GROUP BY day'''
    with engine.connect() as conn:
        rows = conn.execute(text(q), {"from_date": from_date, "to_date": to_date}).fetchall()
    return jsonify([{"day": r[0], "gmv": r[1]} for r in rows])

@app.route('/analytics/top_skus')
def top_skus():
    limit = int(request.args.get('limit', 5))
    q = '''SELECT sku, SUM(qty * unit_price) as revenue
           FROM order_items GROUP BY sku ORDER BY revenue DESC LIMIT :limit'''
    with engine.connect() as conn:
        rows = conn.execute(text(q), {"limit": limit}).fetchall()
    return jsonify([{"sku": r[0], "revenue": r[1]} for r in rows])

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
