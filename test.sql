SELECT * FROM users WHERE active = 1;
SELECT id, name, email FROM orders JOIN users ON orders.user_id = users.id WHERE orders.created_at > '2026-01-01' ORDER BY orders.total DESC LIMIT 10;
