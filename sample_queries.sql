-- E-Commerce API - Useful SQL Queries for Testing and Verification

-- ========================================
-- DATABASE SETUP
-- ========================================

-- Create the database
CREATE DATABASE IF NOT EXISTS ecommerce_api;

-- Use the database
USE ecommerce_api;

-- Show all tables
SHOW TABLES;


-- ========================================
-- VIEW DATA
-- ========================================

-- View all users
SELECT * FROM users;

-- View all products
SELECT * FROM products;

-- View all orders
SELECT * FROM orders;

-- View order-product associations
SELECT * FROM order_product;


-- ========================================
-- COMPLEX QUERIES
-- ========================================

-- Get orders with user information
SELECT 
    o.id AS order_id,
    o.order_date,
    u.id AS user_id,
    u.name AS user_name,
    u.email
FROM orders o
JOIN users u ON o.user_id = u.id;

-- Get all products in each order
SELECT 
    o.id AS order_id,
    o.order_date,
    p.id AS product_id,
    p.product_name,
    p.price
FROM orders o
JOIN order_product op ON o.id = op.order_id
JOIN products p ON op.product_id = p.id
ORDER BY o.id;

-- Get total value of each order
SELECT 
    o.id AS order_id,
    o.order_date,
    u.name AS customer_name,
    COUNT(p.id) AS total_products,
    SUM(p.price) AS order_total
FROM orders o
JOIN users u ON o.user_id = u.id
LEFT JOIN order_product op ON o.id = op.order_id
LEFT JOIN products p ON op.product_id = p.id
GROUP BY o.id, o.order_date, u.name;

-- Get all orders for a specific user (replace user_id = 1 with desired ID)
SELECT 
    o.id AS order_id,
    o.order_date,
    GROUP_CONCAT(p.product_name SEPARATOR ', ') AS products,
    SUM(p.price) AS total_amount
FROM orders o
LEFT JOIN order_product op ON o.id = op.order_id
LEFT JOIN products p ON op.product_id = p.id
WHERE o.user_id = 1
GROUP BY o.id, o.order_date;

-- Find products that have never been ordered
SELECT p.*
FROM products p
LEFT JOIN order_product op ON p.id = op.product_id
WHERE op.product_id IS NULL;

-- Find users who have never placed an order
SELECT u.*
FROM users u
LEFT JOIN orders o ON u.id = o.user_id
WHERE o.id IS NULL;

-- Get top 5 most ordered products
SELECT 
    p.id,
    p.product_name,
    p.price,
    COUNT(op.order_id) AS times_ordered
FROM products p
JOIN order_product op ON p.id = op.product_id
GROUP BY p.id, p.product_name, p.price
ORDER BY times_ordered DESC
LIMIT 5;


-- ========================================
-- DATA VERIFICATION
-- ========================================

-- Count records in each table
SELECT 
    'Users' AS table_name, 
    COUNT(*) AS record_count 
FROM users
UNION ALL
SELECT 
    'Products' AS table_name, 
    COUNT(*) AS record_count 
FROM products
UNION ALL
SELECT 
    'Orders' AS table_name, 
    COUNT(*) AS record_count 
FROM orders
UNION ALL
SELECT 
    'Order_Product_Associations' AS table_name, 
    COUNT(*) AS record_count 
FROM order_product;

-- Check for duplicate email addresses (should return 0)
SELECT email, COUNT(*) as count
FROM users
GROUP BY email
HAVING COUNT(*) > 1;

-- Verify foreign key relationships
SELECT 
    o.id AS order_id,
    o.user_id,
    u.id AS actual_user_id,
    CASE 
        WHEN u.id IS NULL THEN 'BROKEN RELATIONSHIP'
        ELSE 'OK'
    END AS status
FROM orders o
LEFT JOIN users u ON o.user_id = u.id;


-- ========================================
-- DATABASE RESET (USE WITH CAUTION!)
-- ========================================

-- Drop all tables (in correct order due to foreign keys)
-- WARNING: This will delete all data!

-- DROP TABLE IF EXISTS order_product;
-- DROP TABLE IF EXISTS orders;
-- DROP TABLE IF EXISTS products;
-- DROP TABLE IF EXISTS users;


-- ========================================
-- SAMPLE DATA INSERTION
-- ========================================

-- Insert sample users
INSERT INTO users (name, email, address) VALUES
('Alice Johnson', 'alice@example.com', '123 Maple St, Springfield, IL'),
('Bob Smith', 'bob@example.com', '456 Oak Ave, Springfield, IL'),
('Carol Davis', 'carol@example.com', '789 Pine Rd, Springfield, IL');

-- Insert sample products
INSERT INTO products (product_name, price) VALUES
('Laptop', 999.99),
('Wireless Mouse', 29.99),
('Keyboard', 79.99),
('Monitor', 299.99),
('USB Cable', 9.99);

-- Insert sample orders
INSERT INTO orders (user_id, order_date) VALUES
(1, '2026-03-01 10:30:00'),
(1, '2026-03-05 14:15:00'),
(2, '2026-03-03 09:00:00'),
(3, '2026-03-06 16:45:00');

-- Insert sample order-product associations
INSERT INTO order_product (order_id, product_id) VALUES
(1, 1),  -- Order 1: Laptop
(1, 2),  -- Order 1: Mouse
(1, 3),  -- Order 1: Keyboard
(2, 4),  -- Order 2: Monitor
(3, 1),  -- Order 3: Laptop
(3, 4),  -- Order 3: Monitor
(4, 2),  -- Order 4: Mouse
(4, 5);  -- Order 4: USB Cable
