-- ==========================================
-- E-commerce Customer Intelligence Platform
-- Advanced Analytical SQL Queries
-- ==========================================

USE ecommerce_intelligence;

-- ==========================================
-- 1. CUSTOMER LIFETIME VALUE (CLV) BY COHORT
-- Calculates total and average lifetime spending grouped by signup cohort
-- ==========================================
-- This query aggregates customers by their signup month and computes the aggregate
-- and average spending of completed transactions to determine customer value progression.

WITH cohort_sizes AS (
    SELECT 
        DATE_FORMAT(sign_up_date, '%Y-%m') AS cohort_month,
        COUNT(*) AS cohort_size
    FROM customers
    GROUP BY 1
),
cohort_revenue AS (
    SELECT 
        DATE_FORMAT(c.sign_up_date, '%Y-%m') AS cohort_month,
        SUM(o.total_amount) AS total_spent
    FROM customers c
    JOIN orders o ON c.customer_id = o.customer_id
    WHERE o.status = 'Completed'
    GROUP BY 1
)
SELECT 
    s.cohort_month,
    s.cohort_size,
    COALESCE(r.total_spent, 0.00) AS total_revenue,
    ROUND(COALESCE(r.total_spent, 0.00) / s.cohort_size, 2) AS average_clv
FROM cohort_sizes s
LEFT JOIN cohort_revenue r ON s.cohort_month = r.cohort_month
ORDER BY s.cohort_month;


-- ==========================================
-- 2. RFM CUSTOMER SEGMENTATION
-- Computes Recency, Frequency, and Monetary ranks to categorize customers
-- ==========================================
-- Uses NTILE(5) window functions to divide customers into quintiles based on their purchase habits:
-- Recency: days elapsed since last purchase (lowest days = high score of 5)
-- Frequency: total successful transactions (highest count = high score of 5)
-- Monetary: total purchase value (highest spending = high score of 5)

WITH customer_rfm AS (
    SELECT 
        customer_id,
        DATEDIFF('2026-06-30', MAX(order_date)) AS recency,
        COUNT(order_id) AS frequency,
        SUM(total_amount) AS monetary
    FROM orders
    WHERE status = 'Completed'
    GROUP BY customer_id
),
rfm_scores AS (
    SELECT 
        customer_id,
        recency,
        frequency,
        monetary,
        NTILE(5) OVER (ORDER BY recency DESC) AS r_score,
        NTILE(5) OVER (ORDER BY frequency ASC) AS f_score,
        NTILE(5) OVER (ORDER BY monetary ASC) AS m_score
    FROM customer_rfm
),
rfm_combined AS (
    SELECT 
        customer_id,
        recency,
        frequency,
        monetary,
        r_score,
        f_score,
        m_score,
        (r_score * 100 + f_score * 10 + m_score) AS rfm_cell
    FROM rfm_scores
)
SELECT 
    r.customer_id,
    CONCAT(c.first_name, ' ', c.last_name) AS customer_name,
    r.recency,
    r.frequency,
    r.monetary,
    r.r_score,
    r.f_score,
    r.m_score,
    r.rfm_cell,
    CASE 
        WHEN r.r_score >= 4 AND r.f_score >= 4 AND r.m_score >= 4 THEN 'Champions'
        WHEN r.r_score >= 3 AND r.f_score >= 3 AND r.m_score >= 3 THEN 'Loyal Customers'
        WHEN r.r_score >= 3 AND r.f_score >= 1 AND r.m_score >= 3 THEN 'Potential Loyalists'
        WHEN r.r_score >= 4 AND r.f_score = 1 AND r.m_score = 1 THEN 'New Customers'
        WHEN r.r_score >= 3 AND r.f_score = 1 AND r.m_score >= 2 THEN 'Promising'
        WHEN r.r_score = 2 AND r.f_score >= 2 AND r.m_score >= 2 THEN 'Need Attention'
        WHEN r.r_score = 2 AND r.f_score = 1 AND r.m_score = 1 THEN 'About to Sleep'
        WHEN r.r_score = 1 AND r.f_score >= 3 AND r.m_score >= 3 THEN 'At Risk'
        WHEN r.r_score = 1 AND r.f_score = 1 AND r.m_score = 1 THEN 'Lost'
        ELSE 'Standard'
    END AS rfm_segment
FROM rfm_combined r
JOIN customers c ON r.customer_id = c.customer_id
ORDER BY monetary DESC
LIMIT 100;


-- ==========================================
-- 3. REPEAT CUSTOMER ANALYSIS
-- Measures frequency distribution of total orders per customer
-- ==========================================
-- Identifies the share of customers who made 1 order vs. multiple repeat orders.

WITH purchase_counts AS (
    SELECT 
        customer_id,
        COUNT(order_id) AS order_count
    FROM orders
    WHERE status = 'Completed'
    GROUP BY customer_id
)
SELECT 
    order_count AS total_purchases_made,
    COUNT(customer_id) AS customer_count,
    ROUND(COUNT(customer_id) * 100.0 / (SELECT COUNT(DISTINCT customer_id) FROM orders WHERE status = 'Completed'), 2) AS percentage_of_customers
FROM purchase_counts
GROUP BY 1
ORDER BY 1;


-- ==========================================
-- 4. CHURN PREDICTION DATASET FEATURE ENGINEERING
-- Assembles customer metrics to build features for Machine Learning model
-- ==========================================
-- Generates a flat vector compilation of purchase recency, counts, average values, 
-- returns counts, review ratings, and sets a threshold for churn status (> 180 days inactive).

WITH customer_orders AS (
    SELECT 
        c.customer_id,
        DATEDIFF('2026-06-30', MAX(o.order_date)) AS recency_days,
        COUNT(o.order_id) AS total_orders,
        SUM(o.total_amount) AS total_monetary,
        AVG(o.total_amount) AS avg_order_value
    FROM customers c
    LEFT JOIN orders o ON c.customer_id = o.customer_id AND o.status = 'Completed'
    GROUP BY c.customer_id
),
customer_returns AS (
    SELECT 
        o.customer_id,
        COUNT(r.return_id) AS total_returns,
        SUM(r.refund_amount) AS total_refunded
    FROM orders o
    JOIN returns r ON o.order_id = r.order_id
    WHERE r.status = 'Approved'
    GROUP BY o.customer_id
),
customer_reviews AS (
    SELECT 
        customer_id,
        AVG(rating) AS avg_rating,
        COUNT(review_id) AS total_reviews
    FROM reviews
    GROUP BY customer_id
)
SELECT 
    co.customer_id,
    COALESCE(co.recency_days, 9999) AS recency_days,
    co.total_orders,
    COALESCE(co.total_monetary, 0.00) AS total_monetary,
    COALESCE(co.avg_order_value, 0.00) AS avg_order_value,
    COALESCE(ret.total_returns, 0) AS total_returns,
    COALESCE(ret.total_refunded, 0.00) AS total_refunded,
    ROUND(COALESCE(rev.avg_rating, 0.00), 2) AS avg_review_score,
    COALESCE(rev.total_reviews, 0) AS total_reviews,
    CASE WHEN co.recency_days > 180 OR co.recency_days IS NULL THEN 1 ELSE 0 END AS churn_status
FROM customer_orders co
LEFT JOIN customer_returns ret ON co.customer_id = ret.customer_id
LEFT JOIN customer_reviews rev ON co.customer_id = rev.customer_id
ORDER BY co.customer_id
LIMIT 100;


-- ==========================================
-- 5. PRODUCT AFFINITY (CO-PURCHASE ANALYSIS)
-- Evaluates which items are most frequently bought together in a single order
-- ==========================================
-- Self-joins order_items to find item pairs order intersections.

WITH order_pairs AS (
    SELECT 
        oi1.product_id AS product_a,
        oi2.product_id AS product_b,
        COUNT(*) AS co_purchase_count
    FROM order_items oi1
    JOIN order_items oi2 ON oi1.order_id = oi2.order_id
    WHERE oi1.product_id < oi2.product_id -- Removes self-matching and duplicate pairs (A,B)/(B,A)
    GROUP BY 1, 2
)
SELECT 
    op.product_a,
    pa.product_name AS product_a_name,
    op.product_b,
    pb.product_name AS product_b_name,
    op.co_purchase_count
FROM order_pairs op
JOIN products pa ON op.product_a = pa.product_id
JOIN products pb ON op.product_b = pb.product_id
ORDER BY op.co_purchase_count DESC
LIMIT 50;


-- ==========================================
-- 6. TOP SELLING PRODUCTS PER CATEGORY (RANKING)
-- Ranks products within their category by total gross revenue
-- ==========================================
-- Uses DENSE_RANK() window function partition by category to get top 3 products.

WITH product_sales AS (
    SELECT 
        p.product_id,
        p.product_name,
        c.category_name,
        SUM(oi.quantity) AS total_units_sold,
        SUM(oi.quantity * oi.unit_price) AS revenue
    FROM order_items oi
    JOIN products p ON oi.product_id = p.product_id
    JOIN categories c ON p.category_id = c.category_id
    GROUP BY 1, 2, 3
),
ranked_products AS (
    SELECT 
        product_id,
        product_name,
        category_name,
        total_units_sold,
        revenue,
        DENSE_RANK() OVER (PARTITION BY category_name ORDER BY revenue DESC) AS rank_in_category
    FROM product_sales
)
SELECT 
    category_name,
    product_name,
    total_units_sold,
    revenue,
    rank_in_category
FROM ranked_products
WHERE rank_in_category <= 3
ORDER BY category_name, rank_in_category;


-- ==========================================
-- 7. MONTHLY REVENUE & GROWHT (WINDOW LAG)
-- Track total sales and Month-over-Month percentage changes
-- ==========================================
-- Uses LAG() window function to fetch previous month's revenue to calculate growth rates.

WITH monthly_rev AS (
    SELECT 
        DATE_FORMAT(order_date, '%Y-%m') AS sales_month,
        SUM(total_amount) AS gross_revenue
    FROM orders
    WHERE status = 'Completed'
    GROUP BY 1
),
growth_calc AS (
    SELECT 
        sales_month,
        gross_revenue,
        LAG(gross_revenue, 1) OVER (ORDER BY sales_month) AS previous_month_revenue
    FROM monthly_rev
)
SELECT 
    sales_month,
    gross_revenue,
    COALESCE(previous_month_revenue, 0.00) AS previous_month_revenue,
    ROUND(((gross_revenue - previous_month_revenue) / previous_month_revenue) * 100, 2) AS mom_growth_percent
FROM growth_calc
ORDER BY sales_month;


-- ==========================================
-- 8. REFUND ANALYSIS
-- Aggregates return counts and ratios by category
-- ==========================================
-- Tracks approved refund count rates against gross items sold.

SELECT 
    c.category_name,
    COUNT(oi.order_item_id) AS total_items_sold,
    COUNT(r.return_id) AS total_items_returned,
    ROUND((COUNT(r.return_id) * 100.0) / COUNT(oi.order_item_id), 2) AS return_rate_percent,
    SUM(r.refund_amount) AS total_refund_amount
FROM order_items oi
JOIN products p ON oi.product_id = p.product_id
JOIN categories c ON p.category_id = c.category_id
LEFT JOIN returns r ON oi.order_id = r.order_id AND oi.product_id = r.product_id AND r.status = 'Approved'
GROUP BY c.category_name
ORDER BY return_rate_percent DESC;
