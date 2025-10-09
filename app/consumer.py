import os
import sys
import json
import time
from kafka import KafkaConsumer
from kafka.admin import KafkaAdminClient
from kafka.errors import NoBrokersAvailable, KafkaError
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from loguru import logger
from dotenv import load_dotenv

# Import from app package
sys.path.insert(0, '/app')
from app.db import SessionLocal
# Uncomment and adjust based on your models:
# from app.models import Order

load_dotenv()

KAFKA_BROKER = os.getenv("KAFKA_BROKER", "kafka:9092")
KAFKA_TOPIC = os.getenv("KAFKA_TOPIC", "orders.events")
MAX_RETRIES = 30
RETRY_DELAY = 2

# Configure logger
logger.add("consumer.log", rotation="1 MB", serialize=True, level="INFO")
logger.add(sys.stderr, level="INFO")


def wait_for_kafka(max_retries=MAX_RETRIES, delay=RETRY_DELAY):
    """Wait for Kafka broker to be available"""
    for attempt in range(1, max_retries + 1):
        try:
            logger.info(f"Attempting to connect to Kafka at {KAFKA_BROKER} (attempt {attempt}/{max_retries})")
            admin_client = KafkaAdminClient(
                bootstrap_servers=[KAFKA_BROKER],
                request_timeout_ms=5000
            )
            admin_client.close()
            logger.info("✓ Successfully connected to Kafka broker")
            return True
        except Exception as e:
            logger.warning(f"Kafka not ready: {e}")
            if attempt < max_retries:
                time.sleep(delay)
    
    logger.error(f"Failed to connect to Kafka after {max_retries} attempts")
    return False


def create_kafka_consumer():
    """Create and return a Kafka consumer instance"""
    try:
        consumer = KafkaConsumer(
            KAFKA_TOPIC,
            bootstrap_servers=[KAFKA_BROKER],
            value_deserializer=lambda m: json.loads(m.decode('utf-8')) if m else None,
            key_deserializer=lambda k: k.decode('utf-8') if k else None,
            enable_auto_commit=False,
            auto_offset_reset='earliest',
            group_id='order-consumer-group',
            session_timeout_ms=30000,
            heartbeat_interval_ms=10000,
            max_poll_interval_ms=300000
        )
        logger.info(f"✓ Subscribed to topic: {KAFKA_TOPIC}")
        return consumer
    except Exception as e:
        logger.error(f"Failed to create Kafka consumer: {e}")
        raise


def upsert_order(session: Session, order_data: dict):
    """
    Idempotent upsert logic for order data
    
    Args:
        session: SQLAlchemy database session
        order_data: Dictionary containing order information
    """
    if not order_data:
        logger.warning("Received empty order data")
        return False
    
    order_id = order_data.get("order_id") or order_data.get("id")
    
    try:
        # Validate with Pydantic (if you have a Pydantic model)
        # Uncomment when you have your models set up:
        # from app.schemas import OrderSchema
        # order = OrderSchema(**order_data)
        
        # Example: Upsert logic (adjust based on your actual models)
        # existing_order = session.query(Order).filter_by(id=order_id).first()
        # if existing_order:
        #     # Update existing order
        #     for key, value in order_data.items():
        #         setattr(existing_order, key, value)
        #     logger.info(f"Updated order {order_id}")
        # else:
        #     # Create new order
        #     new_order = Order(**order_data)
        #     session.add(new_order)
        #     logger.info(f"Created order {order_id}")
        
        # session.commit()
        
        # For now, just log the data
        logger.info({
            "event": "order_processed",
            "order_id": order_id,
            "status": order_data.get("status"),
            "customer_id": order_data.get("customer_id")
        })
        
        return True
        
    except Exception as e:
        logger.error({
            "event": "order_processing_error",
            "error": str(e),
            "order_id": order_id,
            "error_type": type(e).__name__
        })
        session.rollback()
        return False


def process_message(session: Session, message):
    """Process a single Kafka message"""
    try:
        logger.debug(f"Processing message from partition {message.partition}, offset {message.offset}")
        
        success = upsert_order(session, message.value)
        
        if success:
            logger.info({
                "event": "message_processed",
                "topic": message.topic,
                "partition": message.partition,
                "offset": message.offset,
                "key": message.key
            })
            return True
        else:
            logger.warning({
                "event": "message_processing_failed",
                "topic": message.topic,
                "partition": message.partition,
                "offset": message.offset
            })
            return False
            
    except Exception as e:
        logger.error({
            "event": "message_processing_exception",
            "error": str(e),
            "error_type": type(e).__name__,
            "topic": message.topic,
            "partition": message.partition,
            "offset": message.offset
        })
        return False


def consume_messages():
    """Main consumer loop"""
    consumer = None
    session = None
    
    try:
        consumer = create_kafka_consumer()
        session = SessionLocal()
        
        logger.info("🚀 Kafka consumer started. Waiting for messages...")
        
        message_count = 0
        
        for message in consumer:
            message_count += 1
            
            try:
                success = process_message(session, message)
                
                if success:
                    # Commit offset after successful processing
                    consumer.commit()
                else:
                    # Handle failed message (could implement DLQ here)
                    logger.warning(f"Skipping failed message at offset {message.offset}")
                    consumer.commit()  # Still commit to avoid reprocessing
                
                # Log progress every 100 messages
                if message_count % 100 == 0:
                    logger.info(f"Processed {message_count} messages")
                    
            except SQLAlchemyError as e:
                logger.error(f"Database error: {e}")
                session.rollback()
                # Don't commit offset - will retry this message
                time.sleep(1)  # Brief pause before retry
                
            except Exception as e:
                logger.error(f"Unexpected error processing message: {e}")
                consumer.commit()  # Commit to avoid infinite loop on bad message
                
    except KeyboardInterrupt:
        logger.info("Consumer interrupted by user (Ctrl+C)")
        
    except NoBrokersAvailable:
        logger.error("No Kafka brokers available. Check connection settings.")
        
    except Exception as e:
        logger.error(f"Fatal consumer error: {e}")
        
    finally:
        # Cleanup
        if session:
            session.close()
            logger.info("Database session closed")
        
        if consumer:
            consumer.close()
            logger.info("Kafka consumer closed")
        
        logger.info(f"Consumer shutdown complete. Total messages processed: {message_count}")


if __name__ == "__main__":
    logger.info("=" * 60)
    logger.info("Starting Order Consumer Service")
    logger.info(f"Kafka Broker: {KAFKA_BROKER}")
    logger.info(f"Kafka Topic: {KAFKA_TOPIC}")
    logger.info("=" * 60)
    
    # Wait for Kafka to be ready
    if not wait_for_kafka():
        logger.error("Cannot start consumer - Kafka is not available")
        sys.exit(1)
    
    # Start consuming messages
    try:
        consume_messages()
    except Exception as e:
        logger.error(f"Consumer crashed: {e}")
        sys.exit(1)