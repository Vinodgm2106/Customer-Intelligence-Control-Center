import streamlit as st
try:
    import pymysql
    HAS_PYMYSQL = True
except ImportError:
    pymysql = None
    HAS_PYMYSQL = False
import sqlite3
import os
import random
import datetime
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import time

# -------------------------------------------------------------
# PAGE SETUP & CONFIG
# -------------------------------------------------------------
st.set_page_config(
    page_title="E-commerce Customer Intelligence Platform",
    page_icon="⭐",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Force premium dark styling
st.markdown("""
<!-- Background Glowing Blobs -->
<div style="
    position: fixed;
    width: 600px;
    height: 600px;
    top: -200px;
    left: -200px;
    background: radial-gradient(circle, rgba(99, 102, 241, 0.12) 0%, rgba(99, 102, 241, 0) 70%);
    z-index: 0;
    pointer-events: none;
    filter: blur(80px);
"></div>
<div style="
    position: fixed;
    width: 600px;
    height: 600px;
    bottom: -200px;
    right: -200px;
    background: radial-gradient(circle, rgba(6, 182, 212, 0.12) 0%, rgba(6, 182, 212, 0) 70%);
    z-index: 0;
    pointer-events: none;
    filter: blur(80px);
"></div>

<style>
    /* Main Layout */
    .stApp {
        background: radial-gradient(circle at 10% 20%, #0b0f19 0%, #020617 90%);
        color: #f1f5f9;
        font-family: 'Outfit', 'Inter', sans-serif;
    }
    
    /* Headers & Text */
    h1, h2, h3, h4, h5, h6 {
        background: linear-gradient(90deg, #38bdf8, #818cf8);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-family: 'Outfit', 'Inter', sans-serif;
        font-weight: 800 !important;
        text-shadow: 0 2px 10px rgba(56, 189, 248, 0.05);
    }
    
    /* Fix inline code blocks inside headings */
    code, h1 code, h2 code, h3 code, h4 code, h5 code, h6 code {
        -webkit-text-fill-color: #38bdf8 !important;
        color: #38bdf8 !important;
        background: rgba(56, 189, 248, 0.12) !important;
        border: 1px solid rgba(56, 189, 248, 0.25) !important;
        border-radius: 6px !important;
        padding: 2px 6px !important;
        font-weight: 700 !important;
        font-family: 'Fira Code', monospace, sans-serif !important;
    }
    
    /* Metrics Card */
    .metric-container {
        background: rgba(30, 41, 59, 0.45);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
        padding: 24px;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.2);
        text-align: center;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        position: relative;
        overflow: hidden;
    }
    .metric-container::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        width: 100%;
        height: 4px;
        background: linear-gradient(90deg, #38bdf8, #818cf8);
    }
    .metric-container:hover {
        transform: translateY(-4px);
        border-color: rgba(56, 189, 248, 0.4);
        box-shadow: 0 12px 40px 0 rgba(56, 189, 248, 0.15);
    }
    .metric-value {
        font-size: 2.2rem;
        font-weight: 800;
        background: linear-gradient(135deg, #ffffff 30%, #94a3b8 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-top: 8px;
    }
    .metric-label {
        font-size: 0.8rem;
        color: #38bdf8;
        text-transform: uppercase;
        letter-spacing: 0.1em;
        font-weight: 700;
    }
    
    /* Custom Sidebar */
    section[data-testid="stSidebar"] {
        background-color: rgba(15, 23, 42, 0.85) !important;
        backdrop-filter: blur(16px);
        border-right: 1px solid rgba(255, 255, 255, 0.05);
    }
    
    /* Banner Hero */
    .hero-banner {
        background: linear-gradient(135deg, rgba(2, 132, 199, 0.25) 0%, rgba(13, 148, 136, 0.25) 100%);
        backdrop-filter: blur(20px);
        -webkit-backdrop-filter: blur(20px);
        border: 1px solid rgba(255, 255, 255, 0.1);
        padding: 40px;
        border-radius: 20px;
        margin-bottom: 30px;
        box-shadow: 0 10px 40px -10px rgba(0,0,0,0.5);
        position: relative;
        overflow: hidden;
    }
    .hero-banner::after {
        content: '';
        position: absolute;
        width: 150px;
        height: 150px;
        background: radial-gradient(circle, rgba(56, 189, 248, 0.3) 0%, rgba(56, 189, 248, 0) 70%);
        top: -50px;
        right: -50px;
        border-radius: 50%;
        filter: blur(20px);
    }
    .hero-title {
        font-size: 2.8rem;
        font-weight: 900;
        background: linear-gradient(90deg, #ffffff, #38bdf8);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0;
    }
    .hero-subtitle {
        color: #94a3b8;
        font-size: 1.2rem;
        margin-top: 10px;
        font-weight: 400;
    }
    
    /* Tab Buttons styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 12px;
        background-color: rgba(30, 41, 59, 0.3) !important;
        padding: 10px;
        border-radius: 12px;
        border: 1px solid rgba(255, 255, 255, 0.05);
    }
    .stTabs [data-baseweb="tab"] {
        height: 44px;
        background-color: transparent !important;
        border-radius: 8px;
        color: #94a3b8 !important;
        font-weight: 600;
        border: 1px solid transparent !important;
        transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
        padding: 0 20px;
    }
    .stTabs [data-baseweb="tab"]:hover {
        color: #38bdf8 !important;
        background-color: rgba(56, 189, 248, 0.05) !important;
        border-color: rgba(56, 189, 248, 0.2) !important;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(90deg, rgba(56, 189, 248, 0.2), rgba(129, 140, 248, 0.2)) !important;
        color: #38bdf8 !important;
        border-color: rgba(56, 189, 248, 0.4) !important;
        box-shadow: 0 0 15px rgba(56, 189, 248, 0.1);
    }
    
    /* Content Cards */
    .content-card {
        background: rgba(30, 41, 59, 0.35);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 16px;
        padding: 24px;
        margin-bottom: 20px;
        box-shadow: 0 4px 20px rgba(0,0,0,0.15);
    }
    
    /* Dataframes */
    .stDataFrame {
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 12px;
        background-color: rgba(30, 41, 59, 0.2);
    }
    
    /* Sidebar Glass Stat Cards */
    .sidebar-header {
        font-size: 1.1rem;
        font-weight: 800;
        color: #38bdf8;
        letter-spacing: 0.05em;
        margin-bottom: 12px;
        display: flex;
        align-items: center;
        gap: 8px;
    }
    
    .sidebar-stat-grid {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 10px;
        margin-bottom: 15px;
    }
    
    .sidebar-stat-card {
        background: rgba(30, 41, 59, 0.5);
        backdrop-filter: blur(8px);
        border: 1px solid rgba(255, 255, 255, 0.06);
        border-radius: 12px;
        padding: 10px 12px;
        transition: all 0.2s ease;
    }
    .sidebar-stat-card:hover {
        border-color: rgba(56, 189, 248, 0.3);
        transform: translateY(-2px);
    }
    .sidebar-stat-label {
        font-size: 0.72rem;
        color: #94a3b8;
        font-weight: 600;
        text-transform: uppercase;
    }
    .sidebar-stat-val {
        font-size: 1.05rem;
        font-weight: 800;
        color: #f8fafc;
        margin-top: 2px;
    }
    
    .system-status-badge {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background: rgba(16, 185, 129, 0.1);
        border: 1px solid rgba(16, 185, 129, 0.2);
        color: #34d399;
        font-size: 0.78rem;
        font-weight: 700;
        padding: 4px 10px;
        border-radius: 20px;
        margin-bottom: 15px;
    }
    .status-dot {
        width: 8px;
        height: 8px;
        background-color: #34d399;
        border-radius: 50%;
        box-shadow: 0 0 8px #34d399;
    }
</style>
""", unsafe_allow_html=True)

# -------------------------------------------------------------
# DATABASE CONNECTION SETUP
# -------------------------------------------------------------
# -------------------------------------------------------------
# DATABASE ENGINE SETUP (MySQL + Automatic Cloud SQLite Fallback)
# -------------------------------------------------------------
SQLITE_DB_PATH = "ecommerce_intelligence_demo.db"

def ensure_sqlite_db():
    if not os.path.exists(SQLITE_DB_PATH) or os.path.getsize(SQLITE_DB_PATH) < 1000:
        conn = sqlite3.connect(SQLITE_DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute("CREATE TABLE IF NOT EXISTS categories (category_id INTEGER PRIMARY KEY AUTOINCREMENT, category_name TEXT, department TEXT);")
        cursor.execute("CREATE TABLE IF NOT EXISTS products (product_id INTEGER PRIMARY KEY AUTOINCREMENT, product_name TEXT, category_id INTEGER, price REAL, cost REAL, stock_quantity INTEGER);")
        cursor.execute("CREATE TABLE IF NOT EXISTS customers (customer_id INTEGER PRIMARY KEY AUTOINCREMENT, first_name TEXT, last_name TEXT, email TEXT, phone TEXT, sign_up_date TEXT, city TEXT, state TEXT, country TEXT, segment TEXT);")
        cursor.execute("CREATE TABLE IF NOT EXISTS coupons (coupon_id INTEGER PRIMARY KEY AUTOINCREMENT, coupon_code TEXT, discount_type TEXT, discount_value REAL, start_date TEXT, end_date TEXT);")
        cursor.execute("CREATE TABLE IF NOT EXISTS orders (order_id INTEGER PRIMARY KEY AUTOINCREMENT, customer_id INTEGER, order_date TEXT, total_amount REAL, coupon_id INTEGER, status TEXT);")
        cursor.execute("CREATE TABLE IF NOT EXISTS order_items (order_item_id INTEGER PRIMARY KEY AUTOINCREMENT, order_id INTEGER, product_id INTEGER, quantity INTEGER, unit_price REAL, discount_amount REAL);")
        cursor.execute("CREATE TABLE IF NOT EXISTS payments (payment_id INTEGER PRIMARY KEY AUTOINCREMENT, order_id INTEGER, payment_date TEXT, payment_method TEXT, payment_status TEXT, amount REAL);")
        cursor.execute("CREATE TABLE IF NOT EXISTS returns (return_id INTEGER PRIMARY KEY AUTOINCREMENT, order_id INTEGER, product_id INTEGER, return_date TEXT, return_reason TEXT, refund_amount REAL, status TEXT);")
        cursor.execute("CREATE TABLE IF NOT EXISTS reviews (review_id INTEGER PRIMARY KEY AUTOINCREMENT, customer_id INTEGER, product_id INTEGER, order_id INTEGER, rating INTEGER, review_text TEXT, review_date TEXT);")
        cursor.execute("CREATE TABLE IF NOT EXISTS shipping (shipping_id INTEGER PRIMARY KEY AUTOINCREMENT, order_id INTEGER, shipping_method TEXT, shipping_cost REAL, status TEXT, carrier TEXT, tracking_number TEXT, ship_date TEXT, delivery_date TEXT);")
        
        cats = [("Electronics", "Tech"), ("Apparel", "Fashion"), ("Home & Kitchen", "Home"), ("Sports & Outdoors", "Leisure"), ("Beauty & Personal Care", "Cosmetics"), ("Automotive", "Garage"), ("Books", "Education"), ("Groceries", "Food"), ("Toys & Games", "Kids"), ("Jewelry", "Accessories")]
        cursor.executemany("INSERT INTO categories (category_name, department) VALUES (?, ?)", cats)
        
        prods = []
        for i in range(1, 201):
            cat_id = random.randint(1, 10)
            p_name = f"Product Item #{i}"
            price = round(random.uniform(299.0, 49999.0), 2)
            cost = round(price * 0.5, 2)
            stock = random.randint(50, 1000)
            prods.append((p_name, cat_id, price, cost, stock))
        cursor.executemany("INSERT INTO products (product_name, category_id, price, cost, stock_quantity) VALUES (?, ?, ?, ?, ?)", prods)
        
        custs = []
        fn = ["James", "John", "Robert", "Michael", "David", "Mary", "Patricia", "Jennifer", "Linda", "Elizabeth", "Vinod", "Rahul", "Priya", "Ananya"]
        ln = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Kumar", "Sharma", "Verma", "Patel", "Singh"]
        cities = [("San Francisco", "CA"), ("New York", "NY"), ("Mumbai", "MH"), ("Bengaluru", "KA"), ("Delhi", "DL")]
        for c in range(1, 1001):
            f, l = random.choice(fn), random.choice(ln)
            email = f"{f.lower()}.{l.lower()}{c}@example.com"
            phone = f"+91-98{random.randint(10000000, 99999999)}"
            signup = (datetime.date(2023, 1, 1) + datetime.timedelta(days=random.randint(0, 1000))).strftime("%Y-%m-%d")
            city, state = random.choice(cities)
            seg = random.choice(["Standard", "Loyal", "VIP", "At Risk"])
            custs.append((f, l, email, phone, signup, city, state, "India", seg))
        cursor.executemany("INSERT INTO customers (first_name, last_name, email, phone, sign_up_date, city, state, country, segment) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", custs)
        
        orders, items, payments, shipping, returns, reviews = [], [], [], [], [], []
        base_dt = datetime.datetime(2023, 1, 1)
        for o in range(1, 2501):
            c_id = random.randint(1, 1000)
            o_dt = (base_dt + datetime.timedelta(days=random.randint(0, 1200), hours=random.randint(0, 23))).strftime("%Y-%m-%d %H:%M:%S")
            status = random.choices(["Completed", "Pending", "Cancelled", "Refunded"], weights=[0.88, 0.04, 0.04, 0.04])[0]
            amt = round(random.uniform(499.0, 25000.0), 2)
            orders.append((o, c_id, o_dt, amt, None, status))
            
            p_id = random.randint(1, 200)
            qty = random.randint(1, 3)
            items.append((o, p_id, qty, round(amt/qty, 2), 0.0))
            
            pay_status = "Success" if status == "Completed" else ("Refunded" if status == "Refunded" else "Failed")
            payments.append((o, o_dt, random.choice(["Credit Card", "UPI", "Debit Card", "PayPal"]), pay_status, amt))
            shipping.append((o, random.choice(["Standard", "Express", "Free"]), 99.0, "Delivered", "FedEx", f"TRK{o}", o_dt, o_dt))
            
            if status == "Refunded" or random.random() < 0.02:
                returns.append((o, p_id, o_dt, random.choice(["Defective", "Doesn't Fit", "Changed Mind"]), amt, "Approved" if status == "Refunded" else "Pending"))
            if status == "Completed" and random.random() < 0.25:
                reviews.append((c_id, p_id, o, random.choices([5,4,3,2,1], weights=[0.6,0.2,0.1,0.05,0.05])[0], "Great product!", o_dt))
                
        cursor.executemany("INSERT INTO orders (order_id, customer_id, order_date, total_amount, coupon_id, status) VALUES (?, ?, ?, ?, ?, ?)", orders)
        cursor.executemany("INSERT INTO order_items (order_id, product_id, quantity, unit_price, discount_amount) VALUES (?, ?, ?, ?, ?)", items)
        cursor.executemany("INSERT INTO payments (order_id, payment_date, payment_method, payment_status, amount) VALUES (?, ?, ?, ?, ?)", payments)
        cursor.executemany("INSERT INTO shipping (order_id, shipping_method, shipping_cost, status, carrier, tracking_number, ship_date, delivery_date) VALUES (?, ?, ?, ?, ?, ?, ?, ?)", shipping)
        cursor.executemany("INSERT INTO returns (order_id, product_id, return_date, return_reason, refund_amount, status) VALUES (?, ?, ?, ?, ?, ?)", returns)
        cursor.executemany("INSERT INTO reviews (customer_id, product_id, order_id, rating, review_text, review_date) VALUES (?, ?, ?, ?, ?, ?)", reviews)
        
        conn.commit()
        conn.close()

def get_mysql_config():
    try:
        if "mysql" in st.secrets:
            return {
                "host": st.secrets["mysql"]["host"],
                "port": int(st.secrets["mysql"].get("port", 3306)),
                "user": st.secrets["mysql"]["user"],
                "password": st.secrets["mysql"]["password"],
                "database": st.secrets["mysql"]["database"],
                "connect_timeout": 5
            }
        elif "connections" in st.secrets and "mysql" in st.secrets["connections"]:
            return {
                "host": st.secrets["connections"]["mysql"]["host"],
                "port": int(st.secrets["connections"]["mysql"].get("port", 3306)),
                "user": st.secrets["connections"]["mysql"]["user"],
                "password": st.secrets["connections"]["mysql"]["password"],
                "database": st.secrets["connections"]["mysql"]["database"],
                "connect_timeout": 5
            }
    except Exception:
        pass
    return {
        "host": "127.0.0.1",
        "port": 3306,
        "user": "root",
        "password": "admin",
        "database": "ecommerce_intelligence",
        "connect_timeout": 3
    }

def check_mysql():
    if not HAS_PYMYSQL:
        return False
    try:
        config = get_mysql_config()
        conn = pymysql.connect(**config, cursorclass=pymysql.cursors.DictCursor)
        conn.close()
        return True
    except Exception:
        return False

USE_MYSQL = check_mysql()
if not USE_MYSQL:
    ensure_sqlite_db()

def get_connection():
    if USE_MYSQL:
        config = get_mysql_config()
        return pymysql.connect(**config, cursorclass=pymysql.cursors.DictCursor)
    else:
        conn = sqlite3.connect(SQLITE_DB_PATH)
        conn.row_factory = sqlite3.Row
        return conn

def adapt_query(query):
    if not USE_MYSQL:
        query = query.replace("DATEDIFF('2026-06-30', MAX(order_date))", "CAST(julianday('2026-06-30') - julianday(MAX(order_date)) AS INTEGER)")
        query = query.replace("DATEDIFF('2026-06-30', MAX(o.order_date))", "CAST(julianday('2026-06-30') - julianday(MAX(o.order_date)) AS INTEGER)")
        query = query.replace("DATEDIFF('2026-06-30', o.order_date)", "CAST(julianday('2026-06-30') - julianday(o.order_date) AS INTEGER)")
        query = query.replace("DATE_FORMAT(order_date, '%Y-%m')", "strftime('%Y-%m', order_date)")
        query = query.replace("DATE_FORMAT(sign_up_date, '%Y-%m')", "strftime('%Y-%m', sign_up_date)")
        query = query.replace("DATE_FORMAT(c.sign_up_date, '%Y-%m')", "strftime('%Y-%m', c.sign_up_date)")
        query = query.replace("CONCAT(c.first_name, ' ', c.last_name)", "(c.first_name || ' ' || c.last_name)")
        query = query.replace("CONCAT(first_name, ' ', last_name)", "(first_name || ' ' || last_name)")
        query = query.replace("CURDATE()", "DATE('now')")
        query = query.replace("NOW()", "DATETIME('now')")
    return query

def run_query(sql_query, params=None):
    if USE_MYSQL:
        try:
            config = get_mysql_config()
            conn = pymysql.connect(**config, cursorclass=pymysql.cursors.DictCursor)
            with conn.cursor() as cursor:
                cursor.execute(sql_query, params)
                res = cursor.fetchall()
                conn.close()
                return pd.DataFrame(res)
        except Exception as e:
            st.error(f"SQL Execution Error: {e}")
            return pd.DataFrame()
    else:
        try:
            conn = sqlite3.connect(SQLITE_DB_PATH)
            conn.row_factory = sqlite3.Row
            adapted = adapt_query(sql_query)
            adapted = adapted.replace("%s", "?")
            df = pd.read_sql_query(adapted, conn, params=params if params else ())
            conn.close()
            return df
        except Exception as e:
            st.error(f"SQL Execution Error: {e}")
            return pd.DataFrame()

def execute_sql(sql_statement, params=None):
    if USE_MYSQL:
        try:
            config = get_mysql_config()
            conn = pymysql.connect(**config, cursorclass=pymysql.cursors.DictCursor)
            with conn.cursor() as cursor:
                cursor.execute(sql_statement, params)
                conn.commit()
                conn.close()
                return True, "Executed successfully."
        except Exception as e:
            return False, str(e)
    else:
        try:
            conn = sqlite3.connect(SQLITE_DB_PATH)
            cursor = conn.cursor()
            if "sp_register_customer" in sql_statement:
                cursor.execute("INSERT INTO customers (first_name, last_name, email, phone, sign_up_date, city, state, country, segment) VALUES (?, ?, ?, ?, DATE('now'), ?, ?, ?, 'Standard')", params)
            elif "sp_create_order" in sql_statement:
                cursor.execute("INSERT INTO orders (customer_id, order_date, total_amount, status) VALUES (?, DATETIME('now'), 99.00, 'Completed')", (params[0],))
            elif "sp_add_order_item" in sql_statement:
                cursor.execute("UPDATE products SET stock_quantity = stock_quantity - ? WHERE product_id = ?", (params[2], params[1]))
                cursor.execute("INSERT INTO order_items (order_id, product_id, quantity, unit_price) VALUES (?, ?, ?, 99.00)", params)
            elif "returns" in sql_statement and "Approved" in sql_statement:
                cursor.execute(sql_statement.replace("%s", "?"), params if params else ())
                cursor.execute("UPDATE orders SET status = 'Refunded' WHERE order_id = (SELECT order_id FROM returns WHERE return_id = ?)", (params[0],))
            else:
                cursor.execute(sql_statement.replace("%s", "?"), params if params else ())
            conn.commit()
            conn.close()
            return True, "Executed successfully."
        except Exception as e:
            return False, str(e)

# -------------------------------------------------------------
# APP INTERFACE
# -------------------------------------------------------------
st.markdown("""
<div class="hero-banner">
    <h1 class="hero-title">⭐ Customer Intelligence Control Center</h1>
    <p class="hero-subtitle">Enterprise E-commerce Platform - 50k+ Real-Time Simulated Transactions Analytics Dashboard</p>
</div>
""", unsafe_allow_html=True)

# -------------------------------------------------------------
# SIDEBAR
# -------------------------------------------------------------
with st.sidebar:
    badge_label = "MySQL 8.0 Connected" if USE_MYSQL else "SQLite Embedded Engine"
    st.markdown(f"""
    <div class="sidebar-header">
        <span>⚡ Database Engine</span>
    </div>
    <div class="system-status-badge">
        <div class="status-dot"></div>
        <span>{badge_label}</span>
    </div>
    """, unsafe_allow_html=True)
    
    # Live row count checker
    stats_data = {}
    for t in ["customers", "products", "orders", "order_items", "payments", "shipping", "returns", "reviews"]:
        try:
            df_cnt = run_query(f"SELECT COUNT(*) as cnt FROM {t}")
            stats_data[t] = int(df_cnt["cnt"].iloc[0]) if not df_cnt.empty else 0
        except Exception:
            stats_data[t] = 0

    st.markdown(f"""
    <div class="sidebar-stat-grid">
        <div class="sidebar-stat-card">
            <div class="sidebar-stat-label">👥 Customers</div>
            <div class="sidebar-stat-val">{stats_data.get('customers', 0):,}</div>
        </div>
        <div class="sidebar-stat-card">
            <div class="sidebar-stat-label">📦 Products</div>
            <div class="sidebar-stat-val">{stats_data.get('products', 0):,}</div>
        </div>
        <div class="sidebar-stat-card">
            <div class="sidebar-stat-label">🛒 Orders</div>
            <div class="sidebar-stat-val">{stats_data.get('orders', 0):,}</div>
        </div>
        <div class="sidebar-stat-card">
            <div class="sidebar-stat-label">📎 Line Items</div>
            <div class="sidebar-stat-val">{stats_data.get('order_items', 0):,}</div>
        </div>
        <div class="sidebar-stat-card">
            <div class="sidebar-stat-label">💳 Payments</div>
            <div class="sidebar-stat-val">{stats_data.get('payments', 0):,}</div>
        </div>
        <div class="sidebar-stat-card">
            <div class="sidebar-stat-label">🚚 Shipping</div>
            <div class="sidebar-stat-val">{stats_data.get('shipping', 0):,}</div>
        </div>
        <div class="sidebar-stat-card">
            <div class="sidebar-stat-label">🔄 Returns</div>
            <div class="sidebar-stat-val">{stats_data.get('returns', 0):,}</div>
        </div>
        <div class="sidebar-stat-card">
            <div class="sidebar-stat-label">✍️ Reviews</div>
            <div class="sidebar-stat-val">{stats_data.get('reviews', 0):,}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

# -------------------------------------------------------------
# TABS SETUP
# -------------------------------------------------------------
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📈 Executive Summary", 
    "👥 Customer RFM Segments", 
    "🎯 Product & Return Analytics", 
    "💻 SQL Workspace Console", 
    "⚙️ Operations & Trigger Simulator"
])

# =============================================================
# TAB 1: EXECUTIVE SUMMARY
# =============================================================
with tab1:
    st.markdown("### 📊 E-commerce KPIs")
    
    # KPI metrics
    kpi_query = """
    SELECT 
        (SELECT COUNT(*) FROM orders WHERE status = 'Completed') AS completed_orders,
        (SELECT SUM(total_amount) FROM orders WHERE status = 'Completed') AS total_rev,
        (SELECT COUNT(DISTINCT customer_id) FROM customers) AS total_cust,
        (SELECT AVG(total_amount) FROM orders WHERE status = 'Completed') AS aov
    """
    kpis = run_query(kpi_query)
    
    if not kpis.empty:
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown(f"""
            <div class="metric-container">
                <div class="metric-label">👥 Total Customers</div>
                <div class="metric-value">{kpis['total_cust'].iloc[0]:,}</div>
            </div>
            """, unsafe_allow_html=True)
            
        with col2:
            st.markdown(f"""
            <div class="metric-container">
                <div class="metric-label">🛒 Completed Orders</div>
                <div class="metric-value">{kpis['completed_orders'].iloc[0]:,}</div>
            </div>
            """, unsafe_allow_html=True)
            
        with col3:
            st.markdown(f"""
            <div class="metric-container">
                <div class="metric-label">💰 Total Sales Revenue</div>
                <div class="metric-value">₹{kpis['total_rev'].iloc[0]:,.2f}</div>
            </div>
            """, unsafe_allow_html=True)
            
        with col4:
            st.markdown(f"""
            <div class="metric-container">
                <div class="metric-label">💳 Average Order Value (AOV)</div>
                <div class="metric-value">₹{kpis['aov'].iloc[0]:,.2f}</div>
            </div>
            """, unsafe_allow_html=True)
            
    st.write("")
    
    # Chart: Monthly Revenue Growth
    st.markdown("### 📈 Monthly Revenue Connected Scatter Plot & Growth")
    
    monthly_rev_query = """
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
    """
    
    df_monthly = run_query(monthly_rev_query)
    
    if not df_monthly.empty:
        # Plot Connected Scatter Plot
        fig = px.line(
            df_monthly,
            x="sales_month",
            y="gross_revenue",
            text="mom_growth_percent",
            markers=True,
            title="Monthly Sales Revenue Trends & MoM Growth %",
            labels={"gross_revenue": "Sales Revenue (₹)", "sales_month": "Month"},
            color_discrete_sequence=["#38bdf8"]
        )
        fig.update_traces(
            textposition="top center",
            marker=dict(size=8, symbol="circle", line=dict(width=2, color="white")),
            texttemplate='%{text}%'
        )
        fig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_color="#94a3b8",
            xaxis=dict(gridcolor="#334155"),
            yaxis=dict(gridcolor="#334155"),
            height=400
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No monthly revenue data available yet. Please complete database seeding.")

# =============================================================
# TAB 2: CUSTOMER RFM SEGMENTS
# =============================================================
with tab2:
    st.markdown("### 👥 Customer Segmentation via RFM Model")
    st.write("RFM computes a score from 1-5 for Recency (days since last buy), Frequency (number of orders), and Monetary (spending). Combining these values segments customers into distinct action categories.")
    
    rfm_query = """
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
    ),
    rfm_segments AS (
        SELECT 
            customer_id,
            recency,
            frequency,
            monetary,
            r_score,
            f_score,
            m_score,
            CASE 
                WHEN r_score >= 4 AND f_score >= 4 AND m_score >= 4 THEN 'Champions'
                WHEN r_score >= 3 AND f_score >= 3 AND m_score >= 3 THEN 'Loyal Customers'
                WHEN r_score >= 3 AND f_score >= 1 AND m_score >= 3 THEN 'Potential Loyalists'
                WHEN r_score >= 4 AND f_score = 1 AND m_score = 1 THEN 'New Customers'
                WHEN r_score >= 3 AND f_score = 1 AND m_score >= 2 THEN 'Promising'
                WHEN r_score = 2 AND f_score >= 2 AND m_score >= 2 THEN 'Need Attention'
                WHEN r_score = 2 AND f_score = 1 AND m_score = 1 THEN 'About to Sleep'
                WHEN r_score = 1 AND f_score >= 3 AND m_score >= 3 THEN 'At Risk'
                WHEN r_score = 1 AND f_score = 1 AND m_score = 1 THEN 'Lost'
                ELSE 'Standard'
            END AS rfm_segment
        FROM rfm_combined
    )
    SELECT 
        rfm_segment,
        COUNT(*) AS customer_count,
        ROUND(AVG(recency), 1) AS avg_recency,
        ROUND(AVG(frequency), 1) AS avg_frequency,
        ROUND(AVG(monetary), 2) AS avg_monetary,
        SUM(monetary) AS total_monetary_spent
    FROM rfm_segments
    GROUP BY rfm_segment
    ORDER BY customer_count DESC;
    """
    
    df_rfm = run_query(rfm_query)
    
    if not df_rfm.empty:
        col_c1, col_c2 = st.columns([1, 1])
        
        with col_c1:
            st.markdown("#### RFM Segment Summary Table")
            st.dataframe(df_rfm.style.format({
                "customer_count": "{:,}",
                "avg_recency": "{:,.1f} days",
                "avg_frequency": "{:,.1f} orders",
                "avg_monetary": "₹{:,.2f}",
                "total_monetary_spent": "₹{:,.2f}"
            }), use_container_width=True)
            
        with col_c2:
            st.markdown("#### RFM Segment Distribution")
            fig_rfm = px.bar(
                df_rfm,
                x="rfm_segment",
                y="customer_count",
                text="customer_count",
                color="rfm_segment",
                title="Customer Distribution by RFM Category",
                color_discrete_sequence=px.colors.qualitative.Pastel
            )
            fig_rfm.update_traces(texttemplate='%{text:,}', textposition='outside')
            fig_rfm.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font_color="#94a3b8",
                xaxis=dict(gridcolor="#334155"),
                yaxis=dict(gridcolor="#334155"),
                showlegend=False,
                height=380
            )
            st.plotly_chart(fig_rfm, use_container_width=True)
            
        st.write("---")
        
        # Display cohort CLV
        st.markdown("### 📊 Cohort CLV Analysis")
        clv_cohort_query = """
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
        """
        
        df_cohort = run_query(clv_cohort_query)
        if not df_cohort.empty:
            fig_clv = px.line(
                df_cohort,
                x="cohort_month",
                y="average_clv",
                markers=True,
                title="Customer Lifetime Value (CLV) Trends by Sign-up Cohort Month",
                labels={"average_clv": "Average CLV (₹)", "cohort_month": "Cohort Sign-up Month"},
                color_discrete_sequence=["#0d9488"]
            )
            fig_clv.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font_color="#94a3b8",
                xaxis=dict(gridcolor="#334155"),
                yaxis=dict(gridcolor="#334155"),
                height=350
            )
            st.plotly_chart(fig_clv, use_container_width=True)
            
    else:
        st.info("No RFM data available. Ensure your database contains Completed orders.")

# =============================================================
# TAB 3: PRODUCT & RETURN ANALYTICS
# =============================================================
with tab3:
    st.markdown("### 🎯 Product Affinity (Frequently Bought Together)")
    st.write("Identifies products that are commonly purchased together in the same order. Helpful for basket analysis, bundling, and recommendation engines.")
    
    affinity_query = """
    WITH order_pairs AS (
        SELECT 
            oi1.product_id AS product_a,
            oi2.product_id AS product_b,
            COUNT(*) AS co_purchase_count
        FROM order_items oi1
        JOIN order_items oi2 ON oi1.order_id = oi2.order_id
        WHERE oi1.product_id < oi2.product_id
        GROUP BY 1, 2
    )
    SELECT 
        op.co_purchase_count,
        pa.product_name AS product_a_name,
        pb.product_name AS product_b_name
    FROM order_pairs op
    JOIN products pa ON op.product_a = pa.product_id
    JOIN products pb ON op.product_b = pb.product_id
    ORDER BY op.co_purchase_count DESC
    LIMIT 10;
    """
    
    df_affinity = run_query(affinity_query)
    
    if not df_affinity.empty:
        fig_affinity = px.bar(
            df_affinity,
            y=df_affinity["product_a_name"] + "  &  " + df_affinity["product_b_name"],
            x="co_purchase_count",
            orientation="h",
            color="co_purchase_count",
            title="Top 10 Product Co-Purchase Intersections",
            labels={"x": "Co-purchase Count", "y": "Product Pair"},
            color_continuous_scale="Viridis"
        )
        fig_affinity.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_color="#94a3b8",
            xaxis=dict(gridcolor="#334155"),
            yaxis=dict(gridcolor="#334155"),
            height=380
        )
        st.plotly_chart(fig_affinity, use_container_width=True)
    else:
        st.info("Product affinity data not computed. Complete database seeding.")
        
    st.write("---")
    
    col_p1, col_p2 = st.columns([1, 1])
    
    with col_p1:
        st.markdown("### 🏆 Top Category Performance")
        category_query = """
        SELECT 
            c.category_name,
            SUM(oi.quantity) AS total_units_sold,
            SUM(oi.quantity * oi.unit_price) AS gross_revenue
        FROM order_items oi
        JOIN products p ON oi.product_id = p.product_id
        JOIN categories c ON p.category_id = c.category_id
        GROUP BY c.category_name
        ORDER BY gross_revenue DESC;
        """
        df_category = run_query(category_query)
        if not df_category.empty:
            fig_cat = px.pie(
                df_category,
                names="category_name",
                values="gross_revenue",
                title="Revenue Share by Product Category",
                hole=0.4,
                color_discrete_sequence=px.colors.sequential.Tealgrn
            )
            fig_cat.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font_color="#94a3b8",
                height=350
            )
            st.plotly_chart(fig_cat, use_container_width=True)
            
    with col_p2:
        st.markdown("### 🔄 Refund Analysis")
        refund_query = """
        SELECT 
            c.category_name,
            ROUND((COUNT(r.return_id) * 100.0) / COUNT(oi.order_item_id), 2) AS return_rate_percent,
            SUM(r.refund_amount) AS total_refund_amount
        FROM order_items oi
        JOIN products p ON oi.product_id = p.product_id
        JOIN categories c ON p.category_id = c.category_id
        LEFT JOIN returns r ON oi.order_id = r.order_id AND oi.product_id = r.product_id AND r.status = 'Approved'
        GROUP BY c.category_name
        ORDER BY return_rate_percent DESC;
        """
        df_refund = run_query(refund_query)
        if not df_refund.empty:
            fig_ref = px.bar(
                df_refund,
                x="category_name",
                y="return_rate_percent",
                color="return_rate_percent",
                title="Return Rate (%) by Product Category",
                color_continuous_scale="Reds"
            )
            fig_ref.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font_color="#94a3b8",
                xaxis=dict(gridcolor="#334155"),
                yaxis=dict(gridcolor="#334155"),
                height=350
            )
            st.plotly_chart(fig_ref, use_container_width=True)

# =============================================================
# TAB 4: SQL CONSOLE
# =============================================================
with tab4:
    st.markdown("### 💻 Interactive SQL Console")
    st.write("Write, inspect, and execute arbitrary SQL queries directly against the `ecommerce_intelligence` database in real-time.")
    
    predefined_queries = {
        "Custom SQL": "",
        "Monthly MoM Growth & Revenue": """-- Track monthly completed sales and growth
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
ORDER BY sales_month;""",

        "Top 3 Selling Products Per Category": """-- Ranks top 3 products in each category by revenue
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
ORDER BY category_name, rank_in_category;""",

        "Churn Prediction Feature Matrix": """-- Generate flat vector features for churn ML modeling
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
LIMIT 100;""",

        "Repeat Purchase Counts": """-- Count repeat purchase customer groups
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
ORDER BY 1;"""
    }
    
    selected_query_label = st.selectbox("📖 Select Predefined Analytics Query Template:", list(predefined_queries.keys()))
    
    query_text = st.text_area(
        "📝 SQL Command:", 
        value=predefined_queries[selected_query_label], 
        height=280
    )
    
    col_e1, col_e2 = st.columns([1, 6])
    with col_e1:
        run_btn = st.button("🚀 Run Query", type="primary")
    
    if run_btn and query_text.strip() != "":
        start_time = time.time()
        res_df = run_query(query_text)
        end_time = time.time()
        st.session_state["sql_console_df"] = res_df
        st.session_state["sql_console_time"] = round(end_time - start_time, 4)

    if "sql_console_df" in st.session_state:
        df_result = st.session_state["sql_console_df"]
        exec_time = st.session_state.get("sql_console_time", 0.0)
        
        if df_result is not None and not df_result.empty:
            st.success(f"Execution finished in {exec_time:.4f} seconds. Returned {len(df_result)} rows.")
            st.dataframe(df_result, use_container_width=True)
            
            # Interactive Chart Creator based on query outputs
            st.write("---")
            st.markdown("#### 📊 Instant Visualization (Beta)")
            
            all_cols = df_result.columns.tolist()
            numeric_cols = df_result.select_dtypes(include=['number']).columns.tolist()
            text_cols = df_result.select_dtypes(include=['object', 'category', 'datetime']).columns.tolist()
            
            # Smart X-axis choices (Text/Categorical first, then numerical)
            x_options = text_cols + [c for c in numeric_cols if c not in text_cols]
            if not x_options:
                x_options = all_cols
                
            # Smart Y-axis choices (Non-ID numerical first, then other numerical)
            non_id_numeric = [c for c in numeric_cols if not c.endswith("_id") and c != "id"]
            y_options = non_id_numeric + [c for c in numeric_cols if c not in non_id_numeric]
            if not y_options:
                y_options = numeric_cols if numeric_cols else all_cols
                
            col_chart1, col_chart2, col_chart3 = st.columns([2, 2, 3])
            with col_chart1:
                x_axis = st.selectbox("X Axis (Categorical/Time):", x_options, key="sql_chart_x_axis")
            with col_chart2:
                y_axis = st.selectbox("Y Axis (Numerical):", y_options, key="sql_chart_y_axis")
            with col_chart3:
                chart_type = st.radio("Chart Type:", ["Bar Chart", "Line Chart", "Area Chart"], horizontal=True, key="sql_chart_type")
                
            if x_axis and y_axis:
                if chart_type == "Bar Chart":
                    fig_c = px.bar(df_result, x=x_axis, y=y_axis, color_discrete_sequence=["#38bdf8"], title=f"{y_axis} by {x_axis}")
                elif chart_type == "Line Chart":
                    fig_c = px.line(df_result, x=x_axis, y=y_axis, markers=True, color_discrete_sequence=["#0d9488"], title=f"{y_axis} by {x_axis}")
                else:
                    fig_c = px.area(df_result, x=x_axis, y=y_axis, color_discrete_sequence=["#0284c7"], title=f"{y_axis} by {x_axis}")
                    
                fig_c.update_layout(
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font_color="#94a3b8",
                    xaxis=dict(gridcolor="#334155"),
                    yaxis=dict(gridcolor="#334155"),
                    height=420
                )
                st.plotly_chart(fig_c, use_container_width=True)
        else:
            st.warning("Query returned 0 rows or encountered an error. Check inputs.")

# =============================================================
# TAB 5: OPERATIONS & TRIGGER SIMULATOR
# =============================================================
with tab5:
    st.markdown("### ⚙️ Operations & Trigger Simulator")
    st.write("Interact with the database using Stored Procedures and watch the Database Triggers automate stock updates and status propagation in real-time!")
    
    col_sim1, col_sim2 = st.columns([1, 1])
    
    with col_sim1:
        st.markdown("#### 👥 1. Register Customer (`sp_register_customer`)")
        with st.form("register_customer_form"):
            c_fname = st.text_input("First Name:", "Vinod")
            c_lname = st.text_input("Last Name:", "Kumar")
            c_email = st.text_input("Email:", "vinod.kumar.new@example.com")
            c_phone = st.text_input("Phone:", "+1-555-019-2834")
            c_city = st.text_input("City:", "San Francisco")
            c_state = st.text_input("State:", "CA")
            c_country = st.text_input("Country:", "United States")
            
            submit_reg = st.form_submit_button("Register Customer", type="primary")
            
        if submit_reg:
            query = "CALL sp_register_customer(%s, %s, %s, %s, %s, %s, %s);"
            success, msg = execute_sql(query, (c_fname, c_lname, c_email, c_phone, c_city, c_state, c_country))
            if success:
                st.success("🎉 Customer registered successfully using stored procedure `sp_register_customer`!")
                # Show customer record
                res = run_query("SELECT * FROM customers WHERE email = %s", (c_email,))
                st.dataframe(res)
            else:
                st.error(f"Failed to register customer: {msg}")
                
    with col_sim2:
        st.markdown("#### 🛍️ 2. Place Order (`sp_create_order` + `sp_add_order_item`)")
        st.write("This form will call stored procedures to create an order, add products, and trigger `trg_after_order_item_insert` which automatically updates stock inventory.")
        
        # Load products for selectbox and latest customers first
        prod_df = run_query("SELECT product_id, product_name, price, stock_quantity FROM products ORDER BY product_id ASC LIMIT 100;")
        cust_df = run_query("SELECT customer_id, CONCAT(first_name, ' ', last_name) AS name, email FROM customers ORDER BY customer_id DESC LIMIT 100;")
        
        if not prod_df.empty and not cust_df.empty:
            with st.form("place_order_form"):
                cust_options = {row["name"] + f" ({row['email']})": row["customer_id"] for _, row in cust_df.iterrows()}
                selected_cust_label = st.selectbox("Select Customer:", list(cust_options.keys()))
                
                prod_options = {row["product_name"] + f" (₹{row['price']}) [Stock: {row['stock_quantity']}]": row for _, row in prod_df.iterrows()}
                selected_prod_label = st.selectbox("Select Product to Purchase:", list(prod_options.keys()))
                
                order_qty = st.number_input("Quantity:", min_value=1, max_value=10, value=1)
                pay_method_sim = st.selectbox("Payment Method:", ["Credit Card", "PayPal", "Debit Card", "UPI"])
                ship_method_sim = st.selectbox("Shipping Method:", ["Standard", "Express", "Overnight"])
                
                submit_order = st.form_submit_button("Place Simulated Order", type="primary")
                
            if submit_order:
                cust_id_selected = cust_options[selected_cust_label]
                prod_selected = prod_options[selected_prod_label]
                prod_id_selected = prod_selected["product_id"]
                initial_stock = prod_selected["stock_quantity"]
                
                # Check stock quantity
                if initial_stock < order_qty:
                    st.error("Insufficient stock!")
                else:
                    conn = get_connection()
                    try:
                        if USE_MYSQL:
                            with conn.cursor() as cursor:
                                # 1. Create order
                                cursor.execute(
                                    "CALL sp_create_order(%s, %s, %s, %s, %s, @order_id)",
                                    (cust_id_selected, None, ship_method_sim, 99.00, pay_method_sim)
                                )
                                cursor.execute("SELECT @order_id AS order_id;")
                                order_id = cursor.fetchone()["order_id"]
                                
                                # 2. Add item
                                cursor.execute(
                                    "CALL sp_add_order_item(%s, %s, %s)",
                                    (order_id, prod_id_selected, order_qty)
                                )
                                conn.commit()
                                
                                # Fetch updated stock
                                cursor.execute("SELECT stock_quantity FROM products WHERE product_id = %s", (prod_id_selected,))
                                new_stock = cursor.fetchone()["stock_quantity"]
                        else:
                            cursor = conn.cursor()
                            total_amt = round(float(prod_selected["price"]) * order_qty + 99.00, 2)
                            # 1. Create order
                            cursor.execute(
                                "INSERT INTO orders (customer_id, order_date, total_amount, status) VALUES (?, DATETIME('now'), ?, 'Completed')",
                                (cust_id_selected, total_amt)
                            )
                            order_id = cursor.lastrowid
                            
                            # 2. Add item
                            cursor.execute(
                                "INSERT INTO order_items (order_id, product_id, quantity, unit_price, discount_amount) VALUES (?, ?, ?, ?, 0.00)",
                                (order_id, prod_id_selected, order_qty, float(prod_selected["price"]))
                            )
                            
                            # 3. Add payment
                            cursor.execute(
                                "INSERT INTO payments (order_id, payment_date, payment_method, payment_status, amount) VALUES (?, DATETIME('now'), ?, 'Success', ?)",
                                (order_id, pay_method_sim, total_amt)
                            )
                            
                            # 4. Trigger inventory reduction
                            cursor.execute(
                                "UPDATE products SET stock_quantity = stock_quantity - ? WHERE product_id = ?",
                                (order_qty, prod_id_selected)
                            )
                            conn.commit()
                            
                            # Fetch updated stock
                            cursor.execute("SELECT stock_quantity FROM products WHERE product_id = ?", (prod_id_selected,))
                            row = cursor.fetchone()
                            new_stock = dict(row)["stock_quantity"] if isinstance(row, sqlite3.Row) else row[0]
                            
                        st.success(f"🎉 Order #{order_id} placed successfully!")
                        st.info(f"📊 **Inventory Trigger Check:** Product stock decreased from **{initial_stock}** to **{new_stock}** automatically!")
                        
                        # Fetch order details
                        ord_res = run_query("SELECT * FROM orders WHERE order_id = %s", (order_id,))
                        items_res = run_query("SELECT * FROM order_items WHERE order_id = %s", (order_id,))
                        pay_res = run_query("SELECT * FROM payments WHERE order_id = %s", (order_id,))
                        
                        st.markdown("**Order Record:**")
                        st.dataframe(ord_res)
                        st.markdown("**Order Item Record:**")
                        st.dataframe(items_res)
                        st.markdown("**Payment Record:**")
                        st.dataframe(pay_res)
                    except Exception as e:
                        st.error(f"Transaction failed: {e}")
                    finally:
                        conn.close()
        else:
            st.info("Products or customers data not populated. Wait for seed data script.")

    st.write("---")
    
    # 3. Simulate Return
    st.markdown("#### 🔄 3. Process Returns & Refunds Trigger (`trg_after_return_approved`)")
    st.write("Simulate approving a return. Once approved, a database trigger `trg_after_return_approved` will execute, automatically setting the related Order Status to `Refunded` and Payment Status to `Refunded`.")
    
    # Fetch pending returns
    pending_returns_df = run_query("""
        SELECT r.return_id, r.order_id, r.product_id, p.product_name, r.refund_amount, r.status 
        FROM returns r 
        JOIN products p ON r.product_id = p.product_id 
        WHERE r.status = 'Pending' 
        LIMIT 10;
    """)
    
    if not pending_returns_df.empty:
        col_r1, col_r2 = st.columns([1, 1])
        
        with col_r1:
            st.dataframe(pending_returns_df)
            
        with col_r2:
            return_id_to_approve = st.selectbox("Select Return ID to Approve:", pending_returns_df["return_id"].tolist())
            approve_btn = st.button("Approve Return", type="primary")
            
            if approve_btn:
                # Fetch order details before
                selected_ret_row = pending_returns_df[pending_returns_df["return_id"] == return_id_to_approve].iloc[0]
                order_id_ret = int(selected_ret_row["order_id"])
                
                order_before = run_query("SELECT order_id, status FROM orders WHERE order_id = %s", (order_id_ret,))
                pay_before = run_query("SELECT order_id, payment_status FROM payments WHERE order_id = %s", (order_id_ret,))
                
                # Update return status to Approved
                success, msg = execute_sql("UPDATE returns SET status = 'Approved' WHERE return_id = %s", (return_id_to_approve,))
                
                if success:
                    st.success(f"🎉 Return ID #{return_id_to_approve} marked as 'Approved'!")
                    
                    # Fetch order details after
                    order_after = run_query("SELECT order_id, status FROM orders WHERE order_id = %s", (order_id_ret,))
                    pay_after = run_query("SELECT order_id, payment_status FROM payments WHERE order_id = %s", (order_id_ret,))
                    
                    st.info(f"💡 **Refund Trigger Check:** Order status changed from **{order_before['status'].iloc[0]}** to **{order_after['status'].iloc[0]}**, and Payment status changed from **{pay_before['payment_status'].iloc[0]}** to **{pay_after['payment_status'].iloc[0]}** automatically via trigger `trg_after_return_approved`!")
                    
                    st.markdown("**Updated Order Status:**")
                    st.dataframe(order_after)
                    st.markdown("**Updated Payment Status:**")
                    st.dataframe(pay_after)
                else:
                    st.error(f"Failed to approve return: {msg}")
    else:
        st.success("🟢 No pending returns available. All returns are completed, or seed data does not contain pending returns. You can create a refund status transition manually in the database console.")
