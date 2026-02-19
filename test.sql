-- Test SQL queries for sqlcheck testing

-- Simple valid query
SELECT id, name, email FROM users WHERE active = 1 ORDER BY name;

-- Query with issues
select * from orders;

-- Potentially dangerous query
DELETE FROM sessions WHERE expired = 1;

-- Complex query
WITH RECURSIVE category_tree AS (
    SELECT id, name, parent_id, 1 as level
    FROM categories 
    WHERE parent_id IS NULL
    UNION ALL
    SELECT c.id, c.name, c.parent_id, ct.level + 1
    FROM categories c
    JOIN category_tree ct ON c.parent_id = ct.id
)
SELECT * FROM category_tree WHERE level <= 3;