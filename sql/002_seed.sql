-- Seed data
INSERT INTO customers (name, email) VALUES
('Alice Smith', 'alice@example.com'),
('Bob Jones', 'bob@example.com'),
('Carol Lee', 'carol@example.com'),
('David Kim', 'david@example.com'),
('Eva Brown', 'eva@example.com');

INSERT INTO orders (customer_id, status) VALUES
(1, 'PLACED'), (2, 'PLACED'), (3, 'PLACED'), (4, 'PLACED'), (5, 'PLACED'),
(1, 'PAID'), (2, 'PAID'), (3, 'PAID'), (4, 'PAID'), (5, 'PAID');

INSERT INTO order_items (order_id, sku, qty, unit_price) VALUES
(1, 'SKU1', 2, 10.0), (1, 'SKU2', 1, 20.0),
(2, 'SKU1', 1, 10.0), (2, 'SKU3', 3, 15.0),
(3, 'SKU2', 2, 20.0), (3, 'SKU4', 1, 25.0),
(4, 'SKU3', 1, 15.0), (4, 'SKU5', 2, 30.0),
(5, 'SKU4', 1, 25.0), (5, 'SKU1', 2, 10.0),
(6, 'SKU2', 1, 20.0), (6, 'SKU3', 2, 15.0),
(7, 'SKU1', 1, 10.0), (7, 'SKU5', 1, 30.0),
(8, 'SKU4', 2, 25.0), (8, 'SKU2', 1, 20.0),
(9, 'SKU3', 1, 15.0), (9, 'SKU5', 2, 30.0),
(10, 'SKU1', 1, 10.0), (10, 'SKU2', 2, 20.0);

INSERT INTO payments (order_id, amount, method, status, paid_at) VALUES
(6, 40.0, 'card', 'PAID', CURRENT_TIMESTAMP),
(7, 40.0, 'paypal', 'PAID', CURRENT_TIMESTAMP),
(8, 70.0, 'card', 'PAID', CURRENT_TIMESTAMP),
(9, 75.0, 'bank', 'PAID', CURRENT_TIMESTAMP),
(10, 50.0, 'card', 'PAID', CURRENT_TIMESTAMP);
