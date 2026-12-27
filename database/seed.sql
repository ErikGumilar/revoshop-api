-- Sample data for local development and for the public demo.
--
-- WARNING: this file empties all five tables first, so it can be run again
-- at any time and always ends with the same rows and ids.
-- Do not run it on a database that holds real data.
--
-- All people are fictional. Every account uses the demo password RevoShop123!
-- and stores only its salted hash.

BEGIN;

TRUNCATE order_items, orders, products, categories, users RESTART IDENTITY;

INSERT INTO users (username, email, password_hash, created_at) VALUES
    ('ani_lestari', 'ani.lestari@example.com',
     'scrypt:32768:8:1$srSyzrRvINxpSRzE$aa814b0cfdc78ca532da7a3c53e92f5f088e28944403a3536e8a87e396a4535788220cbfa97ef301bb0da77f5e70774f6dc64e776a2328505a339d9c767eb603',
     '2026-09-14 08:12+07'),
    ('budi_santoso', 'budi.santoso@example.com',
     'scrypt:32768:8:1$NK9wqUwwHohWdRIK$57c77ab10b8d185ad8d87e6eb951d1f1b563460c9b313ef4f5c54a77bcb36fc5c7a6443833460ef12f9bf17a9d7feb14916c2ae202e4ea1fde47961e8938e486',
     '2026-09-21 19:40+07'),
    ('citra_dewi', 'citra.dewi@example.com',
     'scrypt:32768:8:1$qyb58gyK1oAMHNvC$ac4de2eb0b9293777af2ba615bdabda75cd839b226735a5f6572f4fd8de3c885aafd086a84f0201bcb397bd874efc17f335afc2e3ed736449862a05b7afbf5da',
     '2026-10-02 10:05+07'),
    ('dimas_pratama', 'dimas.pratama@example.com',
     'scrypt:32768:8:1$JdNmObqQbXqlrlOr$74af14e05e22946f45cca43e18a6a58b6e1d988104dac0a6f1a628c00e87102cbc44ea3c0d031388a96b54cdd804c6a7005835b09cbe40a4b872a89bcec95b63',
     '2026-10-11 21:18+07'),
    ('eka_wulandari', 'eka.wulandari@example.com',
     'scrypt:32768:8:1$NpenW1HRB4yCnFjv$2eac08ec5162adccb4d61c9a99b93edc032878381c05220393cab209aa6dad68bd43ed31453b04daaf2146fb62ea0d4bcfa40af0050070e1b77aae671593db6d',
     '2026-10-25 13:33+07'),
    ('fajar_nugroho', 'fajar.nugroho@example.com',
     'scrypt:32768:8:1$aMRjs3HU5HWYCvXV$92f8fab3b51abdcdcfe10aa9fa9ddebfe1958f7497d9913096b55a5449bf17b3cfc6dd7e819f4b1c257879c8c57a8392b21f9490721a5aa0abb7a07369b4781a',
     '2026-11-03 07:56+07'),
    ('gita_permata', 'gita.permata@example.com',
     'scrypt:32768:8:1$Q2fXAOJBDIqz4hrv$77f3d3c2f3d438d02d11cf495ad65f2dacfa51e1a074b541e8dabab200f77a66c9b9f5cd7f3092b27151efe65bcf4878c9148d634b4ad1bd7338acb1ad6b8715',
     '2026-11-19 16:02+07'),
    ('hendra_wijaya', 'hendra.wijaya@example.com',
     'scrypt:32768:8:1$GzCzWx5GGunO4SJy$6825c707c592726986f79c8d3c017a6964bc714a50beaa62d04628c135a3475c892ca63c30421b67f9592385cea52b2ea2969c4a9b92298d58728b1fd4411096',
     '2026-12-05 11:27+07');

INSERT INTO categories (name, description) VALUES
    ('Electronics', 'Gadgets and accessories for everyday use'),
    ('Fashion', 'Clothing, shoes, and bags'),
    ('Home & Kitchen', 'Cookware, storage, and small appliances'),
    ('Books', 'Printed books and stationery'),
    ('Sports', 'Equipment and wear for an active life'),
    ('Gift Cards', NULL);

-- category_id: 1 Electronics, 2 Fashion, 3 Home & Kitchen, 4 Books, 5 Sports.
-- Category 6 (Gift Cards) has no products yet, and product 4 is out of stock.
INSERT INTO products (category_id, name, description, price, stock, is_active) VALUES
    (1, 'Wireless Earbuds Pro', 'Bluetooth 5.3, 24-hour battery with case', 349000.00, 42, TRUE),
    (1, 'Mechanical Keyboard 75%', 'Hot-swappable switches, USB-C', 725000.00, 15, TRUE),
    (1, 'USB-C Fast Charger 65W', 'GaN charger with two ports', 289000.00, 60, TRUE),
    (1, 'Smartwatch Lite', 'Heart rate and sleep tracking', 899000.00, 0, TRUE),
    (1, 'Portable SSD 1TB', 'Up to 1,050 MB/s', 1450000.00, 12, TRUE),
    (2, 'Batik Shirt Parang', 'Cotton, regular fit', 275000.00, 35, TRUE),
    (2, 'Canvas Sneakers', 'Unisex, sizes 38 to 44', 319000.00, 28, TRUE),
    (2, 'Leather Tote Bag', 'Fits a 14-inch laptop', 549000.00, 9, TRUE),
    (2, 'Rain Jacket', 'Waterproof and foldable', 399000.00, 17, TRUE),
    (3, 'Non-Stick Frying Pan 28 cm', 'Induction ready', 229000.00, 40, TRUE),
    (3, 'Rice Cooker 1.8 L', 'Keep-warm mode, 400 W', 459000.00, 14, TRUE),
    (3, 'Coffee Drip Set', 'Dripper, server, and 40 filters', 185000.00, 22, TRUE),
    (3, 'Glass Food Containers', 'Set of 5 with locking lids', 165000.00, 31, TRUE),
    (4, 'Clean Code in Practice', 'Paperback, 412 pages', 198000.00, 25, TRUE),
    (4, 'SQL for Everyday Work', 'Paperback, 286 pages', 156000.00, 30, TRUE),
    (4, 'Dotted Notebook A5', '160 pages, 100 gsm', 68500.00, 120, TRUE),
    (4, 'Indonesian Folk Tales', 'Hardcover, illustrated', 145000.00, 6, TRUE),
    (5, 'Yoga Mat 8 mm', 'Non-slip surface with strap', 215000.00, 33, TRUE),
    (5, 'Adjustable Dumbbell 20 kg', 'Sold as a pair', 1175000.00, 5, TRUE),
    (5, 'Running Bottle 750 ml', 'BPA free', 89000.00, 75, TRUE),
    (5, 'Badminton Racket', 'Carbon frame, strung', 385000.00, 18, TRUE),
    (1, 'Wired Earphones 3.5 mm', 'Discontinued model', 59000.00, 3, FALSE);

INSERT INTO orders (user_id, status, created_at) VALUES
    (1, 'completed', '2026-10-05 09:15+07'),
    (2, 'completed', '2026-10-09 20:41+07'),
    (1, 'completed', '2026-10-28 12:02+07'),
    (3, 'completed', '2026-11-01 18:27+07'),
    (4, 'cancelled', '2026-11-04 07:50+07'),
    (5, 'completed', '2026-11-12 14:36+07'),
    (6, 'completed', '2026-11-15 10:09+07'),
    (3, 'cancelled', '2026-11-23 22:14+07'),
    (2, 'shipped', '2026-12-10 08:33+07'),
    (7, 'shipped', '2026-12-14 17:20+07'),
    (1, 'paid', '2026-12-19 11:48+07'),
    (4, 'paid', '2026-12-21 15:05+07'),
    (5, 'pending', '2026-12-23 19:59+07'),
    (6, 'pending', '2026-12-24 09:42+07');

-- unit_price is what the customer paid. Orders 1 and 2 were placed before
-- the prices of products 1 and 16 changed.
INSERT INTO order_items (order_id, product_id, quantity, unit_price) VALUES
    (1, 1, 1, 379000.00),
    (1, 3, 1, 289000.00),
    (2, 14, 1, 198000.00),
    (2, 15, 1, 156000.00),
    (2, 16, 3, 65000.00),
    (3, 10, 1, 229000.00),
    (3, 12, 1, 185000.00),
    (4, 6, 2, 275000.00),
    (5, 5, 1, 1450000.00),
    (6, 18, 1, 215000.00),
    (6, 20, 2, 89000.00),
    (7, 2, 1, 725000.00),
    (7, 3, 2, 289000.00),
    (7, 1, 1, 349000.00),
    (8, 8, 1, 549000.00),
    (8, 7, 1, 319000.00),
    (9, 11, 1, 459000.00),
    (9, 13, 2, 165000.00),
    (10, 9, 1, 399000.00),
    (11, 21, 2, 385000.00),
    (11, 20, 1, 89000.00),
    (12, 5, 1, 1450000.00),
    (12, 3, 1, 289000.00),
    (13, 16, 5, 68500.00),
    (13, 15, 1, 156000.00),
    (14, 7, 1, 319000.00),
    (14, 6, 1, 275000.00),
    (14, 9, 1, 399000.00);

COMMIT;
