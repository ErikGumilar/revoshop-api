-- Example queries against the sample data in seed.sql.
-- Clause order: SELECT, FROM, JOIN, WHERE, GROUP BY, HAVING, ORDER BY, LIMIT.

-- 1. WHERE + ORDER BY + LIMIT
--    The five cheapest products that can be bought right now.
SELECT id, name, price, stock
FROM products
WHERE is_active = TRUE
  AND stock > 0
ORDER BY price ASC, id ASC
LIMIT 5;

-- 2. WHERE + ORDER BY + LIMIT with a JOIN
--    The three most recent orders that still need attention.
SELECT o.id AS order_id, u.username, o.status, o.created_at
FROM orders o
JOIN users u ON u.id = o.user_id
WHERE o.status IN ('pending', 'paid')
ORDER BY o.created_at DESC
LIMIT 3;

-- 3. Many-to-many: every item of one order with its product details.
SELECT o.id AS order_id, p.name AS product, oi.quantity, oi.unit_price,
       oi.quantity * oi.unit_price AS line_total
FROM orders o
JOIN order_items oi ON oi.order_id = o.id
JOIN products p ON p.id = oi.product_id
WHERE o.id = 7
ORDER BY line_total DESC;

-- 4. Products per category. LEFT JOIN keeps categories without products.
SELECT c.name AS category, COUNT(p.id) AS product_count
FROM categories c
LEFT JOIN products p ON p.category_id = c.id AND p.is_active = TRUE
GROUP BY c.id, c.name
ORDER BY product_count DESC, c.name;

-- 5. Best sellers by revenue. Cancelled orders do not count.
SELECT p.name, SUM(oi.quantity) AS units_sold,
       SUM(oi.quantity * oi.unit_price) AS revenue
FROM order_items oi
JOIN orders o ON o.id = oi.order_id
JOIN products p ON p.id = oi.product_id
WHERE o.status <> 'cancelled'
GROUP BY p.id, p.name
HAVING SUM(oi.quantity) >= 2
ORDER BY revenue DESC
LIMIT 5;

-- 6. Customers who have never ordered.
SELECT u.id, u.username
FROM users u
WHERE NOT EXISTS (SELECT 1 FROM orders o WHERE o.user_id = u.id)
ORDER BY u.id;
