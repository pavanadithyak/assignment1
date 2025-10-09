-- Daily GMV
SELECT DATE(o.created_at) as day, SUM(oi.qty * oi.unit_price) as gmv
FROM orders o
JOIN order_items oi ON o.id = oi.order_id
GROUP BY day;

-- Top 5 SKUs by revenue
SELECT sku, SUM(qty * unit_price) as revenue
FROM order_items
GROUP BY sku
ORDER BY revenue DESC
LIMIT 5;

-- Conversion funnel
SELECT status, COUNT(*) as count
FROM orders
WHERE status IN ('PLACED', 'PAID', 'SHIPPED', 'DELIVERED', 'REFUNDED')
GROUP BY status;

-- Refund rate per payment method
SELECT method, SUM(CASE WHEN o.status = 'REFUNDED' THEN 1 ELSE 0 END) * 1.0 / COUNT(*) as refund_rate
FROM payments p
JOIN orders o ON p.order_id = o.id
GROUP BY method;
