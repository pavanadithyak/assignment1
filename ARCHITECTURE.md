# Architecture Overview

This document describes the architecture of the real-time order processing and analytics pipeline for the e-commerce platform.

## Components

- **Kafka**: Message broker for real-time order events.
- **Producer**: Generates synthetic order events and publishes to Kafka.
- **Consumer**: Consumes events, validates, and upserts into the database.
- **Database**: Stores customers, orders, items, payments, and status history.
- **Flask API**: Exposes health, metrics, and analytics endpoints.
- **Automation Scripts**: Setup, health checks, and process management.

## Data Flow

1. **Producer** generates order events and sends to Kafka topic `orders.events`.
2. **Consumer** reads from Kafka, validates events, and upserts into the database.
3. **Flask API** provides endpoints for health, metrics, and analytics queries.
4. **Automation scripts** ensure system health and manage services.

## Database Schema
- customers
- orders
- order_items
- payments
- status_history

## Analytics
- Daily GMV
- Top SKUs by revenue
- Conversion funnel
- Refund rate per payment method
