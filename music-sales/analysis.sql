-- A line is a purchase of one item type. Repeated lines can be legitimate.
CREATE VIEW orders AS
SELECT invoice, customer, day, SUM(cents) AS cents, COUNT(DISTINCT genre) AS genres
FROM sales
GROUP BY invoice, customer, day;

CREATE VIEW rfm AS
WITH metrics AS (
    SELECT customer,
           CAST(julianday((SELECT MAX(day) FROM orders)) -
                julianday(MAX(day)) AS INTEGER) AS days,
           COUNT(DISTINCT invoice) AS frequency,
           SUM(cents) AS spend
    FROM orders
    GROUP BY customer
)
SELECT *, PERCENT_RANK() OVER (ORDER BY spend) AS spend_rank
FROM metrics;

-- Frequency is almost constant in this sample. Compare three recency cutoffs.
CREATE VIEW segments AS
WITH cutoffs(days_limit) AS (VALUES (90), (168), (270))
SELECT days_limit, spend_rank >= 0.75 AS high, days > days_limit AS overdue,
       COUNT(*) AS customers, SUM(frequency) AS orders, SUM(spend) AS cents
FROM rfm CROSS JOIN cutoffs
GROUP BY days_limit, high, overdue;

-- One vote per genre per invoice, even if several tracks were bought together.
CREATE VIEW rock_pairs AS
WITH items AS (
    SELECT DISTINCT invoice, genre FROM sales
), rock AS (
    SELECT invoice FROM items WHERE genre = 'Rock'
), counts AS (
    SELECT genre, COUNT(*) AS all_n, COUNT(rock.invoice) AS joint_n
    FROM items LEFT JOIN rock USING (invoice)
    WHERE genre <> 'Rock'
    GROUP BY genre
)
SELECT genre, all_n, joint_n,
       1.0 * joint_n / (SELECT COUNT(*) FROM rock) AS confidence,
       1.0 * joint_n * (SELECT COUNT(*) FROM orders) /
       (all_n * (SELECT COUNT(*) FROM rock)) AS lift
FROM counts ORDER BY joint_n DESC, genre;
