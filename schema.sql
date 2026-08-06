-- ==========================================
-- E-commerce Customer Intelligence Platform
-- DDL Script: Database Schema Creation
-- ==========================================

CREATE DATABASE IF NOT EXISTS ecommerce_intelligence;
USE ecommerce_intelligence;

-- Disable foreign key checks during schema drops (if any)
SET FOREIGN_KEY_CHECKS = 0;
DROP TABLE IF EXISTS shipping;
DROP TABLE IF EXISTS reviews;
DROP TABLE IF EXISTS returns;
DROP TABLE IF EXISTS payments;
DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS coupons;
DROP TABLE IF EXISTS customers;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS categories;
DROP VIEW IF EXISTS vw_customer_insights;
DROP VIEW IF EXISTS vw_product_analytics;
DROP PROCEDURE IF EXISTS sp_register_customer;
DROP PROCEDURE IF EXISTS sp_create_order;
DROP PROCEDURE IF EXISTS sp_add_order_item;
DROP TRIGGER IF EXISTS trg_after_order_item_insert;
DROP TRIGGER IF EXISTS trg_after_return_approved;
SET FOREIGN_KEY_CHECKS = 1;

-- 1. Categories Table
CREATE TABLE categories (
    category_id INT AUTO_INCREMENT PRIMARY KEY,
    category_name VARCHAR(100) NOT NULL UNIQUE,
    department VARCHAR(100) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 2. Products Table
CREATE TABLE products (
    product_id INT AUTO_INCREMENT PRIMARY KEY,
    product_name VARCHAR(255) NOT NULL,
    category_id INT NOT NULL,
    price DECIMAL(10, 2) NOT NULL,
    cost DECIMAL(10, 2) NOT NULL,
    stock_quantity INT DEFAULT 0,
    FOREIGN KEY (category_id) REFERENCES categories(category_id) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 3. Customers Table
CREATE TABLE customers (
    customer_id INT AUTO_INCREMENT PRIMARY KEY,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    phone VARCHAR(20),
    sign_up_date DATE NOT NULL,
    city VARCHAR(100),
    state VARCHAR(100),
    country VARCHAR(100),
    segment VARCHAR(50) DEFAULT 'Standard'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 4. Coupons Table
CREATE TABLE coupons (
    coupon_id INT AUTO_INCREMENT PRIMARY KEY,
    coupon_code VARCHAR(50) UNIQUE NOT NULL,
    discount_type ENUM('Percentage', 'Fixed') NOT NULL,
    discount_value DECIMAL(10, 2) NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 5. Orders Table
CREATE TABLE orders (
    order_id INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT NOT NULL,
    order_date DATETIME NOT NULL,
    total_amount DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
    coupon_id INT,
    status ENUM('Completed', 'Pending', 'Cancelled', 'Refunded') DEFAULT 'Pending',
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id) ON DELETE CASCADE,
    FOREIGN KEY (coupon_id) REFERENCES coupons(coupon_id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 6. Order Items Table
CREATE TABLE order_items (
    order_item_id INT AUTO_INCREMENT PRIMARY KEY,
    order_id INT NOT NULL,
    product_id INT NOT NULL,
    quantity INT NOT NULL,
    unit_price DECIMAL(10, 2) NOT NULL,
    discount_amount DECIMAL(10, 2) DEFAULT 0.00,
    FOREIGN KEY (order_id) REFERENCES orders(order_id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 7. Payments Table
CREATE TABLE payments (
    payment_id INT AUTO_INCREMENT PRIMARY KEY,
    order_id INT NOT NULL,
    payment_date DATETIME NOT NULL,
    payment_method VARCHAR(50) NOT NULL,
    payment_status ENUM('Success', 'Failed', 'Refunded') NOT NULL DEFAULT 'Success',
    amount DECIMAL(10, 2) NOT NULL,
    FOREIGN KEY (order_id) REFERENCES orders(order_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 8. Returns Table
CREATE TABLE returns (
    return_id INT AUTO_INCREMENT PRIMARY KEY,
    order_id INT NOT NULL,
    product_id INT NOT NULL,
    return_date DATETIME NOT NULL,
    return_reason VARCHAR(255) NOT NULL,
    refund_amount DECIMAL(10, 2) NOT NULL,
    status ENUM('Approved', 'Rejected', 'Pending') DEFAULT 'Pending',
    FOREIGN KEY (order_id) REFERENCES orders(order_id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 9. Reviews Table
CREATE TABLE reviews (
    review_id INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT NOT NULL,
    product_id INT NOT NULL,
    order_id INT NOT NULL,
    rating INT NOT NULL CHECK (rating BETWEEN 1 AND 5),
    review_text TEXT,
    review_date DATETIME NOT NULL,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE RESTRICT,
    FOREIGN KEY (order_id) REFERENCES orders(order_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 10. Shipping Table
CREATE TABLE shipping (
    shipping_id INT AUTO_INCREMENT PRIMARY KEY,
    order_id INT NOT NULL,
    shipping_method VARCHAR(50) NOT NULL,
    shipping_cost DECIMAL(10, 2) NOT NULL,
    status ENUM('Shipped', 'Delivered', 'In Transit', 'Delayed') DEFAULT 'Shipped',
    carrier VARCHAR(100),
    tracking_number VARCHAR(100),
    ship_date DATETIME,
    delivery_date DATETIME,
    FOREIGN KEY (order_id) REFERENCES orders(order_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


-- ==========================================
-- INDEXES FOR PERFORMANCE OPTIMIZATION
-- ==========================================
CREATE INDEX idx_orders_customer_date ON orders(customer_id, order_date);
CREATE INDEX idx_order_items_product ON order_items(product_id);
CREATE INDEX idx_order_items_order ON order_items(order_id);
CREATE INDEX idx_payments_order ON payments(order_id);
CREATE INDEX idx_returns_order_product ON returns(order_id, product_id);
CREATE INDEX idx_reviews_product ON reviews(product_id);
CREATE INDEX idx_shipping_order ON shipping(order_id);
CREATE INDEX idx_customers_email ON customers(email);


-- ==========================================
-- DATABASE VIEWS (BASIC & ADVANCED)
-- ==========================================

-- A view compiling core customer metrics for segmentation and analytics
CREATE VIEW vw_customer_insights AS
SELECT 
    c.customer_id,
    CONCAT(c.first_name, ' ', c.last_name) AS customer_name,
    c.email,
    c.city,
    c.state,
    c.country,
    c.sign_up_date,
    c.segment AS current_segment,
    COUNT(DISTINCT o.order_id) AS total_orders,
    COALESCE(SUM(o.total_amount), 0.00) AS total_spent,
    COALESCE(AVG(o.total_amount), 0.00) AS avg_order_value,
    DATEDIFF('2026-06-30', MAX(o.order_date)) AS recency_days,
    COALESCE(COUNT(DISTINCT r.return_id), 0) AS total_returns,
    CASE 
        WHEN COUNT(DISTINCT o.order_id) > 0 THEN 
            ROUND((COALESCE(COUNT(DISTINCT r.return_id), 0) / COUNT(DISTINCT o.order_id)) * 100, 2)
        ELSE 0.00
    END AS return_rate_percent,
    ROUND(AVG(rev.rating), 2) AS avg_review_rating
FROM customers c
LEFT JOIN orders o ON c.customer_id = o.customer_id AND o.status = 'Completed'
LEFT JOIN returns r ON o.order_id = r.order_id
LEFT JOIN reviews rev ON c.customer_id = rev.customer_id
GROUP BY c.customer_id;

-- A view compiling product-level performance indicators
CREATE VIEW vw_product_analytics AS
SELECT 
    p.product_id,
    p.product_name,
    cat.category_name,
    p.price,
    p.stock_quantity,
    COUNT(oi.order_item_id) AS sales_count,
    COALESCE(SUM(oi.quantity), 0) AS total_units_sold,
    COALESCE(SUM(oi.quantity * oi.unit_price), 0.00) AS gross_revenue,
    ROUND(AVG(r.rating), 2) AS avg_rating,
    COUNT(DISTINCT ret.return_id) AS total_returned_units,
    CASE 
        WHEN COALESCE(SUM(oi.quantity), 0) > 0 THEN 
            ROUND((COUNT(DISTINCT ret.return_id) / COALESCE(SUM(oi.quantity), 0)) * 100, 2)
        ELSE 0.00
    END AS return_rate_percent
FROM products p
JOIN categories cat ON p.category_id = cat.category_id
LEFT JOIN order_items oi ON p.product_id = oi.product_id
LEFT JOIN reviews r ON p.product_id = r.product_id
LEFT JOIN returns ret ON p.product_id = ret.product_id
GROUP BY p.product_id;


-- ==========================================
-- STORED PROCEDURES
-- ==========================================

DELIMITER $$

-- Procedure to register a new customer with duplication checks
CREATE PROCEDURE sp_register_customer(
    IN p_first_name VARCHAR(100),
    IN p_last_name VARCHAR(100),
    IN p_email VARCHAR(150),
    IN p_phone VARCHAR(20),
    IN p_city VARCHAR(100),
    IN p_state VARCHAR(100),
    IN p_country VARCHAR(100)
)
BEGIN
    -- Check if email already exists
    IF EXISTS (SELECT 1 FROM customers WHERE email = p_email) THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Error: Email already registered.';
    ELSE
        INSERT INTO customers (first_name, last_name, email, phone, sign_up_date, city, state, country, segment)
        VALUES (p_first_name, p_last_name, p_email, p_phone, CURDATE(), p_city, p_state, p_country, 'Standard');
    END IF;
END$$

-- Procedure to initialize order transactions
CREATE PROCEDURE sp_create_order(
    IN p_customer_id INT,
    IN p_coupon_code VARCHAR(50),
    IN p_shipping_method VARCHAR(50),
    IN p_shipping_cost DECIMAL(10, 2),
    IN p_payment_method VARCHAR(50),
    OUT p_order_id INT
)
BEGIN
    DECLARE v_coupon_id INT DEFAULT NULL;
    
    -- Check customer existence
    IF NOT EXISTS (SELECT 1 FROM customers WHERE customer_id = p_customer_id) THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Error: Customer ID does not exist.';
    END IF;
    
    -- Validate Coupon Code
    IF p_coupon_code IS NOT NULL AND p_coupon_code != '' THEN
        SELECT coupon_id INTO v_coupon_id 
        FROM coupons 
        WHERE coupon_code = p_coupon_code 
          AND CURDATE() BETWEEN start_date AND end_date
        LIMIT 1;
    END IF;
    
    -- Create Order record
    INSERT INTO orders (customer_id, order_date, total_amount, coupon_id, status)
    VALUES (p_customer_id, NOW(), 0.00, v_coupon_id, 'Pending');
    
    SET p_order_id = LAST_INSERT_ID();
    
    -- Create Shipping Record
    INSERT INTO shipping (order_id, shipping_method, shipping_cost, status, ship_date)
    VALUES (p_order_id, p_shipping_method, p_shipping_cost, 'Shipped', NOW());
    
    -- Create Payment Record (Pending Payment status)
    INSERT INTO payments (order_id, payment_date, payment_method, payment_status, amount)
    VALUES (p_order_id, NOW(), p_payment_method, 'Success', 0.00);
    
END$$

-- Procedure to append items and re-calculate final costs
CREATE PROCEDURE sp_add_order_item(
    IN p_order_id INT,
    IN p_product_id INT,
    IN p_quantity INT
)
BEGIN
    DECLARE v_unit_price DECIMAL(10, 2);
    DECLARE v_stock INT;
    DECLARE v_coupon_id INT;
    DECLARE v_discount_type ENUM('Percentage', 'Fixed');
    DECLARE v_discount_value DECIMAL(10, 2);
    DECLARE v_item_discount DECIMAL(10, 2) DEFAULT 0.00;
    DECLARE v_gross_total DECIMAL(10, 2);
    DECLARE v_order_total DECIMAL(10, 2);
    
    -- Get product price and stock
    SELECT price, stock_quantity INTO v_unit_price, v_stock 
    FROM products WHERE product_id = p_product_id;
    
    IF v_unit_price IS NULL THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Error: Product ID does not exist.';
    END IF;
    
    IF v_stock < p_quantity THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Error: Insufficient product stock available.';
    END IF;
    
    -- Check if order has coupon applied
    SELECT coupon_id INTO v_coupon_id FROM orders WHERE order_id = p_order_id;
    
    IF v_coupon_id IS NOT NULL THEN
        SELECT discount_type, discount_value INTO v_discount_type, v_discount_value
        FROM coupons WHERE coupon_id = v_coupon_id;
        
        IF v_discount_type = 'Percentage' THEN
            SET v_item_discount = (v_unit_price * p_quantity) * (v_discount_value / 100.0);
        ELSE
            -- Proportional split if fixed discount (simplification: apply directly to first item up to total cost)
            SET v_item_discount = LEAST(v_discount_value, (v_unit_price * p_quantity));
        END IF;
    END IF;
    
    -- Insert Order Item
    INSERT INTO order_items (order_id, product_id, quantity, unit_price, discount_amount)
    VALUES (p_order_id, p_product_id, p_quantity, v_unit_price, v_item_discount);
    
    -- Recalculate Order Totals
    SELECT SUM((quantity * unit_price) - discount_amount) INTO v_order_total
    FROM order_items WHERE order_id = p_order_id;
    
    -- Include shipping cost in final order amount
    SELECT COALESCE(shipping_cost, 0.00) INTO v_gross_total
    FROM shipping WHERE order_id = p_order_id;
    
    SET v_order_total = v_order_total + v_gross_total;
    
    -- Update Order & Payment Amount
    UPDATE orders 
    SET total_amount = v_order_total, status = 'Completed' 
    WHERE order_id = p_order_id;
    
    UPDATE payments 
    SET amount = v_order_total, payment_status = 'Success' 
    WHERE order_id = p_order_id;

END$$

DELIMITER ;


-- ==========================================
-- DATABASE TRIGGERS
-- ==========================================

DELIMITER $$

-- Trigger 1: Automatically reduce stock quantity when an order item is inserted
CREATE TRIGGER trg_after_order_item_insert
AFTER INSERT ON order_items
FOR EACH ROW
BEGIN
    UPDATE products
    SET stock_quantity = stock_quantity - NEW.quantity
    WHERE product_id = NEW.product_id;
END$$

-- Trigger 2: Automatically update order/payment statuses to 'Refunded' when a return is approved
CREATE TRIGGER trg_after_return_approved
AFTER UPDATE ON returns
FOR EACH ROW
BEGIN
    IF NEW.status = 'Approved' AND OLD.status != 'Approved' THEN
        -- Mark payment refunded
        UPDATE payments
        SET payment_status = 'Refunded'
        WHERE order_id = NEW.order_id;
        
        -- Mark order refunded
        UPDATE orders
        SET status = 'Refunded'
        WHERE order_id = NEW.order_id;
    END IF;
END$$

DELIMITER ;
